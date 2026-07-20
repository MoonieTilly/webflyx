from django.test import TestCase
from django.urls import reverse

from dashboard.models import Video, VideoLink


class DashboardOverviewTests(TestCase):
    def test_overview_loads(self):
        response = self.client.get(reverse("dashboard_overview"))
        self.assertEqual(response.status_code, 200)


class PipelineTests(TestCase):
    def test_pipeline_board_loads(self):
        response = self.client.get(reverse("pipeline_board"))
        self.assertEqual(response.status_code, 200)

    def test_create_video(self):
        response = self.client.post(
            reverse("video_new"),
            {"title": "My First Video", "stage": Video.STAGE_IDEA, "notes": ""},
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Video.objects.filter(title="My First Video").exists())

    def test_video_detail(self):
        video = Video.objects.create(title="Test Video")
        response = self.client.get(reverse("video_detail", args=[video.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test Video")

    def test_move_stage(self):
        video = Video.objects.create(title="Test Video", stage=Video.STAGE_IDEA)
        self.client.post(
            reverse("video_move_stage", args=[video.pk]),
            {"stage": Video.STAGE_EDITING},
        )
        video.refresh_from_db()
        self.assertEqual(video.stage, Video.STAGE_EDITING)

    def test_delete_video(self):
        video = Video.objects.create(title="Test Video")
        response = self.client.post(reverse("video_delete", args=[video.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Video.objects.filter(pk=video.pk).exists())

    def test_add_and_toggle_link(self):
        video = Video.objects.create(title="Test Video")
        self.client.post(
            reverse("video_add_link", args=[video.pk]),
            {"kind": VideoLink.KIND_TODO, "label": "Upload thumbnail", "url": ""},
        )
        link = video.links.get()
        self.assertFalse(link.done)
        self.client.post(reverse("video_link_toggle", args=[video.pk, link.pk]))
        link.refresh_from_db()
        self.assertTrue(link.done)


class StatsPageTests(TestCase):
    def test_youtube_stats_loads(self):
        response = self.client.get(reverse("youtube_stats"))
        self.assertEqual(response.status_code, 200)

    def test_steam_stats_loads(self):
        response = self.client.get(reverse("steam_stats"))
        self.assertEqual(response.status_code, 200)


class SettingsPageTests(TestCase):
    def test_settings_loads(self):
        response = self.client.get(reverse("settings_page"))
        self.assertEqual(response.status_code, 200)

    def test_sync_steam_without_config_shows_error(self):
        response = self.client.post(reverse("sync_steam"), follow=True)
        self.assertContains(response, "STEAM_API_KEY")

    def test_sync_youtube_without_token_shows_error(self):
        response = self.client.post(reverse("sync_youtube"), follow=True)
        self.assertContains(response, "youtube_auth_setup.py")
