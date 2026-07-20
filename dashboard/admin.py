from django.contrib import admin

from .models import (
    SteamGame,
    SteamPlayerSummary,
    SyncLog,
    Video,
    VideoLink,
    YoutubeChannelStats,
    YoutubeVideoStats,
)


class VideoLinkInline(admin.TabularInline):
    model = VideoLink
    extra = 0


@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    list_display = ("title", "stage", "target_date", "published_date", "updated_at")
    list_filter = ("stage",)
    search_fields = ("title", "notes")
    inlines = [VideoLinkInline]


@admin.register(VideoLink)
class VideoLinkAdmin(admin.ModelAdmin):
    list_display = ("label", "video", "kind", "done", "created_at")
    list_filter = ("kind", "done")


@admin.register(YoutubeChannelStats)
class YoutubeChannelStatsAdmin(admin.ModelAdmin):
    list_display = ("subscriber_count", "view_count", "video_count", "synced_at")


@admin.register(YoutubeVideoStats)
class YoutubeVideoStatsAdmin(admin.ModelAdmin):
    list_display = ("title", "youtube_video_id", "views", "likes", "comments", "synced_at")
    search_fields = ("title", "youtube_video_id")


@admin.register(SteamGame)
class SteamGameAdmin(admin.ModelAdmin):
    list_display = ("name", "appid", "playtime_forever_minutes", "playtime_2weeks_minutes", "synced_at")
    search_fields = ("name",)


@admin.register(SteamPlayerSummary)
class SteamPlayerSummaryAdmin(admin.ModelAdmin):
    list_display = ("persona_name", "synced_at")


@admin.register(SyncLog)
class SyncLogAdmin(admin.ModelAdmin):
    list_display = ("source", "status", "started_at", "finished_at")
    list_filter = ("source", "status")
