from django.utils import timezone

from ..integrations import steam
from ..models import SteamGame, SteamPlayerSummary, SyncLog


def run():
    """Fetch Steam data and upsert it into the database. Returns the created SyncLog."""
    started_at = timezone.now()
    log = SyncLog.objects.create(
        source=SyncLog.SOURCE_STEAM, started_at=started_at, status=SyncLog.STATUS_ERROR
    )
    try:
        games = steam.get_owned_games()
        for game in games:
            SteamGame.objects.update_or_create(
                appid=game["appid"],
                defaults={
                    "name": game.get("name", ""),
                    "playtime_forever_minutes": game.get("playtime_forever", 0),
                    "playtime_2weeks_minutes": game.get("playtime_2weeks"),
                    "icon_url": _icon_url(game),
                },
            )

        player = steam.get_player_summary()
        if player:
            SteamPlayerSummary.objects.create(
                persona_name=player.get("personaname", ""),
                avatar_url=player.get("avatarfull", ""),
                profile_url=player.get("profileurl", ""),
            )

        log.status = SyncLog.STATUS_SUCCESS
        log.message = f"Synced {len(games)} games."
    except Exception as exc:  # noqa: BLE001 - want to record any failure in the log
        log.status = SyncLog.STATUS_ERROR
        log.message = str(exc)
        raise
    finally:
        log.finished_at = timezone.now()
        log.save(update_fields=["status", "message", "finished_at"])
    return log


def _icon_url(game):
    appid = game.get("appid")
    icon_hash = game.get("img_icon_url")
    if not appid or not icon_hash:
        return ""
    return f"https://media.steampowered.com/steamcommunity/public/images/apps/{appid}/{icon_hash}.jpg"
