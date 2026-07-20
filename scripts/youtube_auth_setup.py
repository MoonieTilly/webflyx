#!/usr/bin/env python
"""One-time YouTube OAuth consent flow.

Run this script directly (not through the Django dev server) to authorize
this app against your own YouTube channel. It opens a browser for you to
log in and approve access, then saves a refresh token to token.json so the
running app can sync your channel/video stats without further prompts.

Usage:
    python scripts/youtube_auth_setup.py
"""
import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from dotenv import load_dotenv  # noqa: E402

load_dotenv(BASE_DIR / ".env")

from google_auth_oauthlib.flow import InstalledAppFlow  # noqa: E402

from dashboard.integrations.youtube import SCOPES  # noqa: E402

CLIENT_SECRETS_FILE = os.environ.get(
    "YOUTUBE_CLIENT_SECRETS_FILE", str(BASE_DIR / "client_secret.json")
)
TOKEN_FILE = os.environ.get("YOUTUBE_TOKEN_FILE", str(BASE_DIR / "token.json"))


def main():
    if not os.path.exists(CLIENT_SECRETS_FILE):
        print(
            f"Could not find {CLIENT_SECRETS_FILE}.\n"
            "Download your OAuth client secret from Google Cloud Console "
            "(Desktop app credentials) and save it there, or set "
            "YOUTUBE_CLIENT_SECRETS_FILE in .env to point at it."
        )
        sys.exit(1)

    flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRETS_FILE, SCOPES)
    credentials = flow.run_local_server(port=0)

    with open(TOKEN_FILE, "w") as fh:
        fh.write(credentials.to_json())

    print(f"Saved YouTube credentials to {TOKEN_FILE}. You can now sync from the app.")


if __name__ == "__main__":
    main()
