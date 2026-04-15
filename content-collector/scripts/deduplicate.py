#!/usr/bin/env python3
"""URL deduplication helpers for content collection."""

from __future__ import annotations

from datetime import datetime, timedelta
import logging
import os
import re
from typing import Any
from urllib.error import URLError
from urllib.parse import parse_qs, urlencode, urlparse
from urllib.request import Request, urlopen

from collector_common import print_json
import json

logger = logging.getLogger(__name__)

DOMAIN_ALIASES = {
    "twitter.com": "x.com",
    "www.twitter.com": "x.com",
    "mobile.twitter.com": "x.com",
    "www.x.com": "x.com",
    "m.okjike.com": "okjike.com",
    "web.okjike.com": "okjike.com",
    "www.okjike.com": "okjike.com",
    "old.reddit.com": "reddit.com",
    "www.reddit.com": "reddit.com",
    "np.reddit.com": "reddit.com",
    "i.reddit.com": "reddit.com",
    "amp.reddit.com": "reddit.com",
    "www.weixin.qq.com": "mp.weixin.qq.com",
}

SHORT_URL_DOMAINS = {"t.co", "bit.ly", "tinyurl.com", "goo.gl", "ow.ly", "is.gd", "buff.ly", "b23.tv"}
TRACKING_PARAMS = {
    "utm_source",
    "utm_medium",
    "utm_campaign",
    "utm_term",
    "utm_content",
    "fbclid",
    "gclid",
    "ref",
    "source",
    "spm_id_from",
}

CACHE_FILE = os.path.join(os.path.dirname(__file__), "..", ".cache", "collected_urls.json")
CACHE_TTL_DAYS = 30
CACHE_MAX_ENTRIES = 1000


def ensure_cache_dir() -> None:
    os.makedirs(os.path.dirname(CACHE_FILE), exist_ok=True)


def _cleanup_cache(cache: dict[str, Any]) -> dict[str, Any]:
    cutoff = datetime.now() - timedelta(days=CACHE_TTL_DAYS)
    active: dict[str, Any] = {}
    for normalized_url, entry in cache.items():
        try:
            timestamp = datetime.fromisoformat(str(entry.get("date", "")))
        except (TypeError, ValueError):
            active[normalized_url] = entry
            continue
        if timestamp >= cutoff:
            active[normalized_url] = entry
    if len(active) > CACHE_MAX_ENTRIES:
        sorted_entries = sorted(active.items(), key=lambda pair: pair[1].get("date", ""), reverse=True)
        active = dict(sorted_entries[:CACHE_MAX_ENTRIES])
    return active


def load_cache() -> dict[str, Any]:
    ensure_cache_dir()
    if not os.path.exists(CACHE_FILE):
        return {}
    with open(CACHE_FILE, "r", encoding="utf-8-sig") as handle:
        cache = json.load(handle)
    return _cleanup_cache(cache)


def save_cache(cache: dict[str, Any]) -> None:
    ensure_cache_dir()
    with open(CACHE_FILE, "w", encoding="utf-8") as handle:
        json.dump(cache, handle, ensure_ascii=False, indent=2)


def resolve_short_url(url: str, timeout: int = 8) -> str:
    parsed = urlparse(url)
    if parsed.netloc.lower() not in SHORT_URL_DOMAINS:
        return url
    try:
        request = Request(url, method="HEAD", headers={"User-Agent": "Mozilla/5.0"})
        with urlopen(request, timeout=timeout) as response:
            return response.url
    except (URLError, OSError, ValueError) as exc:
        logger.debug("Short link expansion failed for %s: %s", url, exc)
        return url


def normalize_url(url: str) -> str:
    resolved = resolve_short_url(url)
    parsed = urlparse(resolved)
    netloc = DOMAIN_ALIASES.get(parsed.netloc.lower(), parsed.netloc.lower())
    path = parsed.path.rstrip("/")
    query = parse_qs(parsed.query)
    filtered = {key: value for key, value in query.items() if key not in TRACKING_PARAMS}
    base_url = f"{parsed.scheme}://{netloc}{path}"
    if filtered:
        return f"{base_url}?{urlencode(filtered, doseq=True)}"
    return base_url


def extract_url_from_text(text: str) -> list[str]:
    pattern = r'https?://[^\s<>"\')\]]+(?:\([^\s]*\))?'
    return [normalize_url(match) for match in re.findall(pattern, text)]


def is_duplicate(url: str, doc_content: str | None = None) -> dict[str, Any]:
    normalized = normalize_url(url)
    cache = load_cache()
    if normalized in cache:
        return {
            "is_duplicate": True,
            "source": "cache",
            "normalized_url": normalized,
            "message": f"Link already collected on {cache[normalized].get('date', 'unknown time')}.",
        }

    if doc_content:
        existing_urls = extract_url_from_text(doc_content)
        if normalized in existing_urls:
            return {
                "is_duplicate": True,
                "source": "document",
                "normalized_url": normalized,
                "message": "Link already exists in the provided document content.",
            }

    return {
        "is_duplicate": False,
        "source": "none",
        "normalized_url": normalized,
        "message": "Link is new and can be collected.",
    }


def add_to_cache(url: str, metadata: dict[str, Any] | None = None) -> None:
    cache = load_cache()
    normalized = normalize_url(url)
    cache[normalized] = {
        "original_url": url,
        "date": datetime.now().isoformat(timespec="seconds"),
        "metadata": metadata or {},
    }
    save_cache(cache)


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Check or update the collected URL cache.")
    parser.add_argument("url", nargs="?", help="The URL to inspect.")
    parser.add_argument("--add", dest="add_url", help="Add a URL to the local cache.")
    parser.add_argument("--doc-file", help="Optional local file used to check document-level duplicates.")
    args = parser.parse_args()

    if args.add_url:
        add_to_cache(args.add_url)
        print_json({"success": True, "message": f"Added to cache: {args.add_url}"})
        return

    if not args.url:
        parser.error("url is required unless --add is used")

    doc_content = None
    if args.doc_file:
        with open(args.doc_file, "r", encoding="utf-8") as handle:
            doc_content = handle.read()
    print_json(is_duplicate(args.url, doc_content))


if __name__ == "__main__":
    main()
