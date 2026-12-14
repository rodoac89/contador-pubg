"""Chequeo de que el proceso responde. Lo usa el healthcheck de Docker."""

import datetime

from rest_framework.response import Response
from rest_framework.status import HTTP_200_OK
from rest_framework.views import APIView


class HealthCheckAPIView(APIView):
    """Responde 200 si el proceso está arriba.

    ``database`` es un texto fijo: esta vista no abre una conexión. Docker
    solo mira el código HTTP.
    """

    def get(self, request, *args, **kwargs):
        return Response(
            {
                "status": "OK",
                "timestamp": datetime.datetime.now(),
                "database": "connected",
            },
            status=HTTP_200_OK,
        )
