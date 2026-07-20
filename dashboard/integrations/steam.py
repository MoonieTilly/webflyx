import requests
from django.conf import settings

STEAM_API_BASE = "https://api.steampowered.com"
REQUEST_TIMEOUT = 10


class SteamConfigError(Exception):
    """Raised when STEAM_API_KEY / STEAM_ID64 are not configured."""


class SteamAPIError(Exception):
    """Raised when the Steam Web API returns an unexpected response."""


def _require_config():
    if not settings.STEAM_API_KEY or not settings.STEAM_ID64:
        raise SteamConfigError(
            "STEAM_API_KEY and STEAM_ID64 must be set in .env before syncing Steam data."
        )


def get_owned_games():
    """Fetch the configured Steam account's owned games.

    Returns a list of dicts with appid, name, playtime_forever, playtime_2weeks, img_icon_url.
    """
    _require_config()
    url = f"{STEAM_API_BASE}/IPlayerService/GetOwnedGames/v0001/"
    params = {
        "key": settings.STEAM_API_KEY,
        "steamid": settings.STEAM_ID64,
        "include_appinfo": 1,
        "include_played_free_games": 1,
        "format": "json",
    }
    response = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()
    payload = response.json()
    response_data = payload.get("response", {})
    return response_data.get("games", [])


def get_player_summary():
    """Fetch the configured Steam account's player summary.

    Returns a dict, or None if the account could not be found.
    """
    _require_config()
    url = f"{STEAM_API_BASE}/ISteamUser/GetPlayerSummaries/v0002/"
    params = {"key": settings.STEAM_API_KEY, "steamids": settings.STEAM_ID64}
    response = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()
    payload = response.json()
    players = payload.get("response", {}).get("players", [])
    return players[0] if players else None
