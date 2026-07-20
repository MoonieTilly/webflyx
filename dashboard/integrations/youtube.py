import datetime
import os

from django.conf import settings

SCOPES = [
    "https://www.googleapis.com/auth/youtube.readonly",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
]


class YoutubeAuthError(Exception):
    """Raised when no valid YouTube OAuth token is available."""


def load_credentials():
    """Load saved OAuth credentials, refreshing them if expired.

    Requires that scripts/youtube_auth_setup.py has already been run once to
    produce the token file.
    """
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials

    token_file = settings.YOUTUBE_TOKEN_FILE
    if not os.path.exists(token_file):
        raise YoutubeAuthError(
            "No YouTube token found. Run `python scripts/youtube_auth_setup.py` first."
        )

    credentials = Credentials.from_authorized_user_file(token_file, SCOPES)
    if credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())
        with open(token_file, "w") as fh:
            fh.write(credentials.to_json())
    return credentials


def _data_client(credentials):
    from googleapiclient.discovery import build

    return build("youtube", "v3", credentials=credentials)


def _analytics_client(credentials):
    from googleapiclient.discovery import build

    return build("youtubeAnalytics", "v2", credentials=credentials)


def get_channel_stats(credentials):
    """Return the authorized user's channel snippet/statistics/contentDetails."""
    client = _data_client(credentials)
    response = (
        client.channels()
        .list(part="snippet,statistics,contentDetails", mine=True)
        .execute()
    )
    items = response.get("items", [])
    return items[0] if items else None


def get_uploaded_video_ids(credentials, uploads_playlist_id, max_results=50):
    """Return video IDs from the channel's uploads playlist."""
    client = _data_client(credentials)
    video_ids = []
    page_token = None
    while True:
        response = (
            client.playlistItems()
            .list(
                part="contentDetails",
                playlistId=uploads_playlist_id,
                maxResults=50,
                pageToken=page_token,
            )
            .execute()
        )
        video_ids.extend(
            item["contentDetails"]["videoId"] for item in response.get("items", [])
        )
        page_token = response.get("nextPageToken")
        if not page_token or len(video_ids) >= max_results:
            break
    return video_ids[:max_results]


def get_video_stats(credentials, video_ids):
    """Return video snippet/statistics for a list of video IDs (batched by 50)."""
    if not video_ids:
        return []
    client = _data_client(credentials)
    results = []
    for start in range(0, len(video_ids), 50):
        batch = video_ids[start : start + 50]
        response = (
            client.videos()
            .list(part="snippet,statistics", id=",".join(batch))
            .execute()
        )
        results.extend(response.get("items", []))
    return results


def get_video_analytics(credentials, video_ids):
    """Return a dict of video_id -> {watch_time_minutes, average_view_duration, estimated_revenue}."""
    if not video_ids:
        return {}
    client = _analytics_client(credentials)
    end_date = datetime.date.today()
    start_date = end_date - datetime.timedelta(days=365 * 5)
    response = client.reports().query(
        ids="channel==MINE",
        startDate=start_date.isoformat(),
        endDate=end_date.isoformat(),
        metrics="estimatedMinutesWatched,averageViewDuration",
        dimensions="video",
        filters=f"video=={','.join(video_ids)}",
    ).execute()

    stats = {}
    for row in response.get("rows", []):
        video_id, watch_minutes, avg_duration = row[0], row[1], row[2]
        stats[video_id] = {
            "watch_time_minutes": watch_minutes,
            "average_view_duration": avg_duration,
        }
    return stats
