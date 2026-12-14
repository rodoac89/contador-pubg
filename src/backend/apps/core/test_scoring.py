"""La fórmula de puntaje queda fija aunque se muevan las vistas."""

from django.test import SimpleTestCase

from apps.core.scoring import points_for, standings_rows


class Named:
    def __init__(self, name):
        self.name = name


class Row:
    def __init__(self, name, kills, win_place, death_type, damage):
        self.player = Named(name)
        self.kills = kills
        self.win_place = win_place
        self.death_type = death_type
        self.damage_dealt = damage


class PointsForTests(SimpleTestCase):
    def test_win_adds_one_point_on_top_of_kills(self):
        self.assertEqual(points_for(3, 1, "byplayer"), 4)

    def test_zone_death_subtracts_one_point(self):
        self.assertEqual(points_for(1, 4, "byzone"), 0)
        self.assertEqual(points_for(0, 2, "byzone"), -1)

    def test_warmup_row_uses_the_same_formula(self):
        self.assertEqual(points_for(8, 1, "alive"), 9)

    def test_missing_death_is_not_a_zone_death(self):
        self.assertEqual(points_for(2, 3, None), 2)
        self.assertEqual(points_for(2, 3, ""), 2)


class StandingsRowsTests(SimpleTestCase):
    def test_sums_damage_and_sorts_by_score_then_name(self):
        rows = standings_rows(
            [
                Row("zeta", 1, 2, "byplayer", 10),
                Row("alfa", 1, 2, "byplayer", 0.5),
                Row("alfa", 0, 1, "byzone", 1.5),
            ]
        )
        self.assertEqual([row["player"] for row in rows], ["alfa", "zeta"])
        alfa = rows[0]
        self.assertEqual(alfa["matches"], 2)
        self.assertEqual(alfa["kills"], 1)
        self.assertEqual(alfa["wins"], 1)
        self.assertEqual(alfa["zoneDeaths"], 1)
        self.assertEqual(alfa["score"], 1)
        self.assertEqual(alfa["damage"], 2.0)
        self.assertEqual(rows[1]["score"], 1)
