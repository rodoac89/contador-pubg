"""Arma el JSON que devuelven las vistas de partidas."""

from apps.core.models import Player
from apps.pubg.gateway import death_reason


def player_name_from_request(request):
    """Lee el nick del cuerpo de la carga.

    Args:
        request: Request de Django REST framework. Usa ``request.data``.

    Returns:
        El nick sin espacios de más, recortado al largo de la columna, o
        ``None`` si no viene un texto no vacío.
    """
    raw = request.data.get("player_name")
    if not isinstance(raw, str):
        return None
    name = raw.strip()
    if not name:
        return None
    return name[: Player.NAME_MAX_LENGTH]


def match_summary(match):
    """Fila del listado de administración.

    Args:
        match: Partida con el annotate ``participant_count``.

    Returns:
        Dict con id, mapa, fecha, calentamiento y cantidad de jugadores.
    """
    return {
        "matchId": str(match.match_id),
        "mapName": match.map_name,
        "createdAt": match.created_at.isoformat(),
        "training": match.training,
        "participantCount": match.participant_count,
    }


def match_detail(match):
    """Detalle de una partida, con sus jugadores ordenados por puesto.

    Args:
        match: Partida vigente.

    Returns:
        Dict con los datos de la partida y la lista ``participants``.
    """
    participants = []
    records = match.matchrecord_set.select_related("player").order_by(
        "win_place",
        "-kills",
        "player__name",
    )
    for record in records:
        participants.append(
            {
                "player": record.player.name,
                "place": record.win_place,
                "kills": record.kills,
                "assists": record.assists,
                "damage": record.damage_dealt,
                "timeSurvived": record.time_survived,
                "death": death_reason(record.death_type),
            }
        )
    return {
        "matchId": str(match.match_id),
        "mapName": match.map_name,
        "createdAt": match.created_at.isoformat(),
        "training": match.training,
        "participants": participants,
    }
