from django.urls import path

from .views import dashboard, pipeline, stats, sync

urlpatterns = [
    path("", dashboard.overview, name="dashboard_overview"),
    path("pipeline/", pipeline.pipeline_board, name="pipeline_board"),
    path("pipeline/new/", pipeline.video_new, name="video_new"),
    path("pipeline/<int:pk>/", pipeline.video_detail, name="video_detail"),
    path("pipeline/<int:pk>/edit/", pipeline.video_edit, name="video_edit"),
    path("pipeline/<int:pk>/move/", pipeline.video_move_stage, name="video_move_stage"),
    path("pipeline/<int:pk>/delete/", pipeline.video_delete, name="video_delete"),
    path("pipeline/<int:pk>/links/", pipeline.video_add_link, name="video_add_link"),
    path(
        "pipeline/<int:pk>/links/<int:link_id>/toggle/",
        pipeline.video_link_toggle,
        name="video_link_toggle",
    ),
    path(
        "pipeline/<int:pk>/links/<int:link_id>/delete/",
        pipeline.video_link_delete,
        name="video_link_delete",
    ),
    path("stats/youtube/", stats.youtube_stats, name="youtube_stats"),
    path("stats/steam/", stats.steam_stats, name="steam_stats"),
    path("settings/", sync.settings_page, name="settings_page"),
    path("sync/youtube/", sync.sync_youtube, name="sync_youtube"),
    path("sync/steam/", sync.sync_steam, name="sync_steam"),
]
