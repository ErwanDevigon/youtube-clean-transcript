"""Fetch YouTube video metadata via yt-dlp."""

from __future__ import annotations

import re
from dataclasses import dataclass

import yt_dlp


class MetadataError(RuntimeError):
    """Video metadata could not be fetched."""


@dataclass(frozen=True)
class VideoMeta:
    url: str
    video_id: str
    title: str
    safe_title: str


def fetch_metadata(url: str) -> VideoMeta:
    try:
        with yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True}) as ydl:
            info = ydl.extract_info(url, download=False)
    except Exception as e:
        raise MetadataError(f"Error while fetching title: {e}") from e

    if not info or "id" not in info:
        raise MetadataError("yt-dlp returned no video id")

    title = info.get("title") or "transcript"
    safe_title = re.sub(r'[\\/*?:"<>|]', "", title)
    safe_title = re.sub(r"\s+", " ", safe_title).strip()[:150]
    if not safe_title:
        safe_title = info["id"]

    return VideoMeta(
        url=url,
        video_id=info["id"],
        title=title,
        safe_title=safe_title,
    )
