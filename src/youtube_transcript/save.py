"""Persist transcript outputs (.txt / _raw.json / _info.json)."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Sequence

from youtube_transcript.metadata import VideoMeta


@dataclass(frozen=True)
class TranscriptOutputs:
    clean_file: Path
    raw_file: Path
    info_file: Path
    word_count: int


def save_outputs(
    *,
    output_dir: Path,
    meta: VideoMeta,
    clean_text: str,
    raw_json: str,
    languages: Sequence[str],
) -> TranscriptOutputs:
    output_dir.mkdir(parents=True, exist_ok=True)

    info_file = output_dir / f"{meta.safe_title}_info.json"
    raw_file = output_dir / f"{meta.safe_title}_raw.json"
    clean_file = output_dir / f"{meta.safe_title}.txt"

    video_info = {
        "video_url": meta.url,
        "video_id": meta.video_id,
        "title": meta.title,
        "safe_title": meta.safe_title,
        "download_date": datetime.now().isoformat(),
        "language_codes": list(languages),
    }
    info_file.write_text(
        json.dumps(video_info, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    raw_file.write_text(raw_json, encoding="utf-8")

    header = f"""# {meta.title}
URL: {meta.url}
Video ID: {meta.video_id}

---

"""
    clean_file.write_text(header + clean_text, encoding="utf-8")

    return TranscriptOutputs(
        clean_file=clean_file,
        raw_file=raw_file,
        info_file=info_file,
        word_count=len(clean_text.split()),
    )
