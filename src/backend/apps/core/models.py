"""Partidas, jugadores y el torneo opcional que puede agruparlas.

El nick del jugador es la clave primaria: no hay un id aparte ni un
renombrado. El torneo queda en el modelo por las partidas ya cargadas; la
interfaz actual no lo crea ni lo edita. Al volver a importar una partida se
conservan el torneo y la marca de calentamiento.
"""

import uuid

from django.db import models
from django.utils import timezone


class Tournament(models.Model):
    """Torneo con un nombre, un texto de reglas y un rango de fechas.

    Hoy ninguna vista lo escribe. Sigue existiendo porque ``Match`` puede
    apuntar a uno y esa relación se conserva al reimportar.
    """

    name = models.CharField(max_length=100)
    rules = models.TextField()
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()

    def __str__(self):
        return self.name


class Player(models.Model):
    """Jugador identificado por su nick de PUBG."""

    NAME_MAX_LENGTH = 100

    name = models.CharField(primary_key=True, max_length=NAME_MAX_LENGTH)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.name


class Match(models.Model):
    """Una partida custom.

    ``training`` la deja fuera de la tabla acumulada (calentamiento) pero
    sigue visible en el historial y en el tablero. ``discarded`` es un
    borrado lógico: la fila se queda para que una carga masiva no la reviva.
    """

    MAP_NAME_MAX_LENGTH = 100

    match_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    training = models.BooleanField(default=False)
    tournament = models.ForeignKey(
        Tournament,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )
    created_at = models.DateTimeField(default=timezone.now)
    map_name = models.CharField(max_length=MAP_NAME_MAX_LENGTH)
    discarded = models.BooleanField(default=False)
    discarded_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return str(self.match_id)


class MatchRecord(models.Model):
    """Fila de un jugador dentro de una partida. De acá sale el puntaje."""

    DEATH_TYPE_MAX_LENGTH = 50

    match = models.ForeignKey(Match, on_delete=models.CASCADE)
    player = models.ForeignKey(Player, on_delete=models.CASCADE)
    kills = models.IntegerField(default=0)
    assists = models.IntegerField(default=0)
    damage_dealt = models.FloatField(default=0.0)
    time_survived = models.FloatField(default=0.0)
    win_place = models.IntegerField(default=0)
    death_type = models.CharField(
        max_length=DEATH_TYPE_MAX_LENGTH,
        blank=True,
        null=True,
    )

    def __str__(self):
        return f"{self.player.name} in match {self.match.match_id}"
