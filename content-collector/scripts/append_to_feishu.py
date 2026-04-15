#!/usr/bin/env python3
"""Format collected items as Markdown for manual appends to a Feishu document."""

from __future__ import annotations

from datetime import datetime
import json
import re
import sys

from collector_common import print_json


def format_content_item(item: dict, index: int) -> str:
    platform = item.get("platform", "未知平台")
    author = item.get("author", "未知作者")
    title = item.get("title", "")
    content = item.get("content") or item.get("content_markdown") or ""
    url = item.get("url") or item.get("original_url") or ""
    created_at = item.get("created_at") or item.get("published_at") or ""
    summary = item.get("summary", "")
    keywords = item.get("keywords") or item.get("tags") or []
    reason = item.get("reason", "")
    stats = item.get("stats", {})

    stats_parts = []
    if stats.get("likes"):
        stats_parts.append(f"Likes {stats['likes']}")
    if stats.get("retweets"):
        stats_parts.append(f"Retweets {stats['retweets']}")
    if stats.get("bookmarks"):
        stats_parts.append(f"Bookmarks {stats['bookmarks']}")
    if stats.get("views"):
        stats_parts.append(f"Views {stats['views']}")
    if stats.get("comments"):
        stats_parts.append(f"Comments {stats['comments']}")
    stats_str = " | ".join(stats_parts) if stats_parts else "无"

    time_str = created_at
    if isinstance(created_at, str) and len(created_at) > 10:
        try:
            dt = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
            time_str = dt.strftime("%Y-%m-%d %H:%M")
        except (ValueError, TypeError):
            pass

    keywords_str = ", ".join(keywords) if keywords else "无"
    plain_text = re.sub(r"^# .*?$", "", str(content), flags=re.M).strip()
    display_title = title if title else (plain_text[:30] + "..." if len(plain_text) > 30 else plain_text or "Untitled")

    return f"""### {index}. {display_title}

| 属性 | 内容 |
|:---|:---|
| **作者** | {author} |
| **平台** | {platform} |
| **发布时间** | {time_str or '未知'} |
| **原文链接** | {url or '无'} |
| **互动数据** | {stats_str} |

**原文内容**：
{content if content else '（未提取到正文）'}

**AI 摘要**：
{summary if summary else '（待生成）'}

**关键词**：{keywords_str}

**为什么收藏**：
{reason if reason else '（待补充）'}

---
"""


def get_next_index(doc_content: str) -> int:
    if not doc_content:
        return 1
    matches = re.findall(r"###\s+(\d+)\s*\.", doc_content)
    if matches:
        return max(int(match) for match in matches) + 1
    return 1


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python append_to_feishu.py '<json_content>'", file=sys.stderr)
        raise SystemExit(1)

    try:
        item = json.loads(sys.argv[1])
    except json.JSONDecodeError as exc:
        print(f"JSON parse error: {exc}", file=sys.stderr)
        raise SystemExit(1)

    formatted = format_content_item(item, item.get("index", 1))
    print_json(
        {
            "success": True,
            "markdown": formatted,
            "item": item,
            "note": "Use this Markdown with a Feishu document append flow if you want a manual doc backup.",
        }
    )


if __name__ == "__main__":
    main()
