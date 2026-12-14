"""Conversiones tolerantes para números que llegan desde PUBG o de un formulario.

Si el valor no se puede leer, se usa el default. Así una stat mal formada no
tira abajo la partida completa.
"""


def as_int(value, default=0):
    """Convierte ``value`` a ``int``.

    Args:
        value: Número, texto numérico entero, o cualquier otra cosa.
        default: Lo que se devuelve si la conversión falla.

    Returns:
        El entero, o ``default``.
    """
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def as_float(value, default=0.0):
    """Convierte ``value`` a ``float``.

    Args:
        value: Número, texto numérico, o cualquier otra cosa.
        default: Lo que se devuelve si la conversión falla.

    Returns:
        El flotante, o ``default``.
    """
    try:
        return float(value)
    except (TypeError, ValueError):
        return default
