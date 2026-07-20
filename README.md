# WebFlyx Dashboard

A personal, local-only dashboard for tracking YouTube content creation: a pipeline
board for videos in progress, real stats synced from YouTube Studio, your Steam
library/playtime, and freeform notes/links you add yourself.

(The `contents.md`, `titles.md`, `classics.csv` and `quotes/` files are an unrelated
earlier movie-catalog project kept in this repo — ignore them for the dashboard.)

## Setup

1. Create a virtualenv and install dependencies:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Copy the env template and fill it in:

   ```bash
   cp .env.example .env
   ```

3. Run migrations and create an admin user (gives you access to `/admin/`,
   a free data-browsing UI for everything below):

   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```

4. Start the app:

   ```bash
   python manage.py runserver
   ```

   Visit http://127.0.0.1:8000/

## Connecting Steam

1. Get a Steam Web API key: https://steamcommunity.com/dev/apikey
2. Find your SteamID64 (e.g. via https://steamid.io).
3. Put both in `.env` as `STEAM_API_KEY` and `STEAM_ID64`.
4. On the **Settings** page (or `python manage.py sync_steam`), click "Sync Steam now".

Note: your Steam profile's "Game details" privacy must be set to **public**, or the
owned-games sync will silently return nothing.

## Connecting YouTube

YouTube stats come from the YouTube Data API v3 and YouTube Analytics API, which
require OAuth2 against your own Google account.

1. In [Google Cloud Console](https://console.cloud.google.com/), create (or reuse) a
   project.
2. Enable the **YouTube Data API v3** and **YouTube Analytics API**.
3. Configure the OAuth consent screen: type **External**, keep it in **Testing**
   mode, and add your own Google account as a test user (this avoids needing
   Google's app verification review for personal use).
4. Create OAuth 2.0 credentials of type **Desktop app**, then download the JSON
   and save it as `client_secret.json` in the repo root.
5. Run the one-time authorization script:

   ```bash
   python scripts/youtube_auth_setup.py
   ```

   This opens your browser for you to log in and approve access, then saves a
   refresh token to `token.json`. You only need to do this once — the app
   refreshes the token automatically after that.
6. On the **Settings** page (or `python manage.py sync_youtube`), click "Sync
   YouTube now".

## Verifying your setup

```bash
python manage.py test
```

runs the test suite (mocked YouTube/Steam calls, no credentials or network needed).

For an end-to-end manual check: add a video on the Pipeline page, move it through
stages, restart the server and confirm it persisted; sync Steam and confirm
`/stats/steam/` populates; run the YouTube auth script and sync, and confirm
`/stats/youtube/` and the Overview page populate.

## Project layout

- `dashboard/models.py` — Video/VideoLink (pipeline + manual notes), YouTube and
  Steam stats tables, SyncLog.
- `dashboard/integrations/` — raw API clients for YouTube and Steam.
- `dashboard/services/` — fetch-and-upsert sync logic, shared by the sync views
  and the `sync_youtube`/`sync_steam` management commands.
- `dashboard/views/`, `dashboard/urls.py`, `templates/dashboard/` — the web UI.
- `scripts/youtube_auth_setup.py` — one-time OAuth consent flow.
