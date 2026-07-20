from django.shortcuts import render

from ..models import (
    SteamGame,
    SteamPlayerSummary,
    SyncLog,
    Video,
    YoutubeChannelStats,
)


def overview(request):
    stage_counts = [
        (value, label, Video.objects.filter(stage=value).count())
        for value, label in Video.STAGE_CHOICES
    ]
    channel_stats = YoutubeChannelStats.objects.order_by("-synced_at").first()
    steam_summary = SteamPlayerSummary.objects.order_by("-synced_at").first()
    top_games = SteamGame.objects.order_by("-playtime_2weeks_minutes")[:5]
    last_youtube_sync = SyncLog.objects.filter(source=SyncLog.SOURCE_YOUTUBE).first()
    last_steam_sync = SyncLog.objects.filter(source=SyncLog.SOURCE_STEAM).first()
    recent_videos = Video.objects.all()[:5]

    return render(
        request,
        "dashboard/dashboard.html",
        {
            "stage_counts": stage_counts,
            "channel_stats": channel_stats,
            "steam_summary": steam_summary,
            "top_games": top_games,
            "last_youtube_sync": last_youtube_sync,
            "last_steam_sync": last_steam_sync,
            "recent_videos": recent_videos,
        },
    )
