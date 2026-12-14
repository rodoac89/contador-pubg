"""Errores de la carga de partidas.

Las tres heredan de ``MatchPersistenceError``. La vista de carga atrapa esa
base y responde con ``status_code`` y ``detail``, así cada caso tiene su HTTP
sin un ``if`` por subclase.
"""


class MatchPersistenceError(Exception):
    """No se pudieron guardar las partidas obtenidas del gateway.

    Attributes:
        status_code: Código HTTP que debe devolver la vista. 500 en la base.
        detail: Texto que viaja en el cuerpo JSON.
    """

    status_code = 500
    default_detail = "No se pudieron guardar las partidas."

    def __init__(self, detail=None):
        self.detail = detail or self.default_detail
        super().__init__(self.detail)


class MatchFetchError(MatchPersistenceError):
    """PUBG no respondió, o el JSON de una partida no se puede usar."""

    status_code = 502


class MatchPlayerNotFoundError(MatchPersistenceError):
    """El nick no existe en el shard de PUBG que consulta el cliente."""

    status_code = 404
    default_detail = "No se encontró al jugador en PUBG."
