from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from html import unescape
import re
from typing import Any

import requests
from django.conf import settings
from django.utils import timezone


class VKServiceError(RuntimeError):
    pass


class VKPublicScrapeError(RuntimeError):
    pass


@dataclass(frozen=True)
class VKWallPost:
    vk_post_id: int
    owner_id: int
    post_date: dt.datetime
    text: str
    post_url: str
    attachment_type: str
    image_url: str
    video_url: str


def _vk_api_call(method: str, params: dict[str, Any]) -> dict[str, Any]:
    url = f"https://api.vk.com/method/{method}"
    try:
        resp = requests.get(url, params=params, timeout=12)
    except requests.RequestException as exc:
        raise VKServiceError(f"VK API network error: {exc}") from exc

    try:
        data = resp.json()
    except ValueError as exc:
        raise VKServiceError("VK API returned non-JSON response") from exc

    if "error" in data:
        err = data["error"]
        raise VKServiceError(f"VK API error {err.get('error_code')}: {err.get('error_msg')}")
    return data


_RE_WALL_URL = re.compile(r"/wall(-?\d+)_([0-9]+)")
_RE_META_PROPERTY = re.compile(
    r'<meta\s+property="(?P<prop>[^"]+)"\s+content="(?P<content>[^"]*)"\s*/?>',
    re.IGNORECASE,
)
_RE_DATA_TIME = re.compile(r'data-time="(?P<ts>\d{9,11})"')
_RE_DATETIME = re.compile(r'datetime="(?P<dt>[^"]+)"')
_RE_USERAPI_IMAGE = re.compile(r"https://[^\"'\s>]+(?:userapi\.com|vkuserphoto\.ru)/[^\"'\s>]+")
_RE_PI_TEXT = re.compile(r'<div[^>]+class="pi_text"[^>]*>(?P<html>.*?)</div>', re.IGNORECASE | re.DOTALL)
_RE_TAGS = re.compile(r"<[^>]+>")
_RE_WS = re.compile(r"\s+")


def _pick_best_photo_url(photo: dict[str, Any]) -> str:
    sizes = photo.get("sizes") or []
    if not sizes:
        return photo.get("url") or ""
    best = max(sizes, key=lambda s: (s.get("width") or 0) * (s.get("height") or 0))
    return best.get("url") or ""


def _extract_attachment(attachments: list[dict[str, Any]] | None) -> tuple[str, str, str]:
    attachments = attachments or []
    for att in attachments:
        t = att.get("type")
        if t == "photo":
            photo = att.get("photo") or {}
            return "photo", _pick_best_photo_url(photo), ""
        if t == "video":
            video = att.get("video") or {}
            images = video.get("image") or []
            if images:
                best = max(images, key=lambda s: (s.get("width") or 0) * (s.get("height") or 0))
                image_url = best.get("url") or ""
            else:
                image_url = ""
            owner_id = video.get("owner_id")
            vid = video.get("id")
            if owner_id is not None and vid is not None:
                video_url = f"https://vk.com/video{owner_id}_{vid}"
            else:
                video_url = ""
            return "video", image_url, video_url
    return "none", "", ""


def parse_wall_item(item: dict[str, Any]) -> VKWallPost | None:
    tz = timezone.get_default_timezone()
    ts = item.get("date")
    if not ts:
        return None
    post_dt = timezone.datetime.fromtimestamp(int(ts), tz=tz)

    vk_post_id = int(item.get("id") or 0)
    owner_id = int(item.get("owner_id") or 0)
    if not vk_post_id or not owner_id:
        return None

    text = item.get("text") or ""
    if not text and item.get("copy_history"):
        text = (item["copy_history"][0] or {}).get("text") or ""

    post_url = f"https://vk.com/wall{owner_id}_{vk_post_id}"
    attachment_type, image_url, video_url = _extract_attachment(item.get("attachments"))
    return VKWallPost(
        vk_post_id=vk_post_id,
        owner_id=owner_id,
        post_date=post_dt,
        text=text,
        post_url=post_url,
        attachment_type=attachment_type,
        image_url=image_url,
        video_url=video_url,
    )


def fetch_wall_posts(*, domain: str, count: int = 100, offset: int = 0) -> list[dict[str, Any]]:
    if not settings.VK_ACCESS_TOKEN:
        raise VKServiceError("VK_ACCESS_TOKEN is not set")
    params: dict[str, Any] = {
        "access_token": settings.VK_ACCESS_TOKEN,
        "v": settings.VK_API_VERSION,
        "domain": domain,
        "count": count,
        "offset": offset,
    }
    data = _vk_api_call("wall.get", params=params)
    resp = data.get("response") or {}
    return resp.get("items") or []


def iter_posts_since(*, domain: str, start_date: dt.date) -> list[VKWallPost]:
    tz = timezone.get_default_timezone()
    start_dt = timezone.make_aware(dt.datetime.combine(start_date, dt.time.min), tz)

    posts: list[VKWallPost] = []
    offset = 0
    batch = 100

    while True:
        items = fetch_wall_posts(domain=domain, count=batch, offset=offset)
        if not items:
            break

        for item in items:
            parsed = parse_wall_item(item)
            if not parsed:
                continue
            if parsed.post_date < start_dt:
                return posts
            posts.append(parsed)

        offset += batch

    return posts


def _fetch_html(url: str) -> str:
    try:
        resp = requests.get(
            url,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/123.0 Safari/537.36"
            },
            timeout=14,
        )
    except requests.RequestException as exc:
        raise VKPublicScrapeError(f"VK public fetch error: {exc}") from exc
    if resp.status_code >= 400:
        raise VKPublicScrapeError(f"VK public fetch HTTP {resp.status_code}")
    return resp.text


def scrape_latest_post_urls(*, domain: str, limit: int = 30, max_pages: int = 40) -> list[str]:
    seen: set[str] = set()
    urls: list[str] = []

    def add_from_html(html: str) -> int:
        added = 0
        for m in _RE_WALL_URL.finditer(html):
            path = m.group(0)
            if path in seen:
                continue
            seen.add(path)
            urls.append(f"https://vk.com{path}")
            added += 1
            if len(urls) >= limit:
                break
        return added

    html = _fetch_html(f"https://vk.com/{domain}")
    add_from_html(html)

    owner_id = None
    m = _RE_WALL_URL.search(html)
    if m:
        try:
            owner_id = int(m.group(1))
        except ValueError:
            owner_id = None

    if owner_id is not None and len(urls) < limit:
        offset = 10
        for _ in range(max_pages):
            page_html = _fetch_html(f"https://vk.com/wall{owner_id}?offset={offset}")
            added = add_from_html(page_html)
            if len(urls) >= limit:
                break
            if added == 0:
                break
            offset += 10

    if not urls:
        raise VKPublicScrapeError("Could not find any wall posts on public page (maybe closed group or anti-bot page).")
    return urls


def _parse_meta_properties(html: str) -> dict[str, str]:
    props: dict[str, str] = {}
    for m in _RE_META_PROPERTY.finditer(html):
        prop = m.group("prop").strip()
        content = unescape(m.group("content").strip())
        if prop not in props:
            props[prop] = content
    return props


def _extract_timestamp_from_html(html: str) -> dt.datetime | None:
    tz = timezone.get_default_timezone()
    m = _RE_DATA_TIME.search(html)
    if m:
        try:
            ts = int(m.group("ts"))
            if ts > 10_000_000_000:
                ts = ts // 1000
            return timezone.datetime.fromtimestamp(ts, tz=tz)
        except (ValueError, OSError):
            pass

    m = _RE_DATETIME.search(html)
    if m:
        raw = m.group("dt").strip()
        try:
            parsed = dt.datetime.fromisoformat(raw.replace("Z", "+00:00"))
            if parsed.tzinfo is None:
                return timezone.make_aware(parsed, tz)
            return parsed.astimezone(tz)
        except ValueError:
            return None
    return None


def _strip_text(html_fragment: str) -> str:
    text = _RE_TAGS.sub(" ", html_fragment)
    text = unescape(text)
    text = _RE_WS.sub(" ", text).strip()
    return text


def fetch_public_post(post_url: str) -> VKWallPost:
    m = _RE_WALL_URL.search(post_url)
    if not m:
        raise VKPublicScrapeError("Invalid post URL")
    owner_id = int(m.group(1))
    vk_post_id = int(m.group(2))

    html = _fetch_html(post_url)
    props = _parse_meta_properties(html)

    text = props.get("og:description", "") or ""
    if not text:
        mt = _RE_PI_TEXT.search(html)
        if mt:
            text = _strip_text(mt.group("html"))

    image_url = props.get("og:image", "") or ""
    if not image_url:
        mi = _RE_USERAPI_IMAGE.search(html)
        if mi:
            image_url = mi.group(0)

    post_dt = _extract_timestamp_from_html(html) or timezone.now()

    attachment_type = "photo" if image_url else "none"
    return VKWallPost(
        vk_post_id=vk_post_id,
        owner_id=owner_id,
        post_date=post_dt,
        text=text,
        post_url=post_url,
        attachment_type=attachment_type,
        image_url=image_url,
        video_url="",
    )
