"""Reglas de puntaje. Hoy están fijas; la aplicación no las configura.

Por cada fila de una partida:

- ``POINTS_PER_KILL`` punto por baja
- ``POINTS_PER_WIN`` punto si el puesto es 1
- ``POINTS_PER_ZONE_DEATH`` punto si ``death_type`` es ``"byzone"``

Esta función no decide qué partidas entran. La tabla acumulada deja afuera
las de calentamiento y las descartadas. El historial de un jugador incluye
las de calentamiento y deja afuera solo las descartadas. Cada partida del
tablero usa la misma fórmula sobre sus propias filas.
"""

POINTS_PER_KILL = 1
POINTS_PER_WIN = 1
POINTS_PER_ZONE_DEATH = -1

WIN_PLACE = 1
ZONE_DEATH = "byzone"


def points_for(kills, win_place, death_type):
    """Puntos de una fila.

    Args:
        kills: Bajas del jugador en esa partida.
        win_place: Puesto. 1 es la victoria.
        death_type: Código de PUBG, o ``None`` si no hay.

    Returns:
        Entero con el puntaje de esa fila. Puede ser negativo.
    """
    won = win_place == WIN_PLACE
    zone_death = death_type == ZONE_DEATH
    return (
        POINTS_PER_KILL * kills
        + POINTS_PER_WIN * int(won)
        + POINTS_PER_ZONE_DEATH * int(zone_death)
    )


def standings_rows(records):
    """Suma las filas de partida en una tabla ordenada.

    Args:
        records: Iterables de ``MatchRecord`` (o cualquier objeto con
            ``player.name``, ``kills``, ``win_place``, ``death_type`` y
            ``damage_dealt``).

    Returns:
        Lista de dicts con ``player``, ``matches``, ``kills``, ``wins``,
        ``zoneDeaths``, ``score`` y ``damage``. El orden es puntaje de mayor
        a menor y, a igualdad, el nombre de la A a la Z.
    """
    totals = {}
    for record in records:
        row = totals.setdefault(
            record.player.name,
            {
                "player": record.player.name,
                "matches": 0,
                "kills": 0,
                "wins": 0,
                "zoneDeaths": 0,
                "score": 0,
                "damage": 0.0,
            },
        )
        won = record.win_place == WIN_PLACE
        zone_death = record.death_type == ZONE_DEATH
        row["matches"] += 1
        row["kills"] += record.kills
        row["wins"] += int(won)
        row["zoneDeaths"] += int(zone_death)
        row["score"] += points_for(record.kills, record.win_place, record.death_type)
        row["damage"] += record.damage_dealt
    return sorted(totals.values(), key=lambda row: (-row["score"], row["player"]))
