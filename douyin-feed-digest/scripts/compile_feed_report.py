from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse


def _load_manifest(manifest_path: Path) -> dict:
    return json.loads(manifest_path.read_text(encoding="utf-8-sig"))


def _format_engagement(engagement: object) -> str:
    if not isinstance(engagement, dict):
        return "n/a"
    ordered_keys = [
        "digg_count",
        "comment_count",
        "share_count",
        "collect_count",
        "play_count",
    ]
    parts: list[str] = []
    for key in ordered_keys:
        value = engagement.get(key)
        if value not in (None, ""):
            parts.append(f"{key}={value}")
    return ", ".join(parts) if parts else "n/a"


def _format_raw_signals(raw_signals: object) -> list[str]:
    if not isinstance(raw_signals, dict):
        return ["- n/a"]

    lines: list[str] = []
    hashtags = raw_signals.get("hashtags")
    if hashtags:
        lines.append(f"- hashtags: {', '.join(str(tag) for tag in hashtags)}")

    music_title = raw_signals.get("music_title")
    if music_title:
        lines.append(f"- music_title: {music_title}")

    author_handle = raw_signals.get("author_handle")
    if author_handle:
        lines.append(f"- author_handle: {author_handle}")

    source_url = raw_signals.get("source_url")
    if source_url:
        parsed = urlparse(str(source_url))
        endpoint = parsed.path or str(source_url)
        lines.append(f"- source_endpoint: {endpoint}")

    captured_at = raw_signals.get("captured_at")
    if captured_at:
        lines.append(f"- captured_at: {captured_at}")

    return lines or ["- n/a"]


def compile_report(manifest_path: str | Path, output_path: str | Path | None = None) -> Path:
    manifest_file = Path(manifest_path)
    manifest = _load_manifest(manifest_file)
    entries = manifest.get("entries", [])
    target_count = int(manifest.get("target_count", len(entries)))

    if not 5 <= target_count <= 10:
        raise ValueError("target_count must be between 5 and 10")
    if not 5 <= len(entries) <= 10:
        raise ValueError("entries must contain between 5 and 10 items before report compilation")

    report_file = Path(output_path) if output_path else manifest_file.with_name("report.md")
    report_file.parent.mkdir(parents=True, exist_ok=True)

    source_mode_counts = Counter(
        entry.get("source_mode", "unspecified") for entry in entries if entry.get("source_mode")
    )
    confidence_counts = Counter(
        entry.get("confidence", "unspecified") for entry in entries if entry.get("confidence")
    )
    recommendation_counts = Counter(
        str(entry.get("recommendation_guess", "")).strip()
        for entry in entries
        if str(entry.get("recommendation_guess", "")).strip()
    )

    top_reasons = ", ".join(reason for reason, _ in recommendation_counts.most_common(3)) or "n/a"
    source_modes = ", ".join(f"{name}: {count}" for name, count in source_mode_counts.items()) or "n/a"
    confidence_mix = ", ".join(f"{name}: {count}" for name, count in confidence_counts.items()) or "n/a"

    lines: list[str] = [
        "# Douyin Feed Digest",
        "",
        f"- Session ID: {manifest.get('session_id', 'unknown')}",
        f"- Platform: {manifest.get('platform', 'douyin')}",
        f"- Mode: {manifest.get('mode', 'unknown')}",
        f"- Created At: {manifest.get('created_at', 'unknown')}",
        f"- Videos Processed: {len(entries)}",
        "",
        "## Overview",
        "",
        f"- Dominant recommendation guesses: {top_reasons}",
        f"- Source modes used: {source_modes}",
        f"- Confidence mix: {confidence_mix}",
        "",
    ]

    for idx, entry in enumerate(entries, start=1):
        title = entry.get("title_or_caption") or entry.get("title") or "n/a"
        author = entry.get("author") or "Unknown author"
        item_id = entry.get("item_id") or f"unknown-{idx}"
        video_url = entry.get("video_url") or f"https://www.douyin.com/video/{item_id}"
        recommendation_guess = entry.get("recommendation_guess") or "n/a"
        confidence = entry.get("confidence") or "unspecified"
        source_mode = entry.get("source_mode") or "unspecified"
        engagement_text = _format_engagement(entry.get("engagement"))
        raw_signal_lines = _format_raw_signals(entry.get("raw_signals"))

        lines.extend(
            [
                f"## Video {idx}",
                "",
                f"- Caption: {title}",
                f"- Author: {author}",
                f"- Item ID: {item_id}",
                f"- URL: {video_url}",
                f"- Source Mode: {source_mode}",
                f"- Confidence: {confidence}",
                f"- Engagement: {engagement_text}",
                "",
                "### Why it was likely recommended",
                "",
                recommendation_guess,
                "",
                "### Metadata Signals",
                "",
            ]
        )
        lines.extend(raw_signal_lines)
        lines.append("")

    report_file.write_text("\n".join(lines), encoding="utf-8")
    return report_file


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Compile a backend-only Douyin recommendation digest report from a manifest.",
    )
    parser.add_argument("--manifest", required=True, help="Path to a populated manifest.json file.")
    parser.add_argument("--output", default=None, help="Optional output markdown path.")
    args = parser.parse_args()

    report_path = compile_report(args.manifest, args.output)
    print(report_path)


if __name__ == "__main__":
    main()
