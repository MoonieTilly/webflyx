from django.shortcuts import render

from ..models import SteamGame, SteamPlayerSummary, YoutubeChannelStats, YoutubeVideoStats


def youtube_stats(request):
    channel_stats = YoutubeChannelStats.objects.order_by("-synced_at").first()
    video_stats = YoutubeVideoStats.objects.all()
    return render(
        request,
        "dashboard/stats_youtube.html",
        {"channel_stats": channel_stats, "video_stats": video_stats},
    )


def steam_stats(request):
    games = SteamGame.objects.all()
    player = SteamPlayerSummary.objects.order_by("-synced_at").first()
    return render(request, "dashboard/stats_steam.html", {"games": games, "player": player})
