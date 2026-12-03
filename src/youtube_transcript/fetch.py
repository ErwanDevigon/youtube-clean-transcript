"""Fetch and format YouTube transcripts."""

from __future__ import annotations

from typing import Any, Sequence

from youtube_transcript_api import (
    NoTranscriptFound,
    TranscriptsDisabled,
    YouTubeTranscriptApi,
)
from youtube_transcript_api.formatters import JSONFormatter, TextFormatter

DEFAULT_LANGUAGES: tuple[str, ...] = ("en", "fr", "en-US")


class TranscriptFetchError(RuntimeError):
    """Transcript missing or API failure."""


def fetch_transcript(
    video_id: str,
    languages: Sequence[str] = DEFAULT_LANGUAGES,
) -> Any:
    try:
        return YouTubeTranscriptApi().fetch(video_id, languages=list(languages))
    except (NoTranscriptFound, TranscriptsDisabled) as e:
        raise TranscriptFetchError(f"No transcript available: {e}") from e
    except Exception as e:
        raise TranscriptFetchError(f"Unexpected transcript error: {e}") from e


def format_clean(transcript: Any) -> str:
    return TextFormatter().format_transcript(transcript)


def format_raw_json(transcript: Any) -> str:
    return JSONFormatter().format_transcript(transcript, indent=2)
