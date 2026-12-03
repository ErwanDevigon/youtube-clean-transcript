#!/usr/bin/env python3
"""YouTube Clean Transcript Downloader."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from youtube_transcript.fetch import (
    DEFAULT_LANGUAGES,
    TranscriptFetchError,
    fetch_transcript,
    format_clean,
    format_raw_json,
)
from youtube_transcript.metadata import MetadataError, fetch_metadata
from youtube_transcript.save import save_outputs


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="🎥 YouTube Clean Transcript Downloader"
    )
    parser.add_argument("--url", "-u", help="YouTube video URL")
    parser.add_argument(
        "url_positional",
        nargs="?",
        help="YouTube video URL (positional)",
    )
    parser.add_argument(
        "--output",
        "-o",
        default="transcripts",
        help="Output folder (default: transcripts/)",
    )
    parser.add_argument(
        "--lang",
        "-l",
        action="append",
        dest="languages",
        help="Preferred transcript language (repeatable). "
        "Default: en, fr, en-US",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    print("🎥 YouTube Transcript Downloader (Clean + Raw + Info)")
    print("=" * 65)

    video_url = (args.url or args.url_positional or "").strip()
    if not video_url:
        video_url = input("\nPaste the YouTube video URL here:\n> ").strip()
    if not video_url:
        print("❌ No URL provided. Exiting.")
        return 1

    languages = tuple(args.languages) if args.languages else DEFAULT_LANGUAGES
    output_dir = Path(args.output).expanduser()

    print("🔍 Fetching title and metadata...")
    try:
        meta = fetch_metadata(video_url)
    except MetadataError as e:
        print(f"❌ {e}")
        return 1

    print(f"📹 Video: {meta.title}")
    print("📝 Fetching transcript...")

    try:
        transcript = fetch_transcript(meta.video_id, languages=languages)
        clean_text = format_clean(transcript)
        raw_json = format_raw_json(transcript)
        outputs = save_outputs(
            output_dir=output_dir,
            meta=meta,
            clean_text=clean_text,
            raw_json=raw_json,
            languages=languages,
        )
    except TranscriptFetchError as e:
        print(f"❌ {e}")
        print("💡 Tip: the video must have subtitles (auto or manual).")
        return 1
    except OSError as e:
        print(f"❌ Failed to write outputs: {e}")
        return 1

    if not clean_text.strip():
        print("❌ Transcript downloaded but empty.")
        return 1

    # Machine-readable marker for rezmyt / other callers
    print(f"\n===TRANSCRIPT_FILE:{outputs.clean_file.resolve()}===")
    print("\n✅ Success!")
    print(f"   📄 Clean transcript     → {outputs.clean_file.name}")
    print(f"   📊 Raw transcript       → {outputs.raw_file.name}")
    print(f"   ℹ️  Info file           → {outputs.info_file.name}")
    print(f"   ≈ {outputs.word_count} words")
    print(f"   📁 Folder: {output_dir.resolve()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
