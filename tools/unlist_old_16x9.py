#!/usr/bin/env python3
"""
Unlists the 4 old 16:9 uploads (removing any scheduled publishAt so they never auto-publish)
using the cached YouTube Data API v3 OAuth token.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import youtube_publish

OLD_VIDEO_IDS = [
    ("ep01", "ueTldEVuERw"),
    ("ep02", "r_U74QRTzpc"),
    ("ep03", "ITtKq6wF7F0"),
    ("ep04", "BhND-lWaEao"),
]

youtube = youtube_publish.get_youtube_service()
for label, vid in OLD_VIDEO_IDS:
    try:
        # Setting privacyStatus="unlisted" without publishAt immediately cancels schedule & hides from channel feed
        resp = youtube.videos().update(
            part="status",
            body={
                "id": vid,
                "status": {
                    "privacyStatus": "unlisted",
                    "selfDeclaredMadeForKids": False,
                },
            },
        ).execute()
        print(f"UNLISTED OLD 16:9 {label} ({vid}) -> {resp['status']['privacyStatus']}")
    except Exception as e:
        print(f"WARN {label} ({vid}): {e}")
