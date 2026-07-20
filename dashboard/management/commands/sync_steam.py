from django.core.management.base import BaseCommand, CommandError

from dashboard.integrations.steam import SteamConfigError
from dashboard.services import steam_sync


class Command(BaseCommand):
    help = "Fetch owned games and player summary from the Steam Web API and store them locally."

    def handle(self, *args, **options):
        try:
            log = steam_sync.run()
        except SteamConfigError as exc:
            raise CommandError(str(exc))
        self.stdout.write(self.style.SUCCESS(f"[{log.status}] {log.message}"))
