"""CRUD mínimo de jugadores.

El segmento ``all`` en el GET no es un nick: pide la lista completa. Por eso
un jugador que se llame exactamente ``all`` no se puede leer por esta ruta.
El alta y el borrado responden con los textos en inglés que ya tenía la API.
"""

from rest_framework.response import Response
from rest_framework.status import HTTP_200_OK, HTTP_400_BAD_REQUEST, HTTP_404_NOT_FOUND
from rest_framework.views import APIView

from apps.core.players import create_player, delete_player, get_all_players, get_player


class PlayerApiView(APIView):
    """Lee, crea y borra jugadores. No calcula el puntaje."""

    def get(self, request, player_name=None, *args, **kwargs):
        if player_name == "all":
            return Response(get_all_players(), status=HTTP_200_OK)

        if player_name is not None:
            player = get_player(player_name)
            if player is None:
                return Response({"detail": "Player not found."}, status=HTTP_404_NOT_FOUND)
            return Response(player, status=HTTP_200_OK)

        # La ruta de alta no trae un nick.
        return Response({"detail": "Player not found."}, status=HTTP_404_NOT_FOUND)

    def post(self, request, *args, **kwargs):
        player_name = request.data.get("name")
        if not player_name:
            return Response(
                {"detail": "Player name is required."},
                status=HTTP_400_BAD_REQUEST,
            )
        player = create_player(player_name)
        if player is None:
            return Response(
                {"detail": "Player creation not successful."},
                status=HTTP_400_BAD_REQUEST,
            )
        return Response(player, status=HTTP_200_OK)

    def delete(self, request, player_name, *args, **kwargs):
        if delete_player(player_name):
            return Response({"detail": "Player deleted successfully."}, status=HTTP_200_OK)
        return Response(
            {"detail": "Player deletion not successful."},
            status=HTTP_400_BAD_REQUEST,
        )
