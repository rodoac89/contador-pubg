"""Catálogo de mapas y la forma del dict que después se guarda."""

from unittest.mock import Mock, patch

from django.test import SimpleTestCase

from apps.pubg import gateway
from apps.pubg.catalogs import death_reason, map_name

MATCH_ID = "11111111-1111-1111-1111-111111111111"


def _match_json():
    return {
        "data": {
            "id": MATCH_ID,
            "attributes": {
                "createdAt": "2024-05-01T12:00:00Z",
                "mapName": "Baltic_Main",
                "isCustomMatch": True,
            },
        },
        "included": [
            {
                "type": "roster",
                "attributes": {},
            },
            {
                "type": "participant",
                "attributes": {
                    "stats": {
                        "name": "otro",
                        "winPlace": 2,
                        "kills": 5,
                        "assists": 0,
                        "damageDealt": 80,
                        "timeSurvived": 400,
                        "deathType": "byzone",
                    }
                },
            },
            {
                "type": "participant",
                "attributes": {
                    "stats": {
                        "name": "slyfoxcl",
                        "winPlace": 1,
                        "kills": 3,
                        "assists": 1,
                        "damageDealt": 250.5,
                        "timeSurvived": 1200,
                        "deathType": "byplayer",
                    }
                },
            },
        ],
    }


class CatalogTests(SimpleTestCase):
    def test_known_maps_and_deaths_are_translated(self):
        self.assertEqual(map_name("Baltic_Main"), "Erangel")
        self.assertEqual(map_name("Erangel_Main"), "Erangel")
        self.assertEqual(map_name("Desert_Main"), "Miramar")
        self.assertEqual(death_reason("byzone"), "zona")
        self.assertEqual(death_reason("byplayer"), "otro jugador")

    def test_unknown_codes_pass_through_and_empty_values_have_a_fallback(self):
        self.assertEqual(map_name("Mapa_Nuevo"), "Mapa_Nuevo")
        self.assertEqual(map_name(""), "")
        self.assertEqual(map_name(None), "")
        self.assertEqual(death_reason("algo-raro"), "algo-raro")
        self.assertEqual(death_reason(""), "desconocida")
        self.assertEqual(death_reason(None), "desconocida")


class GetMatchesShapeTests(SimpleTestCase):
    def tearDown(self):
        gateway._api = None

    def test_participants_are_ordered_and_the_map_is_translated(self):
        client = Mock()
        client.fetch_custom_match.return_value = [_match_json()]
        with patch.dict("os.environ", {"PUBG_API_KEY": "test-key"}):
            with patch("apps.pubg.gateway.PUBGAPI", return_value=client):
                gateway._api = None
                result = gateway.get_matches("slyfoxcl", bulk=True)

        client.fetch_custom_match.assert_called_once_with("slyfoxcl")
        match = result[MATCH_ID]
        self.assertEqual(match["map"], "Erangel")
        self.assertEqual(match["mapName"], "Baltic_Main")
        self.assertEqual(
            [row["name"] for row in match["participants"]],
            ["slyfoxcl", "otro"],
        )
        self.assertEqual(match["participants"][1]["deathType"], "byzone")
