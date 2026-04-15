#!/usr/bin/env python3
"""Unit tests for the self-contained content collector skill."""

from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

SCRIPT_DIR = Path(__file__).resolve().parent / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

from collector_common import (  # noqa: E402
    CollectedItem,
    build_archive_markdown,
    choose_category,
    normalize_title,
    write_json_file,
)
from collector_extractors import detect_platform  # noqa: E402
from collect_content import load_urls_from_file  # noqa: E402
from deduplicate import normalize_url  # noqa: E402
from ocr_image import detect_platform_from_url, extract_urls_from_text  # noqa: E402
from save_to_bitable import build_bitable_fields, persist_item_and_archive, validate_bitable_config  # noqa: E402


class PlatformTests(unittest.TestCase):
    def test_detect_platform_known_and_generic(self) -> None:
        self.assertEqual(detect_platform("https://x.com/test/status/1")["platform_id"], "twitter")
        self.assertEqual(detect_platform("https://mp.weixin.qq.com/s/abc")["platform_id"], "weixin")
        self.assertEqual(detect_platform("https://example.com/post")["platform_id"], "generic")

    def test_normalize_url_removes_alias_and_tracking(self) -> None:
        normalized = normalize_url("https://twitter.com/openai/status/1?utm_source=test&ref=abc")
        self.assertEqual(normalized, "https://x.com/openai/status/1")

    def test_normalize_title_decodes_and_strips_suffix(self) -> None:
        title = normalize_title("Design Quotations: &#34;Hello&#34; | Hacker News")
        self.assertEqual(title, 'Design Quotations: "Hello"')


class OcrTests(unittest.TestCase):
    def test_extract_urls_and_platforms(self) -> None:
        text = "Read https://x.com/test/status/1 and www.zhihu.com/question/42"
        urls = extract_urls_from_text(text)
        self.assertEqual(urls[0], "https://x.com/test/status/1")
        self.assertEqual(urls[1], "https://www.zhihu.com/question/42")
        self.assertEqual(detect_platform_from_url(urls[1]), "zhihu")


class ArchiveTests(unittest.TestCase):
    def test_archive_markdown_contains_summary_and_content(self) -> None:
        item = CollectedItem(
            title="A useful tool",
            source="OpenAI",
            platform="X/Twitter",
            original_url="https://x.com/test/status/1",
            summary="A concise summary.",
            content_markdown="# A useful tool\n\nFull body.",
        )
        markdown = build_archive_markdown(item)
        self.assertIn("## Summary", markdown)
        self.assertIn("## Content", markdown)
        self.assertEqual(choose_category(item.title, item.content_markdown, item.platform), "\u5de5\u5177\u63a8\u8350")

    def test_write_json_file_persists_payload(self) -> None:
        payload = {"success": True, "count": 2}
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "result.json"
            write_json_file(payload, path)
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")), payload)


class CliTests(unittest.TestCase):
    def test_load_urls_from_file_skips_comments_and_blanks(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "urls.txt"
            path.write_text("# comment\n\nhttps://a.example\nhttps://b.example\n", encoding="utf-8")
            self.assertEqual(load_urls_from_file(str(path)), ["https://a.example", "https://b.example"])


class FeishuTests(unittest.TestCase):
    def test_build_bitable_fields_uses_expected_field_names(self) -> None:
        item = CollectedItem(
            title="HN launch",
            source="Hacker News",
            platform="Hacker News",
            original_url="https://news.ycombinator.com/item?id=1",
            summary="Launch summary",
            content_markdown="# Launch\n\nContent",
            metadata={"category": "\u4ea7\u54c1\u60f3\u6cd5"},
        )
        fields = build_bitable_fields(item, file_token="file_token_123", archive_name="launch.md")
        self.assertIn("\u6807\u9898", fields)
        self.assertIn("\u6765\u6e90", fields)
        self.assertIn("\u5206\u7c7b", fields)
        self.assertIn("\u539f\u6587\u94fe\u63a5", fields)
        self.assertIn("\u6458\u8981\u5185\u5bb9", fields)
        self.assertIn("\u539f\u6587\u6587\u4ef6", fields)
        self.assertEqual(fields["\u539f\u6587\u6587\u4ef6"], "https://open.feishu.cn/open-apis/drive/v1/medias/file_token_123/download")

    def test_persist_uploads_before_record_create(self) -> None:
        item = CollectedItem(
            title="Launch",
            source="OpenAI",
            platform="X/Twitter",
            original_url="https://x.com/test/status/1",
            summary="summary",
            content_markdown="# Launch\n\nBody",
            metadata={"category": "\u5de5\u5177\u63a8\u8350"},
        )
        calls: list[str] = []

        with tempfile.TemporaryDirectory() as temp_dir:
            archive_path = Path(temp_dir) / "launch.md"
            archive_path.write_text("body", encoding="utf-8")

            def fake_upload(app_token: str, token: str, path: Path) -> dict[str, str]:
                calls.append("upload")
                self.assertEqual(path, archive_path)
                return {"file_token": "file_123"}

            def fake_create(app_token: str, table_id: str, token: str, fields: dict[str, object]) -> dict[str, object]:
                calls.append("create")
                self.assertIn("\u539f\u6587\u6587\u4ef6", fields)
                return {"record": {"record_id": "rec_123"}}

            with mock.patch("save_to_bitable.upload_file_to_bitable", side_effect=fake_upload):
                with mock.patch("save_to_bitable.create_bitable_record", side_effect=fake_create):
                    result = persist_item_and_archive(
                        item,
                        archive_path,
                        app_token="app_123",
                        table_id="tbl_123",
                        token="token_123",
                    )

        self.assertEqual(calls, ["upload", "create"])
        self.assertEqual(result["record_id"], "rec_123")

    def test_validate_bitable_config_reports_missing_fields(self) -> None:
        mock_fields = [
            {"field_name": "\u6807\u9898"},
            {"field_name": "\u6765\u6e90"},
            {"field_name": "\u5206\u7c7b"},
        ]
        with mock.patch("save_to_bitable.get_bitable_fields", return_value=mock_fields):
            report = validate_bitable_config(app_token="app_123", table_id="tbl_123", token="token_123")
        self.assertFalse(report["success"])
        self.assertIn("\u539f\u6587\u94fe\u63a5", report["missing_fields"])


if __name__ == "__main__":
    unittest.main()
