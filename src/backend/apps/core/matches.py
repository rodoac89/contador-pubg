"""Lectura y descarte de partidas ya guardadas."""

from django.core.exceptions import ValidationError
from django.utils import timezone

from .models import Match


def get_match_by_id(match_id):
    """Busca una partida por su UUID, esté o no descartada.

    Args:
        match_id: UUID o texto que se pueda leer como UUID.

    Returns:
        La partida, o ``None`` si no existe o el id no es un UUID.
    """
    try:
        return Match.objects.filter(match_id=match_id).first()
    except (ValueError, ValidationError):
        return None


def discard_match(match_id):
    """Marca la partida como descartada sin borrar la fila.

    La fila se conserva para que una carga posterior no la vuelva a crear.
    Si ya estaba descartada, no se toca la fecha.

    Args:
        match_id: UUID de la partida.

    Returns:
        La partida, o ``None`` si no existe.
    """
    match = get_match_by_id(match_id)
    if match is None:
        return None
    if not match.discarded:
        match.discarded = True
        match.discarded_at = timezone.now()
        match.save(update_fields=["discarded", "discarded_at"])
    return match
