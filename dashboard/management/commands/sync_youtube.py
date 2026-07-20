from django.core.management.base import BaseCommand, CommandError

from dashboard.integrations.youtube import YoutubeAuthError
from dashboard.services import youtube_sync


class Command(BaseCommand):
    help = "Fetch channel and video stats from the YouTube Data/Analytics API and store them locally."

    def handle(self, *args, **options):
        try:
            log = youtube_sync.run()
        except YoutubeAuthError as exc:
            raise CommandError(str(exc))
        self.stdout.write(self.style.SUCCESS(f"[{log.status}] {log.message}"))
