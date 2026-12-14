"""Nombres que muestra el juego para los códigos de la API de PUBG."""

# mapName de la API → nombre que muestra el juego.
# Baltic_Main es el Erangel actual; Erangel_Main es el mapa original.
MAP_NAMES = {
    "Baltic_Main": "Erangel",
    "Erangel_Main": "Erangel",
    "Desert_Main": "Miramar",
    "Savage_Main": "Sanhok",
    "DihorOtok_Main": "Vikendi",
    "Summerland_Main": "Karakin",
    "Chimera_Main": "Paramo",
    "Tiger_Main": "Taego",
    "Kiki_Main": "Deston",
    "Neon_Main": "Rondo",
    "Heaven_Main": "Haven",
    "Range_Main": "Camp Jackal",
}

# deathType de la API: alive, byplayer, byzone, suicide, logout.
# byzone cubre la zona azul y la zona roja.
DEATH_REASONS = {
    "alive": "vivo",
    "byplayer": "otro jugador",
    "byzone": "zona",
    "suicide": "suicidio",
    "logout": "desconexión",
}


def death_reason(death_type):
    """Traduce un `deathType` de PUBG al texto que ve la administración.

    Args:
        death_type: Código de la API, o vacío si la partida no lo trae.

    Returns:
        Texto en español. Si el código no está en el catálogo, se devuelve
        tal cual. Si no hay código, devuelve ``"desconocida"``.
    """
    if not death_type:
        return "desconocida"
    return DEATH_REASONS.get(death_type, death_type)


def map_name(map_id):
    """Traduce un `mapName` de PUBG al nombre del mapa.

    Args:
        map_id: Código de la API, por ejemplo ``"Baltic_Main"``.

    Returns:
        Nombre visible. Si el código no está en el catálogo, se devuelve
        tal cual. Si no hay código, devuelve una cadena vacía.
    """
    if not map_id:
        return ""
    return MAP_NAMES.get(map_id, map_id)
