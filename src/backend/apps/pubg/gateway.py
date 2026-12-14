"""Traduce las respuestas de PUBG al diccionario que guarda el contador.

El cliente HTTP se crea una sola vez, la primera vez que hace falta, para
reusar la conexión y leer ``PUBG_API_KEY`` cuando el proceso ya arrancó.
"""

import os

from .catalogs import death_reason, map_name
from .client import PUBGAPI

# Las vistas y los tests importan el cliente y los catálogos desde este módulo.
__all__ = [
    "PUBGAPI",
    "death_reason",
    "get_matches",
    "get_pubg_api_key",
    "map_name",
]


def get_pubg_api_key():
    """Lee la clave de PUBG desde el entorno.

    Returns:
        El valor de ``PUBG_API_KEY``.

    Raises:
        RuntimeError: La variable no está definida o está vacía.
    """
    api_key = os.environ.get("PUBG_API_KEY", default=None)
    if not api_key:
        raise RuntimeError("Configura la variable de entorno PUBG_API_KEY.")
    return api_key


_api = None


def _pubg_api():
    """Devuelve el cliente cacheado, creándolo si todavía no existe."""
    global _api
    if _api is None:
        _api = PUBGAPI(api_key=get_pubg_api_key())
    return _api


def get_participants(match_json):
    """Saca los jugadores de un documento de partida y los ordena.

    Args:
        match_json: JSON completo de ``/matches/{id}``, con ``included``.

    Returns:
        Stats de cada participante, del mejor puesto al peor. A igualdad de
        puesto, primero quien tiene más bajas. Cada stats incluye
        ``deathReason`` ya traducido.
    """
    participants = []
    for item in match_json.get("included", []):
        if item.get("type") != "participant":
            continue
        stats = dict(item["attributes"]["stats"])
        death_type = stats.get("deathType") or ""
        stats["deathType"] = death_type
        stats["deathReason"] = death_reason(death_type)
        participants.append(stats)
    return sorted(
        participants,
        key=lambda stats: (stats.get("winPlace", 0), -stats.get("kills", 0)),
    )


def get_matches(player_name, bulk=False):
    """Arma el dict de partidas custom que después persiste el contador.

    Args:
        player_name: Nick en PUBG. Se recortan espacios.
        bulk: Con falso, solo la custom más reciente. Con verdadero, hasta
            el tope de la carga masiva (``BULK_MATCH_LIMIT`` en el cliente).

    Returns:
        Dict keyed por id de partida. Cada valor trae ``createdAt``,
        ``mapName`` (código), ``map`` (nombre visible) y ``participants``.

    Raises:
        ValueError: Falta el nick, o PUBG no tiene a ese jugador.
        RuntimeError: No hay ``PUBG_API_KEY``.
    """
    player_name = player_name.strip() if isinstance(player_name, str) else ""
    if not player_name:
        raise ValueError("Falta el usuario.")

    api = _pubg_api()
    custom_matches = (
        api.fetch_custom_match(player_name)
        if bulk
        else api.fetch_custom_match(player_name, items=1)
    )
    matches = {}
    for match_json in custom_matches:
        attributes = match_json["data"]["attributes"]
        match_id = match_json["data"]["id"]
        matches[match_id] = {
            "createdAt": attributes.get("createdAt"),
            "mapName": attributes.get("mapName"),
            "map": map_name(attributes.get("mapName")),
            "participants": [
                {
                    "name": stats.get("name"),
                    "winPlace": stats.get("winPlace", 0),
                    "kills": stats.get("kills", 0),
                    "assists": stats.get("assists", 0),
                    "damageDealt": stats.get("damageDealt", 0),
                    "timeSurvived": stats.get("timeSurvived", 0),
                    "deathType": stats.get("deathType") or "",
                }
                for stats in get_participants(match_json)
            ],
        }
    return matches
