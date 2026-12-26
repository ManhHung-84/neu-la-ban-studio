#!/usr/bin/env python3
"""
NẾU LÀ BẠN · tools/youtube_publish.py
Official YouTube Data API v3 auto-uploader, scheduler, multilingual caption uploader,
and automated top-level comment poster.

Usage:
  # Validate metadata & assets without uploading:
  python tools/youtube_publish.py --meta episodes/ep01-quay-lai-cap-3/publish_meta.json --dry-run

  # Authenticate once (caches tools/credentials/token.json):
  python tools/youtube_publish.py --auth-only

  # Upload, schedule (publishAt), set thumbnail & upload VI/EN .srt subtitles:
  python tools/youtube_publish.py --meta episodes/ep01-quay-lai-cap-3/publish_meta.json

  # Post the configured pin_comment once the scheduled video is live:
  python tools/youtube_publish.py --meta episodes/ep01-quay-lai-cap-3/publish_meta.json --comment-only
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.force-ssl",
]

REPO_ROOT = Path(__file__).resolve().parent.parent
CRED_DIR = REPO_ROOT / "tools" / "credentials"
CLIENT_SECRET = CRED_DIR / "client_secret.json"
TOKEN_FILE = CRED_DIR / "token.json"


def resolve_path(base_dir: Path, rel_or_abs: str) -> Path:
    p = Path(rel_or_abs)
    return p if p.is_absolute() else (base_dir / p).resolve()


def get_youtube_service():
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build

    CRED_DIR.mkdir(parents=True, exist_ok=True)
    if not CLIENT_SECRET.exists():
        print(
            "\n[CHƯA CÓ FILE XÁC THỰC GOOGLE OAUTH]\n"
            f"Không tìm thấy: {CLIENT_SECRET}\n"
            f"Hãy xem hướng dẫn 3 phút tại: {REPO_ROOT / 'tools' / 'README_YOUTUBE_AUTO.md'}\n"
            "Sau khi tải file client_secret.json từ Google Cloud Console về đúng đường dẫn trên, chạy lại lệnh này."
        )
        sys.exit(2)

    creds = None
    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(str(CLIENT_SECRET), SCOPES)
            creds = flow.run_local_server(port=0)
        TOKEN_FILE.write_text(creds.to_json(), encoding="utf-8")
    return build("youtube", "v3", credentials=creds)


def load_meta(meta_path: Path) -> tuple[dict, Path]:
    if not meta_path.exists():
        raise FileNotFoundError(f"Metadata file not found: {meta_path}")
    data = json.loads(meta_path.read_text(encoding="utf-8"))
    return data, meta_path.parent


def validate_meta(meta: dict, ep_dir: Path) -> dict:
    errors = []
    video_path = resolve_path(ep_dir, meta["video_path"])
    if not video_path.exists():
        errors.append(f"Missing video file: {video_path}")

    thumb_path = None
    if meta.get("thumbnail_path"):
        thumb_path = resolve_path(ep_dir, meta["thumbnail_path"])
        if not thumb_path.exists():
            errors.append(f"Missing thumbnail file: {thumb_path}")
        elif thumb_path.stat().st_size > 2 * 1024 * 1024:
            errors.append(f"Thumbnail exceeds 2MB YouTube limit: {thumb_path}")

    subs = []
    for sub in meta.get("subtitles", []):
        sp = resolve_path(ep_dir, sub["path"])
        if not sp.exists():
            errors.append(f"Missing subtitle file: {sp}")
        subs.append({**sub, "abs_path": sp})

    publish_at = meta.get("publish_at")
    if publish_at:
        try:
            datetime.fromisoformat(publish_at)
        except ValueError as e:
            errors.append(f"Invalid ISO-8601 publish_at '{publish_at}': {e}")

    if not meta.get("title", "").strip():
        errors.append("Missing title")

    if errors:
        raise ValueError("Validation failed:\n- " + "\n- ".join(errors))

    return {
        "video_path": video_path,
        "thumb_path": thumb_path,
        "subtitles": subs,
        "publish_at": publish_at,
    }


def post_comment(youtube, video_id: str, comment_text: str) -> str:
    body = {
        "snippet": {
            "videoId": video_id,
            "topLevelComment": {
                "snippet": {
                    "textOriginal": comment_text,
                }
            },
        }
    }
    resp = youtube.commentThreads().insert(part="snippet", body=body).execute()
    return resp["id"]


def upload_and_schedule(meta: dict, ep_dir: Path, validated: dict):
    from googleapiclient.http import MediaFileUpload

    youtube = get_youtube_service()

    status_block = {
        "selfDeclaredMadeForKids": bool(meta.get("made_for_kids", False)),
    }
    if validated["publish_at"]:
        # YouTube Data API v3 requires privacyStatus="private" when publishAt is set
        status_block["privacyStatus"] = "private"
        status_block["publishAt"] = validated["publish_at"]
    else:
        status_block["privacyStatus"] = meta.get("privacy_status", "public")

    body = {
        "snippet": {
            "title": meta["title"],
            "description": meta.get("description", ""),
            "tags": meta.get("tags", []),
            "categoryId": str(meta.get("category_id", "24")),
            "defaultLanguage": meta.get("default_language", "vi"),
            "defaultAudioLanguage": meta.get("default_audio_language", "vi"),
        },
        "status": status_block,
    }

    print(f"[1/3] Uploading video: {validated['video_path'].name} ...")
    media = MediaFileUpload(str(validated["video_path"]), mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True)
    req = youtube.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    while resp is None:
        status, resp = req.next_chunk()
        if status:
            print(f"      Upload progress: {int(status.progress() * 100)}%")

    video_id = resp["id"]
    watch_url = f"https://www.youtube.com/watch?v={video_id}"
    print(f"      Uploaded! video_id={video_id} | {watch_url}")

    # Thumbnail
    if validated["thumb_path"]:
        print(f"[2/3] Setting thumbnail: {validated['thumb_path'].name} ...")
        youtube.thumbnails().set(
            videoId=video_id,
            media_body=MediaFileUpload(str(validated["thumb_path"]), mimetype="image/jpeg"),
        ).execute()

    # Subtitles (.srt)
    uploaded_subs = []
    for sub in validated["subtitles"]:
        print(f"[3/3] Uploading subtitle ({sub['lang']}): {sub['abs_path'].name} ...")
        cap_resp = youtube.captions().insert(
            part="snippet",
            body={
                "snippet": {
                    "videoId": video_id,
                    "language": sub["lang"],
                    "name": sub.get("name", sub["lang"]),
                    "isDraft": False,
                }
            },
            media_body=MediaFileUpload(str(sub["abs_path"]), mimetype="application/octet-stream"),
            sync=False,
        ).execute()
        uploaded_subs.append({"lang": sub["lang"], "id": cap_resp["id"]})

    pub_record = {
        "episode_id": meta.get("episode_id", ep_dir.name),
        "video_id": video_id,
        "watch_url": watch_url,
        "studio_url": f"https://studio.youtube.com/video/{video_id}/edit",
        "publish_at": validated["publish_at"],
        "privacy_status": status_block["privacyStatus"],
        "subtitles": uploaded_subs,
        "comment_posted": False,
        "comment_id": None,
        "pinned": False,
    }

    # If published immediately (public), post comment right away
    if status_block["privacyStatus"] == "public" and meta.get("pin_comment"):
        cid = post_comment(youtube, video_id, meta["pin_comment"])
        pub_record["comment_posted"] = True
        pub_record["comment_id"] = cid
        print(f"[OK] Posted comment_id={cid}. Pin it via YouTube Studio / watch page.")
    elif validated["publish_at"] and meta.get("pin_comment"):
        print(
            f"[INFO] Video is scheduled for {validated['publish_at']}. "
            "Run --comment-only (or register_comment_task.ps1) 2 minutes after publish_at to auto-post the comment, then pin it."
        )

    out_record = ep_dir / "out" / "published.json"
    out_record.write_text(json.dumps(pub_record, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(pub_record, indent=2, ensure_ascii=False))


def run_comment_only(meta: dict, ep_dir: Path):
    pub_file = ep_dir / "out" / "published.json"
    if not pub_file.exists():
        raise FileNotFoundError(f"No published.json found at {pub_file}. Upload the video first.")
    pub = json.loads(pub_file.read_text(encoding="utf-8"))
    if pub.get("comment_posted"):
        print(f"Comment already posted (comment_id={pub.get('comment_id')}).")
        return
    comment_text = meta.get("pin_comment", "").strip()
    if not comment_text:
        raise ValueError("No pin_comment configured in publish_meta.json")

    youtube = get_youtube_service()
    cid = post_comment(youtube, pub["video_id"], comment_text)
    pub["comment_posted"] = True
    pub["comment_id"] = cid
    pub_file.write_text(json.dumps(pub, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"ok": True, "video_id": pub["video_id"], "comment_id": cid, "watch_url": pub["watch_url"]}, ensure_ascii=False))


def main():
    p = argparse.ArgumentParser(description="YouTube Data API v3 Auto-Publisher & Commenter")
    p.add_argument("--meta", help="Path to episode publish_meta.json")
    p.add_argument("--dry-run", action="store_true", help="Validate metadata & assets without calling API")
    p.add_argument("--comment-only", action="store_true", help="Post configured pin_comment to already-uploaded video")
    p.add_argument("--auth-only", action="store_true", help="Authorize Google OAuth and cache token.json")
    args = p.parse_args()

    if args.auth_only:
        get_youtube_service()
        print(f"OAuth token cached at {TOKEN_FILE}")
        return

    if not args.meta:
        p.error("--meta is required unless --auth-only is set")

    meta, ep_dir = load_meta(Path(args.meta).resolve())
    if args.comment_only:
        run_comment_only(meta, ep_dir)
        return

    validated = validate_meta(meta, ep_dir)
    if args.dry_run:
        summary = {
            "ok": True,
            "mode": "dry-run",
            "episode_id": meta.get("episode_id"),
            "title": meta["title"],
            "publish_at": validated["publish_at"],
            "video": f"{validated['video_path'].name} ({validated['video_path'].stat().st_size // (1024*1024)} MB)",
            "thumbnail": f"{validated['thumb_path'].name} ({validated['thumb_path'].stat().st_size // 1024} KB)" if validated["thumb_path"] else None,
            "subtitles": [f"{s['lang']}:{s['abs_path'].name}" for s in validated["subtitles"]],
            "pin_comment_preview": meta.get("pin_comment", "")[:80] + "...",
            "oauth_ready": CLIENT_SECRET.exists(),
        }
        print(json.dumps(summary, indent=2, ensure_ascii=False))
        return

    upload_and_schedule(meta, ep_dir, validated)


if __name__ == "__main__":
    main()
