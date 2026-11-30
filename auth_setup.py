"""One-time local OAuth setup script to generate YOUTUBE_REFRESH_TOKEN for GitHub Secrets."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def main() -> None:
    secret_file = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("client_secret.json")
    if not secret_file.exists():
        print(f"Error: '{secret_file}' not found.")
        print("Download your OAuth Desktop App JSON from Google Cloud Console and save it as client_secret.json.")
        sys.exit(1)

    flow = InstalledAppFlow.from_client_secrets_file(str(secret_file), SCOPES)
    creds = flow.run_local_server(port=0, prompt="consent", access_type="offline")

    raw = json.loads(secret_file.read_text(encoding="utf-8"))
    cfg = raw.get("installed") or raw.get("web") or {}

    print("\n=== Copy these 3 secrets into GitHub Repo -> Settings -> Secrets -> Actions ===\n")
    print(f"YOUTUBE_CLIENT_ID     = {cfg.get('client_id', creds.client_id)}")
    print(f"YOUTUBE_CLIENT_SECRET = {cfg.get('client_secret', creds.client_secret)}")
    print(f"YOUTUBE_REFRESH_TOKEN = {creds.refresh_token}")
    print("\nIMPORTANT: Never commit client_secret.json or your refresh token to git.")


if __name__ == "__main__":
    main()
