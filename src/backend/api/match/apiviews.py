"""Vistas de partidas.

Las rutas públicas (tabla, historial y tablero) no piden token. Cargar,
listar para la administración, ver el detalle, marcar calentamiento y
descartar sí: hace falta una cuenta con ``is_staff``.
"""

from django.db.models import Count
from rest_framework.response import Response
from rest_framework.status import (
    HTTP_200_OK,
    HTTP_201_CREATED,
    HTTP_400_BAD_REQUEST,
    HTTP_404_NOT_FOUND,
)
from rest_framework.views import APIView

from api.permissions import IsAdmin
from apps.core.exceptions import MatchPersistenceError
from apps.core.matches import discard_match, get_match_by_id
from apps.core.models import Match as MatchModel
from apps.core.persistence import save_match
from apps.core.standings import get_match_boards, get_matches_record, get_player_matches

from .presentation import match_detail, match_summary, player_name_from_request


class LoadMatchView(APIView):
    """Trae partidas custom desde PUBG y las guarda.

    Sin query ``bulk`` guarda solo la más reciente. Con ``bulk=true`` o
    ``bulk=1`` guarda el lote.
    """

    permission_classes = [IsAdmin]

    def post(self, request, *args, **kwargs):
        player_name = player_name_from_request(request)
        if player_name is None:
            return Response(
                {"detail": "Ingresa el usuario para traer las partidas."},
                status=HTTP_400_BAD_REQUEST,
            )

        bulk = request.GET.get("bulk", "false") in ["true", "1"]
        try:
            saved = save_match(player_name, bulk=bulk)
        except MatchPersistenceError as exc:
            return Response({"detail": exc.detail}, status=exc.status_code)

        return Response(
            {
                "saved": len(saved),
                "matches": [str(match.match_id) for match in saved],
            },
            status=HTTP_201_CREATED,
        )


class MatchRecordView(APIView):
    """Tabla acumulada. No incluye calentamiento ni partidas descartadas."""

    def get(self, request):
        return Response(get_matches_record(), status=HTTP_200_OK)


class PlayerMatchesView(APIView):
    """Historial de un jugador, con calentamiento y sin descartadas."""

    def get(self, request, player_name):
        history = get_player_matches(player_name)
        if history is None:
            return Response({"detail": "No se encontró el jugador."}, status=HTTP_404_NOT_FOUND)
        return Response(history, status=HTTP_200_OK)


class MatchBoardView(APIView):
    """Una tabla por partida vigente, de la más nueva a la más vieja."""

    def get(self, request):
        return Response(get_match_boards(), status=HTTP_200_OK)


class MatchListView(APIView):
    """Listado de administración. Omite las descartadas."""

    permission_classes = [IsAdmin]

    def get(self, request):
        matches = (
            MatchModel.objects.filter(discarded=False)
            .annotate(participant_count=Count("matchrecord"))
            .order_by("-created_at", "match_id")
        )
        return Response([match_summary(match) for match in matches], status=HTTP_200_OK)


class MatchDetailView(APIView):
    """Detalle, calentamiento y descarte de una partida."""

    permission_classes = [IsAdmin]

    def get(self, request, match_id):
        match = get_match_by_id(match_id)
        if match is None or match.discarded:
            return Response({"detail": "No se encontró la partida."}, status=HTTP_404_NOT_FOUND)
        return Response(match_detail(match), status=HTTP_200_OK)

    def delete(self, request, match_id):
        """Descarte lógico. Responde 200 aunque ya estuviera descartada."""
        match = discard_match(match_id)
        if match is None:
            return Response({"detail": "No se encontró la partida."}, status=HTTP_404_NOT_FOUND)
        return Response(
            {"matchId": str(match.match_id), "discarded": True},
            status=HTTP_200_OK,
        )

    def patch(self, request, match_id):
        """Cambia solo ``training``. El cuerpo tiene que traer un booleano."""
        match = get_match_by_id(match_id)
        if match is None or match.discarded:
            return Response({"detail": "No se encontró la partida."}, status=HTTP_404_NOT_FOUND)
        training = request.data.get("training")
        if not isinstance(training, bool):
            return Response(
                {"detail": "Indica si la partida es de entrenamiento."},
                status=HTTP_400_BAD_REQUEST,
            )
        match.training = training
        match.save(update_fields=["training"])
        return Response(match_detail(match), status=HTTP_200_OK)
