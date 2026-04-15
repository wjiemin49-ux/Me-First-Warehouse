#!/usr/bin/env python3
"""Platform detection and extraction helpers for the content collector skill."""

from __future__ import annotations

from datetime import datetime, timezone
from html import unescape
from html.parser import HTMLParser
import json
import re
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlparse
from urllib.request import Request, urlopen

from collector_common import (
    CollectedItem,
    choose_category,
    clean_text,
    generate_summary,
    guess_source,
    normalize_title,
)

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/123.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
}

PLATFORM_RULES: dict[str, dict[str, Any]] = {
    "twitter": {
        "domains": ["x.com", "twitter.com", "mobile.twitter.com"],
        "label": "X/Twitter",
        "strategy": "twitter_api",
        "note": "Use X syndication endpoint for tweet text and metadata.",
    },
    "weixin": {
        "domains": ["mp.weixin.qq.com"],
        "label": "WeChat Official Account",
        "strategy": "wechat_html",
        "note": "Extract article HTML directly from the public page.",
    },
    "jike": {
        "domains": ["okjike.com", "jike.cn", "m.okjike.com", "web.okjike.com"],
        "label": "Jike",
        "strategy": "generic_html",
        "note": "Prefer OpenGraph metadata, then fall back to visible page text.",
    },
    "reddit": {
        "domains": ["reddit.com", "www.reddit.com", "old.reddit.com"],
        "label": "Reddit",
        "strategy": "reddit_json",
        "note": "Use Reddit JSON first, then HTML fallback.",
    },
    "hackernews": {
        "domains": ["news.ycombinator.com"],
        "label": "Hacker News",
        "strategy": "hn_api",
        "note": "Use the Firebase item API first, then HTML fallback.",
    },
    "zhihu": {
        "domains": ["zhihu.com", "www.zhihu.com", "zhuanlan.zhihu.com"],
        "label": "Zhihu",
        "strategy": "generic_html",
        "note": "Extract title, summary, and visible text from article HTML.",
    },
    "bilibili": {
        "domains": ["bilibili.com", "www.bilibili.com", "b23.tv"],
        "label": "Bilibili",
        "strategy": "generic_html",
        "note": "Collect title and description from page metadata.",
    },
}

ERROR_PAGE_MARKERS = {
    "WeChat Official Account": (
        "\u53c2\u6570\u9519\u8bef",
        "\u5185\u5bb9\u56e0\u8fdd\u89c4\u65e0\u6cd5\u67e5\u770b",
        "\u6b64\u5185\u5bb9\u5df2\u88ab\u53d1\u5e03\u8005\u5220\u9664",
        "\u8be5\u94fe\u63a5\u5df2\u8fc7\u671f",
    ),
    "Zhihu": (
        "403 Forbidden",
        "\u4f60\u4f3c\u4e4e\u6765\u5230\u4e86\u6ca1\u6709\u77e5\u8bc6\u5b58\u5728\u7684\u8352\u539f",
        "\u4f60\u8bbf\u95ee\u7684\u9875\u9762\u4e0d\u5b58\u5728",
    ),
}


class MetaParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.title_parts: list[str] = []
        self.meta: dict[str, str] = {}
        self._in_title = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {key.lower(): (value or "") for key, value in attrs}
        if tag.lower() == "title":
            self._in_title = True
            return
        if tag.lower() != "meta":
            return
        key = attr_map.get("property") or attr_map.get("name")
        value = attr_map.get("content", "")
        if key and value:
            self.meta[key.lower()] = value.strip()

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "title":
            self._in_title = False

    def handle_data(self, data: str) -> None:
        if self._in_title and data.strip():
            self.title_parts.append(data.strip())

    @property
    def title(self) -> str:
        return " ".join(self.title_parts).strip()


def http_get(url: str, *, accept: str = "text/html", timeout: int = 20) -> bytes:
    request = Request(url, headers={**DEFAULT_HEADERS, "Accept": accept})
    with urlopen(request, timeout=timeout) as response:
        return response.read()


def http_get_json(url: str, timeout: int = 20) -> dict[str, Any] | list[Any]:
    payload = http_get(url, accept="application/json, text/plain, */*", timeout=timeout)
    return json.loads(payload.decode("utf-8"))


def detect_platform(url: str) -> dict[str, Any]:
    domain = urlparse(url).netloc.lower()
    bare_domain = domain.lstrip("www.")
    for platform_id, rule in PLATFORM_RULES.items():
        if any(candidate in domain or candidate in bare_domain for candidate in rule["domains"]):
            return {
                "platform_id": platform_id,
                "platform_label": rule["label"],
                "strategy": rule["strategy"],
                "note": rule["note"],
                "url": url,
            }
    return {
        "platform_id": "generic",
        "platform_label": "Generic Web",
        "strategy": "generic_html",
        "note": "Use generic HTML extraction and visible text fallback.",
        "url": url,
    }


def html_to_text(html_text: str) -> str:
    text = re.sub(r"<!--.*?-->", " ", html_text, flags=re.S)
    text = re.sub(r"<script\b.*?</script>", " ", text, flags=re.I | re.S)
    text = re.sub(r"<style\b.*?</style>", " ", text, flags=re.I | re.S)
    text = re.sub(r"<(br|/p|/div|/article|/section|/li|/tr|/h\d)\b[^>]*>", "\n", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    return clean_text(unescape(text))


def parse_meta(html_text: str) -> tuple[str, dict[str, str]]:
    parser = MetaParser()
    parser.feed(html_text)
    return parser.title, parser.meta


def extract_element_by_hint(html_text: str, hints: list[str]) -> str:
    for hint in hints:
        pattern = re.compile(
            rf"<(?P<tag>\w+)[^>]+(?:id|class)=[\"'][^\"']*{re.escape(hint)}[^\"']*[\"'][^>]*>(?P<body>.*?)</(?P=tag)>",
            flags=re.I | re.S,
        )
        match = pattern.search(html_text)
        if match:
            text = html_to_text(match.group("body"))
            if len(text) >= 60:
                return text
    return ""


def normalize_timestamp(epoch_value: int | float | None) -> str:
    if not epoch_value:
        return ""
    return datetime.fromtimestamp(epoch_value, tz=timezone.utc).isoformat(timespec="seconds")


def markdown_from_text(title: str, body: str) -> str:
    body = clean_text(body)
    if not body:
        return f"# {title}\n\n_No content extracted._"
    return f"# {title}\n\n{body}"


def is_platform_error_page(platform_label: str, title: str, content: str) -> bool:
    haystack = f"{title}\n{content}"
    markers = ERROR_PAGE_MARKERS.get(platform_label, ())
    return any(marker in haystack for marker in markers)


def extract_twitter(url: str, platform_info: dict[str, Any]) -> CollectedItem:
    match = re.search(r"/status/(\d+)", url)
    if not match:
        return extract_generic_html(url, platform_info)

    tweet_id = match.group(1)
    endpoint = f"https://cdn.syndication.twimg.com/tweet-result?id={tweet_id}&lang=zh-cn"
    payload = http_get_json(endpoint)
    text = clean_text(payload.get("text", ""))
    user = payload.get("user") or {}
    author = user.get("screen_name") or user.get("name") or ""
    title = normalize_title(text.splitlines()[0][:90] if text else f"Tweet {tweet_id}")
    summary = generate_summary(title, text)
    source = guess_source(url, author=f"@{author}" if author and not author.startswith("@") else author, platform=platform_info["platform_label"])
    metadata = {
        "category": choose_category(title, text, platform_info["platform_label"]),
        "extraction_method": "twitter_api",
        "tweet_id": tweet_id,
        "stats": {
            "likes": payload.get("favorite_count"),
            "retweets": payload.get("retweet_count"),
            "replies": payload.get("reply_count"),
        },
    }
    return CollectedItem(
        title=title,
        source=source,
        platform=platform_info["platform_label"],
        original_url=url,
        summary=summary,
        content_markdown=markdown_from_text(title, text),
        author=source,
        published_at="",
        tags=[],
        metadata=metadata,
    )


def extract_reddit(url: str, platform_info: dict[str, Any]) -> CollectedItem:
    json_url = url if url.endswith(".json") else url.rstrip("/") + ".json"
    payload = http_get_json(json_url)
    if not isinstance(payload, list) or not payload:
        return extract_generic_html(url, platform_info)

    post = payload[0]["data"]["children"][0]["data"]
    title = normalize_title(post.get("title", "") or "Untitled Reddit Post")
    body = clean_text(post.get("selftext", "")) or clean_text(post.get("url_overridden_by_dest", ""))
    comments: list[str] = []
    if len(payload) > 1:
        for child in payload[1]["data"].get("children", [])[:3]:
            data = child.get("data") or {}
            comment_text = clean_text(data.get("body", ""))
            if comment_text:
                comments.append(comment_text)
    combined = body
    if comments:
        combined = "\n\n".join([segment for segment in [body, "Top comments:", *comments] if segment])
    author = post.get("author", "")
    summary = generate_summary(title, combined)
    source = guess_source(url, author=f"u/{author}" if author else "", platform=post.get("subreddit_name_prefixed", platform_info["platform_label"]))
    metadata = {
        "category": choose_category(title, combined, platform_info["platform_label"]),
        "extraction_method": "reddit_json",
        "score": post.get("score"),
        "num_comments": post.get("num_comments"),
    }
    return CollectedItem(
        title=title,
        source=source,
        platform=platform_info["platform_label"],
        original_url=url,
        summary=summary,
        content_markdown=markdown_from_text(title, combined),
        author=f"u/{author}" if author else "",
        published_at=normalize_timestamp(post.get("created_utc")),
        metadata=metadata,
    )


def extract_hacker_news(url: str, platform_info: dict[str, Any]) -> CollectedItem:
    query = parse_qs(urlparse(url).query)
    item_id = query.get("id", [""])[0]
    if not item_id:
        return extract_generic_html(url, platform_info)

    payload = http_get_json(f"https://hacker-news.firebaseio.com/v0/item/{item_id}.json")
    title = normalize_title(payload.get("title", "") or f"Hacker News Item {item_id}")
    body = clean_text(html_to_text(payload.get("text", "")))
    target_url = payload.get("url", "")
    content_parts = [body] if body else []
    if target_url:
        content_parts.append(f"Linked URL: {target_url}")
    content = "\n\n".join(content_parts)
    summary = generate_summary(title, content or target_url)
    metadata = {
        "category": choose_category(title, content or target_url, platform_info["platform_label"]),
        "extraction_method": "hn_api",
        "score": payload.get("score"),
        "descendants": payload.get("descendants"),
    }
    return CollectedItem(
        title=title,
        source=guess_source(url, platform=platform_info["platform_label"]),
        platform=platform_info["platform_label"],
        original_url=url,
        summary=summary,
        content_markdown=markdown_from_text(title, content or target_url or title),
        author=payload.get("by", ""),
        published_at=normalize_timestamp(payload.get("time")),
        metadata=metadata,
    )


def extract_generic_html(url: str, platform_info: dict[str, Any]) -> CollectedItem:
    payload = http_get(url)
    html_text = payload.decode("utf-8", errors="ignore")
    title_text, meta = parse_meta(html_text)

    content_hints = {
        "WeChat Official Account": ["js_content", "rich_media_content"],
        "Zhihu": ["RichContent", "Post-RichText", "RichText"],
        "Jike": ["content", "post-content"],
        "Bilibili": ["desc-info", "video-desc", "desc"],
    }
    hints = content_hints.get(platform_info["platform_label"], ["article", "content", "main", "post", "body"])
    content = extract_element_by_hint(html_text, hints)
    if not content:
        content = clean_text(meta.get("description") or meta.get("og:description") or html_to_text(html_text))
    title = normalize_title(meta.get("og:title") or title_text or "Untitled Web Content")
    author = clean_text(meta.get("author") or meta.get("og:site_name") or "")

    if is_platform_error_page(platform_info["platform_label"], title, content):
        raise ValueError(f"{platform_info['platform_label']} returned an error page instead of article content.")

    summary = generate_summary(title, content)
    metadata = {
        "category": choose_category(title, content, platform_info["platform_label"]),
        "extraction_method": platform_info["strategy"],
        "content_length": len(content),
    }
    return CollectedItem(
        title=title,
        source=guess_source(url, author=author, platform=platform_info["platform_label"]),
        platform=platform_info["platform_label"],
        original_url=url,
        summary=summary,
        content_markdown=markdown_from_text(title, content),
        author=author,
        published_at="",
        metadata=metadata,
    )


def fallback_item(url: str, platform_info: dict[str, Any], error: Exception) -> CollectedItem:
    title = normalize_title(urlparse(url).path.rstrip("/").split("/")[-1] or url)
    content = f"Content extraction failed. Original URL: {url}"
    return CollectedItem(
        title=title,
        source=guess_source(url, platform=platform_info["platform_label"]),
        platform=platform_info["platform_label"],
        original_url=url,
        summary=generate_summary(title, content),
        content_markdown=markdown_from_text(title, content),
        metadata={
            "category": choose_category(title, content, platform_info["platform_label"]),
            "extraction_method": "fallback_item",
            "extraction_error": str(error),
        },
    )


def extract_from_url(url: str) -> tuple[dict[str, Any], CollectedItem]:
    platform_info = detect_platform(url)
    strategy = platform_info["strategy"]
    try:
        if strategy == "twitter_api":
            item = extract_twitter(url, platform_info)
        elif strategy == "reddit_json":
            item = extract_reddit(url, platform_info)
        elif strategy == "hn_api":
            item = extract_hacker_news(url, platform_info)
        else:
            item = extract_generic_html(url, platform_info)
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError, KeyError, ValueError) as exc:
        if strategy != "generic_html":
            try:
                fallback = extract_generic_html(url, platform_info)
                fallback.metadata["extraction_error"] = str(exc)
                fallback.metadata["fallback_used"] = True
                item = fallback
            except (HTTPError, URLError, TimeoutError, json.JSONDecodeError, KeyError, ValueError) as fallback_exc:
                item = fallback_item(url, platform_info, fallback_exc)
        else:
            item = fallback_item(url, platform_info, exc)

    item.metadata.setdefault("category", choose_category(item.title, item.content_markdown, item.platform))
    return platform_info, item
