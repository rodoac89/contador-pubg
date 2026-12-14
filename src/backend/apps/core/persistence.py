"""Guarda en la base las partidas que devuelve el gateway de PUBG."""

import logging
import uuid

from django.db import transaction
from django.utils import timezone
from django.utils.dateparse import parse_datetime

from apps.pubg.gateway import get_matches

from .coercion import as_float, as_int
from .exceptions import MatchFetchError, MatchPersistenceError, MatchPlayerNotFoundError
from .models import Match, MatchRecord, Player

logger = logging.getLogger(__name__)


def save_match(player_name, bulk=False):
    """Pide las partidas al gateway y las guarda.

    Si una partida del lote no se puede guardar, no queda ninguna de ese
    lote: todo va en una transacción.

    Args:
        player_name: Nick que se le pasa a PUBG.
        bulk: ``False`` trae la última custom. ``True`` trae el lote.

    Returns:
        Lista de partidas guardadas. Las que ya estaban descartadas no
        entran: se omiten para no revivirlas.

    Raises:
        MatchPlayerNotFoundError: PUBG no tiene a ese jugador.
        MatchFetchError: El gateway falló o el JSON no sirve.
        MatchPersistenceError: La base rechazó el guardado.
    """
    matches_json = _fetch_matches(player_name, bulk=bulk)
    if not isinstance(matches_json, dict):
        raise MatchFetchError()

    try:
        with transaction.atomic():
            saved = []
            for match_id, payload in matches_json.items():
                match = _persist_match(match_id, payload)
                if match is not None:
                    saved.append(match)
    except MatchPersistenceError:
        raise
    except Exception as exc:
        logger.exception("No se pudieron guardar las partidas")
        raise MatchPersistenceError() from exc
    return saved


def match_created_at(created_at):
    """Interpreta la fecha de la API.

    Args:
        created_at: Texto ISO-8601, o cualquier otro valor.

    Returns:
        Datetime con zona horaria. Si el texto no se puede leer, o no es
        texto, devuelve el ahora del servidor. Una fecha sin zona se toma
        como UTC.
    """
    parsed = parse_datetime(created_at) if isinstance(created_at, str) else None
    if parsed is None:
        return timezone.now()
    if timezone.is_naive(parsed):
        return timezone.make_aware(parsed, timezone.UTC)
    return parsed


def _fetch_matches(player_name, bulk=False):
    """Llama al gateway y traduce sus errores a excepciones de la API."""
    try:
        return get_matches(player_name, bulk=bulk)
    except ValueError as exc:
        logger.exception("No se encontró al jugador en PUBG")
        raise MatchPlayerNotFoundError() from exc
    except Exception as exc:
        logger.exception("No se pudieron obtener las partidas")
        raise MatchFetchError() from exc


def _persist_match(match_id, payload):
    """Crea o actualiza una partida y reemplaza sus filas.

    Una partida descartada se deja como está y devuelve ``None``.
    Actualizar una partida vigente no toca ``training`` ni el torneo.
    """
    if not isinstance(payload, dict):
        raise MatchFetchError()

    try:
        match_uuid = uuid.UUID(str(match_id))
    except (ValueError, TypeError, AttributeError) as exc:
        raise MatchFetchError() from exc

    existing = Match.objects.filter(match_id=match_uuid).first()
    if existing is not None and existing.discarded:
        return None

    map_label = payload.get("map") or payload.get("mapName") or ""
    match, _created = Match.objects.update_or_create(
        match_id=match_uuid,
        defaults={
            "created_at": match_created_at(payload.get("createdAt")),
            "map_name": map_label[: Match.MAP_NAME_MAX_LENGTH],
        },
    )

    participants = payload.get("participants") or []
    if not isinstance(participants, list):
        raise MatchFetchError()

    records = []
    seen_names = set()
    for stats in participants:
        if not isinstance(stats, dict):
            continue
        name = (stats.get("name") or "").strip()
        if not name or name in seen_names:
            continue
        seen_names.add(name)
        player, _created = Player.objects.get_or_create(
            name=name[: Player.NAME_MAX_LENGTH],
        )
        death_type = (stats.get("deathType") or "")[: MatchRecord.DEATH_TYPE_MAX_LENGTH]
        records.append(
            MatchRecord(
                match=match,
                player=player,
                kills=as_int(stats.get("kills")),
                assists=as_int(stats.get("assists")),
                damage_dealt=as_float(stats.get("damageDealt")),
                time_survived=as_float(stats.get("timeSurvived")),
                win_place=as_int(stats.get("winPlace")),
                death_type=death_type or None,
            )
        )

    MatchRecord.objects.filter(match=match).delete()
    MatchRecord.objects.bulk_create(records)
    return match
