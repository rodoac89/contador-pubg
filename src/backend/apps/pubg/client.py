"""Cliente HTTP de la API de PUBG (https://api.pubg.com)."""

import requests

# La carga masiva se detiene al llegar a esta cantidad de partidas custom.
# El historial que devuelve el endpoint de jugadores es corto; 14 es el tope
# que la aplicación usa desde el inicio.
BULK_MATCH_LIMIT = 14

REQUEST_TIMEOUT_SECONDS = 30


class PUBGAPI:
    """Habla con un shard de PUBG. Por defecto es Steam.

    Args:
        api_key: Token del portal de desarrolladores. Va en el header Bearer.
        platform: Shard de la URL, por ejemplo ``"steam"``.
    """

    def __init__(self, api_key="", platform="steam"):
        self.api_key = api_key
        self.base_url = f"https://api.pubg.com/shards/{platform}"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Accept": "application/vnd.api+json",
        }

    def fetch_custom_match(self, player_name="", items=BULK_MATCH_LIMIT):
        """Devuelve las partidas custom recientes de un jugador.

        La API entrega el historial del más reciente al más antiguo. Se pide
        cada partida y se conservan solo las que tienen ``isCustomMatch``.
        El recorrido se corta al juntar ``items`` partidas custom.

        Args:
            player_name: Nick exacto en PUBG.
            items: Cuántas partidas custom guardar como máximo.

        Returns:
            Lista de documentos JSON de partida, en el orden de la API.

        Raises:
            ValueError: El nick no existe en ese shard.
            requests.HTTPError: La API respondió con un error HTTP.
            requests.RequestException: No hubo respuesta usable.
        """
        response = requests.get(
            f"{self.base_url}/players",
            params={"filter[playerNames]": player_name},
            headers=self.headers,
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        players = response.json().get("data", [])
        if not players:
            raise ValueError(f"No se encontró al jugador {player_name!r}.")

        custom_matches = []
        # La misma forma que documenta la API. Si el JSON no la trae, el
        # error sube y la carga responde 502 en vez de guardar un lote vacío.
        for player_match in players[0]["relationships"]["matches"]["data"]:
            match_id = player_match["id"]
            response = requests.get(
                f"{self.base_url}/matches/{match_id}",
                headers=self.headers,
                timeout=REQUEST_TIMEOUT_SECONDS,
            )
            response.raise_for_status()
            match_json = response.json()
            is_custom = match_json["data"].get("attributes", {}).get("isCustomMatch") is True
            if is_custom:
                custom_matches.append(match_json)
            if len(custom_matches) >= items:
                break
        return custom_matches
