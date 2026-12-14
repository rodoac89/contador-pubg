"""El recurso /api/player/ conserva sus textos y sus códigos."""

from django.test import TestCase


class PlayerApiTests(TestCase):
    def test_create_list_get_and_delete(self):
        missing = self.client.get("/api/player/nadie/")
        self.assertEqual(missing.status_code, 404)
        self.assertEqual(missing.json()["detail"], "Player not found.")

        created = self.client.post(
            "/api/player/create",
            data={"name": "slyfoxcl"},
            content_type="application/json",
        )
        self.assertEqual(created.status_code, 200)
        self.assertEqual(created.json(), {"name": "slyfoxcl", "totalPoints": 0})

        again = self.client.post(
            "/api/player/create",
            data={"name": "slyfoxcl"},
            content_type="application/json",
        )
        self.assertEqual(again.status_code, 200)
        self.assertEqual(again.json()["totalPoints"], 0)

        one = self.client.get("/api/player/slyfoxcl/")
        self.assertEqual(one.status_code, 200)
        self.assertEqual(one.json()["name"], "slyfoxcl")

        listed = self.client.get("/api/player/all/")
        self.assertEqual(listed.status_code, 200)
        self.assertEqual(listed.json(), [{"name": "slyfoxcl", "totalPoints": 0}])

        empty = self.client.post(
            "/api/player/create",
            data={},
            content_type="application/json",
        )
        self.assertEqual(empty.status_code, 400)
        self.assertEqual(empty.json()["detail"], "Player name is required.")

        removed = self.client.delete("/api/player/slyfoxcl/")
        self.assertEqual(removed.status_code, 200)
        self.assertEqual(removed.json()["detail"], "Player deleted successfully.")

        failed = self.client.delete("/api/player/slyfoxcl/")
        self.assertEqual(failed.status_code, 400)
        self.assertEqual(failed.json()["detail"], "Player deletion not successful.")

    def test_create_route_without_a_name_is_not_a_player(self):
        response = self.client.get("/api/player/create")
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["detail"], "Player not found.")

    def test_the_word_all_lists_players_instead_of_reading_that_nick(self):
        self.client.post(
            "/api/player/create",
            data={"name": "all"},
            content_type="application/json",
        )
        listed = self.client.get("/api/player/all/")
        self.assertEqual(listed.status_code, 200)
        self.assertEqual(listed.json()[0]["name"], "all")
