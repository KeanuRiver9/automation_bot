"""Upload long-format MP4 + custom 1280x720 thumbnail to YouTube via YouTube Data API v3."""

from __future__ import annotations

import os
from pathlib import Path
from typing import List

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload

from scripts_bank import trim_tags_to_limit

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
TOKEN_URI = "https://oauth2.googleapis.com/token"


def get_youtube_service():
    client_id = os.environ.get("YOUTUBE_CLIENT_ID", "").strip()
    client_secret = os.environ.get("YOUTUBE_CLIENT_SECRET", "").strip()
    refresh_token = os.environ.get("YOUTUBE_REFRESH_TOKEN", "").strip()

    missing = [
        name
        for name, val in [
            ("YOUTUBE_CLIENT_ID", client_id),
            ("YOUTUBE_CLIENT_SECRET", client_secret),
            ("YOUTUBE_REFRESH_TOKEN", refresh_token),
        ]
        if not val
    ]
    if missing:
        raise RuntimeError(
            f"Missing required environment variables: {', '.join(missing)}. "
            "Run auth_setup.py locally first and add them to GitHub Secrets."
        )

    creds = Credentials(
        token=None,
        refresh_token=refresh_token,
        token_uri=TOKEN_URI,
        client_id=client_id,
        client_secret=client_secret,
        scopes=SCOPES,
    )
    creds.refresh(Request())
    return build("youtube", "v3", credentials=creds)


def upload_video_with_thumbnail(
    video_path: Path,
    thumbnail_path: Path | None,
    title: str,
    description: str,
    tags: List[str],
    privacy_status: str | None = None,
    category_id: str = "27",
) -> str:
    privacy = (privacy_status or os.getenv("PRIVACY_STATUS", "public")).strip().lower()
    if privacy not in {"public", "unlisted", "private"}:
        raise ValueError(f"Invalid PRIVACY_STATUS '{privacy}'. Use public, unlisted, or private.")

    youtube = get_youtube_service()
    safe_tags = trim_tags_to_limit(tags)
    body = {
        "snippet": {
            "title": title[:100],
            "description": description[:5000],
            "tags": safe_tags,
            "categoryId": category_id,
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": False,
        },
    }

    media = MediaFileUpload(str(video_path), mimetype="video/mp4", resumable=True)
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)

    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"Upload progress: {int(status.progress() * 100)}%")

    video_id = response["id"]
    print(f"Uploaded video successfully: https://www.youtube.com/watch?v={video_id}")

    if thumbnail_path and Path(thumbnail_path).exists():
        try:
            youtube.thumbnails().set(
                videoId=video_id,
                media_body=MediaFileUpload(str(thumbnail_path), mimetype="image/png"),
            ).execute()
            print("Custom 1280x720 thumbnail uploaded successfully!")
        except HttpError as exc:
            print(
                f"Note: Video uploaded, but thumbnail could not be set ({exc.resp.status}). "
                "Verify your YouTube channel phone number in YouTube Studio to enable custom thumbnails."
            )

    return video_id
