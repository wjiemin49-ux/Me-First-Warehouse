from __future__ import annotations

import argparse
import asyncio
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests
from playwright.async_api import async_playwright

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from compile_feed_report import compile_report
from init_feed_session import create_session


DOUYIN_URL = "https://www.douyin.com/"
DEFAULT_PORT = 9333
PORT_FALLBACKS = [9333, 9334, 9335]
FEED_URL_HINTS = [
    "aweme/v2/web/module/feed",
    "module/feed",
    "recommend",
    "feed",
    "aweme",
    "homepage",
]


def find_chrome_executable() -> Path:
    candidates = [
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    raise FileNotFoundError("No Chrome-family browser executable found for CDP launch")


def cdp_version_url(port: int) -> str:
    return f"http://127.0.0.1:{port}/json/version"


def is_cdp_healthy(port: int) -> bool:
    try:
        response = requests.get(cdp_version_url(port), timeout=2)
        return response.ok and "webSocketDebuggerUrl" in response.text
    except requests.RequestException:
        return False


def pick_port(preferred_port: int = DEFAULT_PORT) -> int:
    ports = [preferred_port] + [port for port in PORT_FALLBACKS if port != preferred_port]
    for port in ports:
        if is_cdp_healthy(port):
            return port
    return ports[0]


def launch_cdp_browser(port: int, profile_dir: Path, chrome_path: Path | None = None) -> None:
    chrome = chrome_path or find_chrome_executable()
    profile_dir.mkdir(parents=True, exist_ok=True)
    subprocess.Popen(
        [
            str(chrome),
            f"--remote-debugging-port={port}",
            f"--user-data-dir={profile_dir}",
            "--new-window",
            "--autoplay-policy=user-gesture-required",
            DOUYIN_URL,
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def ensure_cdp_browser(port: int, profile_dir: Path) -> int:
    selected_port = pick_port(port)
    if is_cdp_healthy(selected_port):
        return selected_port

    launch_cdp_browser(selected_port, profile_dir=profile_dir)
    deadline = time.time() + 15
    while time.time() < deadline:
        if is_cdp_healthy(selected_port):
            return selected_port
        time.sleep(1)
    raise RuntimeError(
        f"Dedicated CDP browser on port {selected_port} did not become healthy. "
        "Please repair browser startup or login state."
    )


def is_candidate_feed_response(url: str, content_type: str | None = None) -> bool:
    lowered_url = url.lower()
    lowered_type = (content_type or "").lower()
    if not any(hint in lowered_url for hint in FEED_URL_HINTS):
        return False
    return (not lowered_type) or ("json" in lowered_type) or ("application/octet-stream" in lowered_type)


def _extract_hashtags(item: dict[str, Any]) -> list[str]:
    hashtags: list[str] = []
    for element in item.get("text_extra", []) or []:
        if isinstance(element, dict):
            hashtag = element.get("hashtag_name") or element.get("hashtag")
            if hashtag:
                hashtags.append(str(hashtag))
    return hashtags


def infer_recommendation_guess(
    title_or_caption: str,
    author: str,
    raw_signals: dict[str, Any],
    engagement: dict[str, Any],
) -> str:
    text = " ".join(
        [
            title_or_caption or "",
            author or "",
            " ".join(str(tag) for tag in raw_signals.get("hashtags", []) or []),
            str(raw_signals.get("music_title", "") or ""),
        ]
    ).lower()

    keyword_groups = [
        ("ai coding", ["ai", "coding", "python", "code", "programming"]),
        ("ai productivity", ["ai", "productivity", "automation", "efficiency", "workflow"]),
        ("anime entertainment", ["国漫", "二次元", "动漫", "灵笼"]),
        ("film commentary", ["电影", "影视", "解说", "悬疑"]),
        ("social commentary", ["美国警察", "执法", "社会", "案件"]),
        ("finance", ["stock", "finance", "trading", "money", "investment"]),
        ("gaming", ["game", "gaming", "esports"]),
        ("beauty fashion", ["makeup", "fashion", "outfit", "beauty"]),
        ("food", ["food", "recipe", "cook", "restaurant"]),
        ("travel", ["travel", "trip", "hotel", "flight"]),
    ]
    for label, keywords in keyword_groups:
        if all(keyword in text for keyword in keywords[: min(2, len(keywords))]):
            return label
        if sum(1 for keyword in keywords if keyword in text) >= 2:
            return label

    digg_count = int(engagement.get("digg_count", 0) or 0)
    if digg_count >= 10000:
        return "high-engagement general interest"
    return "general interest"


def normalize_feed_item(item: dict[str, Any], source_url: str, captured_at: str) -> dict[str, Any] | None:
    item_id = item.get("aweme_id") or item.get("id") or item.get("group_id")
    if not item_id:
        return None

    author_info = item.get("author") or item.get("author_info") or {}
    author = (
        author_info.get("nickname")
        or author_info.get("unique_id")
        or author_info.get("sec_uid")
        or "Unknown author"
    )
    title_or_caption = (
        item.get("desc")
        or item.get("title")
        or item.get("caption")
        or ((item.get("share_info") or {}).get("share_title"))
        or ""
    )
    engagement = item.get("statistics") or item.get("stats") or {}
    raw_signals = {
        "hashtags": _extract_hashtags(item),
        "music_title": ((item.get("music") or {}).get("title")) or "",
        "author_handle": author_info.get("unique_id") or "",
        "source_url": source_url,
        "captured_at": captured_at,
    }

    return {
        "source_mode": "backend-feed-json",
        "item_id": str(item_id),
        "author": str(author),
        "title_or_caption": str(title_or_caption),
        "video_url": f"https://www.douyin.com/video/{item_id}",
        "engagement": {
            "digg_count": int(engagement.get("digg_count", 0) or 0),
            "comment_count": int(engagement.get("comment_count", 0) or 0),
            "share_count": int(engagement.get("share_count", 0) or 0),
            "collect_count": int(engagement.get("collect_count", 0) or 0),
            "play_count": int(engagement.get("play_count", 0) or 0),
        },
        "raw_signals": raw_signals,
        "recommendation_guess": infer_recommendation_guess(
            str(title_or_caption),
            str(author),
            raw_signals,
            engagement,
        ),
        "confidence": "medium" if title_or_caption or raw_signals["hashtags"] else "low",
    }


def _candidate_lists(payload: Any) -> list[list[dict[str, Any]]]:
    candidates: list[list[dict[str, Any]]] = []
    if not isinstance(payload, dict):
        return candidates

    direct_keys = [
        "aweme_list",
        "item_list",
        "items",
        "list",
        "preload_awemes",
        "chime_video_list",
    ]
    for key in direct_keys:
        value = payload.get(key)
        if isinstance(value, list) and value and isinstance(value[0], dict):
            candidates.append(value)

    for nested_key in ["data", "result", "extra_info", "cache_info", "home_model"]:
        nested = payload.get(nested_key)
        if isinstance(nested, dict):
            for key in direct_keys:
                value = nested.get(key)
                if isinstance(value, list) and value and isinstance(value[0], dict):
                    candidates.append(value)
    return candidates


def extract_feed_items_from_payload(payload: Any, source_url: str) -> list[dict[str, Any]]:
    captured_at = datetime.now(timezone.utc).isoformat()
    items: list[dict[str, Any]] = []
    for candidate_list in _candidate_lists(payload):
        for raw_item in candidate_list:
            normalized = normalize_feed_item(raw_item, source_url=source_url, captured_at=captured_at)
            if normalized:
                items.append(normalized)
    return merge_unique_entries([], items)


def merge_unique_entries(
    existing_entries: list[dict[str, Any]],
    new_entries: list[dict[str, Any]],
    limit: int | None = None,
) -> list[dict[str, Any]]:
    merged = list(existing_entries)
    seen = {entry.get("item_id") for entry in merged}
    for entry in new_entries:
        item_id = entry.get("item_id")
        if item_id and item_id not in seen:
            merged.append(entry)
            seen.add(item_id)
        if limit is not None and len(merged) >= limit:
            break
    return merged


async def capture_metadata(count: int, port: int) -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []
    async with async_playwright() as playwright:
        browser = await playwright.chromium.connect_over_cdp(f"http://127.0.0.1:{port}")
        context = browser.contexts[0] if browser.contexts else await browser.new_context()
        page = await context.new_page()

        async def on_response(response):
            nonlocal entries
            if len(entries) >= count:
                return
            if not is_candidate_feed_response(
                response.url,
                response.headers.get("content-type"),
            ):
                return
            try:
                payload = await response.json()
            except Exception:
                return
            items = extract_feed_items_from_payload(payload, source_url=response.url)
            entries = merge_unique_entries(entries, items, limit=count)

        page.on("response", lambda response: asyncio.create_task(on_response(response)))

        await page.goto(DOUYIN_URL, wait_until="domcontentloaded")
        for _ in range(6):
            if len(entries) >= count:
                break
            await page.wait_for_timeout(2500)
            await page.mouse.wheel(0, 1200)
        await page.close()
    return entries[:count]


def write_manifest_entries(session_dir: Path, entries: list[dict[str, Any]]) -> Path:
    manifest_path = session_dir / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    manifest["entries"] = []
    for index, entry in enumerate(entries, start=1):
        enriched = dict(entry)
        enriched["index"] = index
        manifest["entries"].append(enriched)
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return manifest_path


async def run_capture(count: int, base_dir: Path, port: int) -> Path:
    selected_port = ensure_cdp_browser(port, profile_dir=base_dir / "chrome-profile")
    session_dir = create_session(base_dir=base_dir, count=count, session_label="backend")
    entries = await capture_metadata(count=count, port=selected_port)
    if len(entries) < count:
        raise RuntimeError(
            "No sufficient backend recommendation metadata was captured. "
            "Please make sure Douyin is reachable and the dedicated browser is logged in."
        )
    manifest_path = write_manifest_entries(session_dir, entries)
    return compile_report(manifest_path)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Capture 5-10 Douyin recommendation items from backend feed metadata only.",
    )
    parser.add_argument("--count", type=int, default=5, help="Recommendation count to capture, 5-10.")
    parser.add_argument("--base-dir", required=True, help="Base directory where session output should be created.")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="Preferred CDP port, default 9333.")
    args = parser.parse_args()

    if not 5 <= args.count <= 10:
        raise ValueError("count must be between 5 and 10")

    report_path = asyncio.run(run_capture(args.count, Path(args.base_dir), args.port))
    print(report_path)


if __name__ == "__main__":
    main()
