from unittest import mock

from django.test import TestCase, override_settings

from dashboard.models import SteamGame, SteamPlayerSummary, SyncLog
from dashboard.services import steam_sync

OWNED_GAMES_RESPONSE = {
    "response": {
        "games": [
            {
                "appid": 620,
                "name": "Portal 2",
                "playtime_forever": 1200,
                "playtime_2weeks": 60,
                "img_icon_url": "abc123",
            }
        ]
    }
}

PLAYER_SUMMARY_RESPONSE = {
    "response": {
        "players": [
            {
                "personaname": "TestPlayer",
                "avatarfull": "https://example.com/avatar.jpg",
                "profileurl": "https://steamcommunity.com/id/testplayer/",
            }
        ]
    }
}


@override_settings(STEAM_API_KEY="fake-key", STEAM_ID64="76500000000000000")
class SteamSyncTests(TestCase):
    @mock.patch("dashboard.integrations.steam.requests.get")
    def test_sync_upserts_games_and_player(self, mock_get):
        def fake_get(url, params=None, timeout=None):
            response = mock.Mock()
            response.raise_for_status = mock.Mock()
            if "GetOwnedGames" in url:
                response.json.return_value = OWNED_GAMES_RESPONSE
            else:
                response.json.return_value = PLAYER_SUMMARY_RESPONSE
            return response

        mock_get.side_effect = fake_get

        log = steam_sync.run()

        self.assertEqual(log.status, SyncLog.STATUS_SUCCESS)
        game = SteamGame.objects.get(appid=620)
        self.assertEqual(game.name, "Portal 2")
        self.assertEqual(game.playtime_forever_minutes, 1200)
        player = SteamPlayerSummary.objects.get()
        self.assertEqual(player.persona_name, "TestPlayer")

    @mock.patch("dashboard.integrations.steam.requests.get")
    def test_sync_records_failure(self, mock_get):
        mock_get.side_effect = RuntimeError("boom")

        with self.assertRaises(RuntimeError):
            steam_sync.run()

        log = SyncLog.objects.get()
        self.assertEqual(log.status, SyncLog.STATUS_ERROR)
        self.assertIn("boom", log.message)


class SteamSyncConfigTests(TestCase):
    @override_settings(STEAM_API_KEY="", STEAM_ID64="")
    def test_sync_without_config_raises_and_logs(self):
        from dashboard.integrations.steam import SteamConfigError

        with self.assertRaises(SteamConfigError):
            steam_sync.run()

        log = SyncLog.objects.get()
        self.assertEqual(log.status, SyncLog.STATUS_ERROR)
