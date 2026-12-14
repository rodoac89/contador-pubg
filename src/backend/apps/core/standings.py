"""Tablas que consume el frontend: acumulada, por partida e historial."""

from .models import Match, MatchRecord, Player
from .scoring import ZONE_DEATH, points_for, standings_rows


def get_matches_record():
    """Tabla acumulada de puntaje y daño.

    El daño es la suma del daño realizado. Las partidas de calentamiento y
    las descartadas no entran.

    Returns:
        Filas de ``standings_rows``.
    """
    records = MatchRecord.objects.select_related("player").filter(
        match__training=False,
        match__discarded=False,
    )
    return standings_rows(records)


def get_match_boards():
    """Cada partida vigente, de la más reciente a la más antigua, con su tabla.

    Incluye las de calentamiento. Las descartadas no aparecen.

    Returns:
        Lista de dicts con ``matchId``, ``mapName``, ``createdAt``,
        ``training`` y ``rows``.
    """
    matches = (
        Match.objects.filter(discarded=False)
        .prefetch_related("matchrecord_set__player")
        .order_by("-created_at", "match_id")
    )
    boards = []
    for match in matches:
        boards.append(
            {
                "matchId": str(match.match_id),
                "mapName": match.map_name,
                "createdAt": match.created_at.isoformat(),
                "training": match.training,
                "rows": standings_rows(match.matchrecord_set.all()),
            }
        )
    return boards


def get_player_matches(player_name):
    """Historial de un jugador, de la partida más reciente a la más antigua.

    Incluye las de calentamiento. Los puntos usan la misma regla que la tabla.

    Args:
        player_name: Nick, que es la clave primaria.

    Returns:
        ``{"player", "matches"}``, o ``None`` si el jugador no existe.
    """
    player = Player.objects.filter(pk=player_name).first()
    if player is None:
        return None

    records = (
        MatchRecord.objects.select_related("match")
        .filter(player=player, match__discarded=False)
        .order_by("-match__created_at", "match__match_id")
    )
    matches = []
    for record in records:
        zone_death = record.death_type == ZONE_DEATH
        matches.append(
            {
                "matchId": str(record.match.match_id),
                "mapName": record.match.map_name,
                "createdAt": record.match.created_at.isoformat(),
                "training": record.match.training,
                "points": points_for(record.kills, record.win_place, record.death_type),
                "zoneDeath": zone_death,
                "damage": record.damage_dealt,
            }
        )
    return {"player": player.name, "matches": matches}
