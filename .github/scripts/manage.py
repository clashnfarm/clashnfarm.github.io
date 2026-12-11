"""Manage one verified video. Workflow inputs arrive as data, never shell code."""
import json
import os
import re
import sys
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import Request, urlopen

CATALOG = Path("data/videos.json")
CHANNEL = "UC4xJy9p3dMKxbvCJTVlznXg"


def video_id(url):
    parts = urlsplit(url.strip())
    if parts.scheme != "https" or parts.username or parts.password or parts.port:
        raise ValueError("Use a full HTTPS YouTube video URL.")
    path = parts.path.rstrip("/")
    if parts.netloc.lower() == "youtu.be":
        value = path[1:]
    elif parts.netloc.lower() in {"youtube.com", "www.youtube.com", "m.youtube.com"}:
        ids = parse_qs(parts.query).get("v", [])
        match = re.fullmatch(r"/(?:shorts|live)/([A-Za-z0-9_-]{11})", path)
        value = match[1] if match else ids[0] if path == "/watch" and len(ids) == 1 else ""
    else:
        raise ValueError("Use a youtube.com or youtu.be link.")
    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", value):
        raise ValueError("This URL does not identify one YouTube video.")
    return value


def fetch(url, headers=None):
    try:
        request = Request(url, headers={"User-Agent": "Mozilla/5.0", **(headers or {})})
        with urlopen(request, timeout=25) as response:
            return response.read(12_000_000).decode()
    except (HTTPError, URLError, TimeoutError):
        raise ValueError("YouTube lookup failed. Check video visibility, API quota or runner access.") from None


def metadata(vid):
    key = os.environ.get("YOUTUBE_API_KEY")
    if key:
        params = urlencode({"part": "snippet,status", "id": vid})
        response = json.loads(fetch("https://www.googleapis.com/youtube/v3/videos?" + params,
                                    {"X-Goog-Api-Key": key}))
        items = response.get("items", [])
        if not items or items[0].get("id") != vid or items[0]["status"].get("privacyStatus") != "public":
            raise ValueError("YouTube did not confirm this video is public.")
        info = items[0]["snippet"]
        owner, title, published = info["channelId"], info["title"], info.get("publishedAt")
    else:
        watch = "https://www.youtube.com/watch?v=" + vid
        html = fetch(watch)
        match = re.search(r"\bytInitialPlayerResponse\s*=\s*(?=\{)", html)
        if not match:
            raise ValueError("Public player metadata unavailable. Configure the free YOUTUBE_API_KEY and retry.")
        player = json.JSONDecoder().raw_decode(html[match.end():])[0]
        info = player.get("videoDetails", {})
        details = player.get("microformat", {}).get("playerMicroformatRenderer", {})
        if (player.get("playabilityStatus", {}).get("status") != "OK" or
            info.get("videoId") != vid or info.get("isPrivate") is not False or
            details.get("isUnlisted") is not False):
            raise ValueError("Cannot verify public visibility. Check the video or configure YOUTUBE_API_KEY.")
        owner = info.get("channelId")
        published = details.get("publishDate")
        title = json.loads(fetch("https://www.youtube.com/oembed?" +
                                 urlencode({"url": watch, "format": "json"}))).get("title")
    if owner != CHANNEL:
        raise ValueError("The video does not belong to ClashNFarm.")
    if not isinstance(title, str) or not title.strip():
        raise ValueError("YouTube did not return a video title.")
    return title, published


def text_field(value, limit):
    if not isinstance(value, str) or len(value) > limit or any(ord(c) < 32 and c not in "\r\n\t" for c in value):
        raise ValueError("Invalid text input or field too long.")
    return value.strip()


def update(db, action, fields, lookup=metadata):
    vid = video_id(fields["url"])
    videos = db["videos"]
    existing = next((v for v in videos if v["id"] == vid), None)
    if action == "add" and existing:
        raise ValueError("This video is already listed. Use Edit Video.")
    if action in ("edit", "remove") and not existing:
        raise ValueError("This video is not in the catalog.")
    if action == "remove":
        videos.remove(existing)
        return
    if action not in ("edit", "add"):
        raise ValueError("Unknown operation.")
    original_title, published = lookup(vid)
    category = fields.get("category")
    if action == "edit" and category == "Keep current":
        category = existing["category"]
    if category not in db["categories"]:
        raise ValueError("Unknown category.")
    featured = fields.get("featured")
    if action == "edit" and featured == "Keep current":
        featured = "Yes" if existing.get("featured") else "No"
    if featured not in ("Yes", "No"):
        raise ValueError("Invalid featured selection.")
    fallback = fields.get("publication_date", "").strip()
    if fallback:
        date.fromisoformat(fallback)
    published = published or fallback or (existing or {}).get("uploadDate")
    if not published:
        raise ValueError("Supply the actual publication date as YYYY-MM-DD.")
    if datetime.fromisoformat(published.replace("Z", "+00:00")).date() > datetime.now(timezone.utc).date():
        raise ValueError("Publication date is in the future.")
    record = dict(existing or {})
    title = text_field(fields.get("title", ""), 200)
    description = text_field(fields.get("description", ""), 1500)
    record.update(id=vid, title=title or record.get("title") or original_title,
                  category=category, uploadDate=published, featured=featured == "Yes")
    if description:
        record["description"] = description
    if existing:
        videos[videos.index(existing)] = record
    else:
        videos.append(record)


if __name__ == "__main__":
    try:
        data = json.loads(CATALOG.read_text(encoding="utf8"))
        fields = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())["inputs"]
        update(data, sys.argv[1], fields)
        CATALOG.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    except (ValueError, KeyError, TypeError) as exc:
        sys.exit("Video update stopped: " + str(exc))
