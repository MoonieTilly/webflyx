from django.utils import timezone

from ..integrations import youtube
from ..models import SyncLog, YoutubeChannelStats, YoutubeVideoStats


def run():
    """Fetch YouTube channel + video data and upsert it into the database.

    Returns the created SyncLog.
    """
    started_at = timezone.now()
    log = SyncLog.objects.create(
        source=SyncLog.SOURCE_YOUTUBE, started_at=started_at, status=SyncLog.STATUS_ERROR
    )
    try:
        credentials = youtube.load_credentials()
        channel = youtube.get_channel_stats(credentials)
        if channel is None:
            raise RuntimeError("YouTube API returned no channel for the authorized account.")

        stats = channel.get("statistics", {})
        YoutubeChannelStats.objects.create(
            subscriber_count=int(stats.get("subscriberCount", 0)),
            view_count=int(stats.get("viewCount", 0)),
            video_count=int(stats.get("videoCount", 0)),
        )

        uploads_playlist_id = (
            channel.get("contentDetails", {})
            .get("relatedPlaylists", {})
            .get("uploads")
        )
        video_count = 0
        if uploads_playlist_id:
            video_ids = youtube.get_uploaded_video_ids(credentials, uploads_playlist_id)
            videos = youtube.get_video_stats(credentials, video_ids)
            analytics = youtube.get_video_analytics(credentials, video_ids)

            for item in videos:
                video_id = item["id"]
                video_stats = item.get("statistics", {})
                extra = analytics.get(video_id, {})
                YoutubeVideoStats.objects.update_or_create(
                    youtube_video_id=video_id,
                    defaults={
                        "title": item.get("snippet", {}).get("title", ""),
                        "views": int(video_stats.get("viewCount", 0)),
                        "likes": int(video_stats.get("likeCount", 0)),
                        "comments": int(video_stats.get("commentCount", 0)),
                        "watch_time_minutes": extra.get("watch_time_minutes"),
                        "average_view_duration": extra.get("average_view_duration"),
                    },
                )
            video_count = len(videos)

        log.status = SyncLog.STATUS_SUCCESS
        log.message = f"Synced channel stats and {video_count} videos."
    except Exception as exc:  # noqa: BLE001 - want to record any failure in the log
        log.status = SyncLog.STATUS_ERROR
        log.message = str(exc)
        raise
    finally:
        log.finished_at = timezone.now()
        log.save(update_fields=["status", "message", "finished_at"])
    return log
