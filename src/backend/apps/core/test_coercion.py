"""Números mal formados no deben romper el guardado de una partida."""

from datetime import datetime, timezone as dt_timezone

from django.test import SimpleTestCase
from django.utils import timezone

from apps.core.coercion import as_float, as_int
from apps.core.persistence import match_created_at


class CoercionTests(SimpleTestCase):
    def test_as_int_accepts_numbers_and_falls_back(self):
        self.assertEqual(as_int(3), 3)
        self.assertEqual(as_int("4"), 4)
        self.assertEqual(as_int(None), 0)
        self.assertEqual(as_int("3.5"), 0)
        self.assertEqual(as_int("no", default=7), 7)

    def test_as_float_accepts_numbers_and_falls_back(self):
        self.assertEqual(as_float("1.5"), 1.5)
        self.assertEqual(as_float(None), 0.0)
        self.assertEqual(as_float("no", default=2.0), 2.0)


class MatchCreatedAtTests(SimpleTestCase):
    def test_zulu_and_naive_strings_become_aware_utc(self):
        aware = match_created_at("2024-05-01T12:00:00Z")
        naive = match_created_at("2024-05-01T12:00:00")
        expected = datetime(2024, 5, 1, 12, 0, tzinfo=dt_timezone.utc)
        self.assertEqual(aware, expected)
        self.assertEqual(naive, expected)

    def test_unreadable_values_use_the_current_time(self):
        before = timezone.now()
        parsed = match_created_at("no-es-fecha")
        missing = match_created_at(None)
        after = timezone.now()
        self.assertTrue(before <= parsed <= after)
        self.assertTrue(before <= missing <= after)
