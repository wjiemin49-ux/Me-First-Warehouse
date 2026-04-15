#!/usr/bin/env python3
"""Shared models and helpers for the content collector skill."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime
from html import unescape
import hashlib
import json
from pathlib import Path
import re
import sys
from typing import Any
from urllib.parse import urlparse

SKILL_ROOT = Path(__file__).resolve().parents[1]
ARCHIVE_ROOT = SKILL_ROOT / ".archive"
CACHE_ROOT = SKILL_ROOT / ".cache"

CATEGORY_TOOL = "\u5de5\u5177\u63a8\u8350"
CATEGORY_GUIDE = "\u6280\u672f\u6559\u7a0b"
CATEGORY_CASE = "\u5b9e\u6218\u6848\u4f8b"
CATEGORY_PRODUCT = "\u4ea7\u54c1\u60f3\u6cd5"

CATEGORY_KEYWORDS: dict[str, tuple[str, ...]] = {
    CATEGORY_TOOL: ("tool", "tools", "github", "release", "workflow", "automation", "agent"),
    CATEGORY_GUIDE: ("guide", "tutorial", "how to", "docs", "documentation", "walkthrough"),
    CATEGORY_CASE: ("case study", "benchmark", "deployment", "build", "launch", "migration", "retrospective"),
    CATEGORY_PRODUCT: ("idea", "ideas", "product", "strategy", "roadmap", "vision", "growth"),
}

TITLE_SUFFIX_PATTERN = re.compile(
    r"\s*(?:\||-|—|–)\s*(?:Hacker News|Zhihu|知乎|Bilibili|哔哩哔哩|WeChat|微信公众号)\s*$",
    flags=re.I,
)


@dataclass
class CollectedItem:
    title: str
    source: str
    platform: str
    original_url: str
    summary: str
    content_markdown: str
    author: str = ""
    published_at: str = ""
    tags: list[str] = field(default_factory=list)
    screenshot_path: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=2)

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "CollectedItem":
        return cls(**payload)


def configure_stdout_utf8() -> None:
    """Avoid Windows console crashes when extracted content contains non-GBK characters."""
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    try:
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass


def print_json(payload: dict[str, Any]) -> None:
    configure_stdout_utf8()
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def write_json_file(payload: dict[str, Any], path: str | Path) -> Path:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return target


def ensure_runtime_dirs() -> None:
    ARCHIVE_ROOT.mkdir(parents=True, exist_ok=True)
    CACHE_ROOT.mkdir(parents=True, exist_ok=True)


def clean_text(value: str) -> str:
    value = unescape(value)
    value = value.replace("\r", "\n")
    value = value.replace("\xa0", " ")
    value = value.replace("\u200b", "")
    value = value.replace("\ufeff", "")
    value = re.sub(r"\n{3,}", "\n\n", value)
    value = re.sub(r"[ \t]{2,}", " ", value)
    return value.strip()


def normalize_title(value: str) -> str:
    value = clean_text(value)
    value = TITLE_SUFFIX_PATTERN.sub("", value)
    value = value.strip(" -|")
    return value or "Untitled"


def slugify(value: str, max_length: int = 80) -> str:
    value = value.lower()
    value = re.sub(r"[^a-z0-9\u4e00-\u9fff]+", "-", value)
    value = value.strip("-")
    value = re.sub(r"-{2,}", "-", value)
    if not value:
        return "content"
    return value[:max_length].rstrip("-")


def strip_markdown(markdown: str) -> str:
    text = re.sub(r"`{1,3}.*?`{1,3}", " ", markdown, flags=re.S)
    text = re.sub(r"!\[[^\]]*\]\([^)]+\)", " ", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"^[#>\-\*\d\.\s]+", "", text, flags=re.M)
    return clean_text(text)


def extract_sentences(text: str, max_sentences: int = 3) -> list[str]:
    normalized = clean_text(text)
    if not normalized:
        return []
    chunks = re.split(r"(?<=[。！？.!?])\s+|\n+", normalized)
    sentences = [chunk.strip(" -") for chunk in chunks if chunk.strip(" -")]
    return sentences[:max_sentences]


def generate_summary(title: str, text: str, max_sentences: int = 3) -> str:
    sentences = extract_sentences(text, max_sentences=max_sentences)
    if not sentences:
        fallback = clean_text(title)
        return fallback[:160]
    return " ".join(sentences)


def choose_category(title: str, text: str, platform: str) -> str:
    haystack = f"{title}\n{text}\n{platform}".lower()
    for category, keywords in CATEGORY_KEYWORDS.items():
        if any(keyword in haystack for keyword in keywords):
            return category
    if platform in {"X/Twitter", "Hacker News", "Reddit"}:
        return CATEGORY_TOOL
    return CATEGORY_GUIDE


def guess_source(url: str, author: str = "", platform: str = "") -> str:
    if author:
        return author
    if platform:
        return platform
    parsed = urlparse(url)
    return parsed.netloc or "Unknown Source"


def build_archive_markdown(item: CollectedItem, captured_at: datetime | None = None) -> str:
    captured_at = captured_at or datetime.now()
    lines = [
        f"# {item.title or 'Untitled'}",
        "",
        f"- Captured At: {captured_at.isoformat(timespec='seconds')}",
        f"- Platform: {item.platform or 'Unknown'}",
        f"- Source: {item.source or 'Unknown'}",
        f"- Original URL: {item.original_url or 'N/A'}",
        f"- Category: {choose_category(item.title, item.content_markdown, item.platform)}",
    ]
    if item.author:
        lines.append(f"- Author: {item.author}")
    if item.published_at:
        lines.append(f"- Published At: {item.published_at}")
    if item.tags:
        lines.append(f"- Tags: {', '.join(item.tags)}")
    if item.screenshot_path:
        lines.append(f"- Screenshot: {item.screenshot_path}")

    lines.extend(
        [
            "",
            "## Summary",
            "",
            item.summary or generate_summary(item.title, strip_markdown(item.content_markdown)),
            "",
            "## Content",
            "",
            item.content_markdown.strip() or "_No content extracted._",
            "",
        ]
    )
    return "\n".join(lines)


def archive_item(item: CollectedItem) -> Path:
    ensure_runtime_dirs()
    now = datetime.now()
    day_root = ARCHIVE_ROOT / now.strftime("%Y") / now.strftime("%m") / now.strftime("%d")
    day_root.mkdir(parents=True, exist_ok=True)

    seed = item.original_url or f"{item.title}-{now.isoformat(timespec='seconds')}"
    digest = hashlib.sha1(seed.encode("utf-8")).hexdigest()[:8]
    prefix = now.strftime("%H%M%S")
    stem = slugify(item.title or item.platform or "content")
    path = day_root / f"{prefix}-{stem}-{digest}.md"
    path.write_text(build_archive_markdown(item, captured_at=now), encoding="utf-8")
    return path
