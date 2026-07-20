from unittest import mock

from django.test import TestCase

from dashboard.integrations.youtube import YoutubeAuthError
from dashboard.models import SyncLog, YoutubeChannelStats, YoutubeVideoStats
from dashboard.services import youtube_sync

FAKE_CHANNEL = {
    "statistics": {"subscriberCount": "100", "viewCount": "5000", "videoCount": "10"},
    "contentDetails": {"relatedPlaylists": {"uploads": "UUfakeuploads"}},
}

FAKE_VIDEOS = [
    {
        "id": "vid123",
        "snippet": {"title": "My Video"},
        "statistics": {"viewCount": "42", "likeCount": "5", "commentCount": "1"},
    }
]

FAKE_ANALYTICS = {"vid123": {"watch_time_minutes": 100, "average_view_duration": 60}}


class YoutubeSyncTests(TestCase):
    @mock.patch("dashboard.services.youtube_sync.youtube")
    def test_sync_upserts_channel_and_video_stats(self, mock_youtube):
        mock_youtube.load_credentials.return_value = mock.Mock()
        mock_youtube.get_channel_stats.return_value = FAKE_CHANNEL
        mock_youtube.get_uploaded_video_ids.return_value = ["vid123"]
        mock_youtube.get_video_stats.return_value = FAKE_VIDEOS
        mock_youtube.get_video_analytics.return_value = FAKE_ANALYTICS

        log = youtube_sync.run()

        self.assertEqual(log.status, SyncLog.STATUS_SUCCESS)
        channel_stats = YoutubeChannelStats.objects.get()
        self.assertEqual(channel_stats.subscriber_count, 100)

        video_stats = YoutubeVideoStats.objects.get(youtube_video_id="vid123")
        self.assertEqual(video_stats.views, 42)
        self.assertEqual(video_stats.watch_time_minutes, 100)

    @mock.patch("dashboard.services.youtube_sync.youtube")
    def test_sync_without_token_raises_and_logs(self, mock_youtube):
        mock_youtube.load_credentials.side_effect = YoutubeAuthError("no token")

        with self.assertRaises(YoutubeAuthError):
            youtube_sync.run()

        log = SyncLog.objects.get()
        self.assertEqual(log.status, SyncLog.STATUS_ERROR)
        self.assertIn("no token", log.message)
