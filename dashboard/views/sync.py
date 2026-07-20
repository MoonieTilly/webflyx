from django.contrib import messages
from django.shortcuts import redirect, render

from ..integrations.steam import SteamConfigError
from ..integrations.youtube import YoutubeAuthError
from ..models import SyncLog
from ..services import steam_sync, youtube_sync


def settings_page(request):
    sync_logs = SyncLog.objects.all()[:10]
    return render(request, "dashboard/settings.html", {"sync_logs": sync_logs})


def sync_youtube(request):
    if request.method == "POST":
        try:
            log = youtube_sync.run()
            messages.success(request, log.message)
        except YoutubeAuthError as exc:
            messages.error(request, str(exc))
        except Exception as exc:  # noqa: BLE001 - surface any sync failure to the user
            messages.error(request, f"YouTube sync failed: {exc}")
    return redirect("settings_page")


def sync_steam(request):
    if request.method == "POST":
        try:
            log = steam_sync.run()
            messages.success(request, log.message)
        except SteamConfigError as exc:
            messages.error(request, str(exc))
        except Exception as exc:  # noqa: BLE001 - surface any sync failure to the user
            messages.error(request, f"Steam sync failed: {exc}")
    return redirect("settings_page")
