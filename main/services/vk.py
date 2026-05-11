from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from typing import Any

import requests
from django.conf import settings
from django.utils import timezone


class VKServiceError(RuntimeError):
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
