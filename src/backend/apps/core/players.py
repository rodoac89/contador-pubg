"""Altas, bajas y lecturas de jugadores.

El nick es la clave primaria. ``totalPoints`` en la respuesta queda en 0:
el puntaje real lo calcula la tabla de posiciones, no este recurso.
"""

import logging

from .models import Player

logger = logging.getLogger(__name__)


def _player_payload(player):
    """Cuerpo JSON de un jugador. El puntaje no se calcula acá."""
    return {"name": player.name, "totalPoints": 0}


def get_all_players():
    """Lista todos los jugadores guardados.

    Returns:
        Lista de dicts ``{"name", "totalPoints"}``.
    """
    return [_player_payload(player) for player in Player.objects.all()]


def get_player(player_name):
    """Busca un jugador por nick.

    Args:
        player_name: Clave primaria.

    Returns:
        El dict del jugador, o ``None`` si no existe.
    """
    player = Player.objects.filter(pk=player_name).first()
    if player is None:
        return None
    return _player_payload(player)


def create_player(player_name):
    """Crea el jugador si no existe. Si ya existe, lo devuelve igual.

    Args:
        player_name: Nick. No se recorta: un nombre más largo que la columna
            falla y esta función devuelve ``None``.

    Returns:
        El dict del jugador, o ``None`` si la base rechazó el alta.
    """
    try:
        player, _created = Player.objects.get_or_create(name=player_name)
    except Exception:
        logger.exception("No se pudo crear el jugador %s", player_name)
        return None
    return _player_payload(player)


def delete_player(player_name):
    """Borra el jugador y, en cascada, sus filas de partida.

    Args:
        player_name: Clave primaria.

    Returns:
        ``True`` si se borró al menos una fila.
    """
    deleted, _rows = Player.objects.filter(pk=player_name).delete()
    return deleted > 0
