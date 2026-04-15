#!/usr/bin/env python3
"""End-to-end entrypoint for collecting URLs or screenshots into a local archive and Feishu."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from collector_common import (
    CollectedItem,
    archive_item,
    choose_category,
    generate_summary,
    guess_source,
    print_json,
    write_json_file,
)
from collector_extractors import extract_from_url
from deduplicate import add_to_cache, is_duplicate
from ocr_image import ocr_image
from save_to_bitable import FeishuConfigError, persist_item_and_archive


def build_item_from_ocr_only(image_path: str, ocr_result: dict[str, Any]) -> CollectedItem:
    text = str(ocr_result.get("text", "")).strip()
    title = text.splitlines()[0][:80] if text else "Screenshot Capture"
    summary = generate_summary(title, text)
    return CollectedItem(
        title=title or "Screenshot Capture",
        source="Screenshot OCR",
        platform="Screenshot",
        original_url="",
        summary=summary,
        content_markdown=f"# {title or 'Screenshot Capture'}\n\n{text or '_No text extracted._'}",
        screenshot_path=image_path,
        metadata={"category": choose_category(title, text, "Screenshot"), "ocr_only": True},
    )


def collect_from_image(image_path: str) -> tuple[CollectedItem, dict[str, Any] | None, dict[str, Any]]:
    ocr_result = ocr_image(image_path)
    if not ocr_result.get("success"):
        raise RuntimeError(ocr_result.get("error") or "OCR failed.")

    urls = list(ocr_result.get("urls") or [])
    if not urls:
        return build_item_from_ocr_only(image_path, ocr_result), None, ocr_result

    platform_info, item = extract_from_url(urls[0])
    item.screenshot_path = image_path
    item.metadata["ocr_urls"] = urls
    item.metadata["ocr_text_excerpt"] = str(ocr_result.get("text", ""))[:500]
    return item, platform_info, ocr_result


def collect_from_url(url: str) -> tuple[CollectedItem, dict[str, Any]]:
    platform_info, item = extract_from_url(url)
    item.metadata.setdefault("category", choose_category(item.title, item.content_markdown, item.platform))
    item.source = guess_source(item.original_url, author=item.author, platform=item.platform)
    return item, platform_info


def load_urls_from_file(path: str) -> list[str]:
    values: list[str] = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        candidate = line.strip()
        if not candidate or candidate.startswith("#"):
            continue
        values.append(candidate)
    return values


def handle_single_item(
    item: CollectedItem,
    *,
    platform_info: dict[str, Any] | None,
    ocr_result: dict[str, Any] | None,
    skip_feishu: bool,
    require_feishu: bool,
) -> dict[str, Any]:
    archive_path = archive_item(item)
    result: dict[str, Any] = {
        "success": True,
        "duplicate": False,
        "platform": platform_info,
        "item": item.to_dict(),
        "archive_path": str(archive_path),
    }
    if ocr_result is not None:
        result["ocr"] = ocr_result

    if not skip_feishu:
        if not item.original_url:
            result["feishu_saved"] = False
            result["warning"] = "No valid original URL was extracted, so Feishu sync was skipped."
            if require_feishu:
                result["success"] = False
        else:
            try:
                result["feishu"] = persist_item_and_archive(item, archive_path)
                result["feishu_saved"] = True
            except FeishuConfigError as exc:
                result["feishu_saved"] = False
                result["warning"] = str(exc)
                if require_feishu:
                    result["success"] = False
            except RuntimeError as exc:
                result["feishu_saved"] = False
                result["error"] = str(exc)
                result["success"] = False
    else:
        result["feishu_saved"] = False

    if item.original_url:
        add_to_cache(
            item.original_url,
            metadata={
                "title": item.title,
                "platform": item.platform,
                "archive_path": str(archive_path),
            },
        )

    return result


def handle_url_collection(
    url: str,
    *,
    skip_feishu: bool,
    skip_dedupe: bool,
    require_feishu: bool,
) -> dict[str, Any]:
    if not skip_dedupe:
        duplicate = is_duplicate(url)
        if duplicate.get("is_duplicate"):
            return {"success": True, "duplicate": True, **duplicate}

    item, platform_info = collect_from_url(url)
    return handle_single_item(
        item,
        platform_info=platform_info,
        ocr_result=None,
        skip_feishu=skip_feishu,
        require_feishu=require_feishu,
    )


def handle_image_collection(
    image_path: str,
    *,
    skip_feishu: bool,
    skip_dedupe: bool,
    require_feishu: bool,
) -> dict[str, Any]:
    item, platform_info, ocr_result = collect_from_image(image_path)
    if item.original_url and not skip_dedupe:
        duplicate = is_duplicate(item.original_url)
        if duplicate.get("is_duplicate"):
            return {"success": True, "duplicate": True, "ocr": ocr_result, **duplicate}

    return handle_single_item(
        item,
        platform_info=platform_info,
        ocr_result=ocr_result,
        skip_feishu=skip_feishu,
        require_feishu=require_feishu,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Collect URLs or screenshots into a local archive and Feishu.")
    source_group = parser.add_mutually_exclusive_group(required=True)
    source_group.add_argument("--url", action="append", help="A URL to collect. Repeat to collect multiple URLs.")
    source_group.add_argument("--urls-file", help="UTF-8 text file with one URL per line.")
    source_group.add_argument("--image", help="A screenshot path to OCR before collecting.")
    parser.add_argument("--skip-feishu", action="store_true", help="Do not upload to Feishu or create Bitable records.")
    parser.add_argument("--skip-dedupe", action="store_true", help="Skip duplicate checks before collecting.")
    parser.add_argument("--require-feishu", action="store_true", help="Fail the result if the Feishu save step cannot complete.")
    parser.add_argument("--output-file", help="Optional path to write the JSON result for automation workflows.")
    args = parser.parse_args()

    if args.image:
        result = handle_image_collection(
            args.image,
            skip_feishu=args.skip_feishu,
            skip_dedupe=args.skip_dedupe,
            require_feishu=args.require_feishu,
        )
        if args.output_file:
            write_json_file(result, args.output_file)
        print_json(result)
        raise SystemExit(0 if result.get("success") else 1)

    urls = list(args.url or [])
    if args.urls_file:
        urls.extend(load_urls_from_file(args.urls_file))

    if not urls:
        parser.error("At least one URL is required when using --url or --urls-file")

    results = [
        handle_url_collection(
            url,
            skip_feishu=args.skip_feishu,
            skip_dedupe=args.skip_dedupe,
            require_feishu=args.require_feishu,
        )
        for url in urls
    ]

    if len(results) == 1:
        if args.output_file:
            write_json_file(results[0], args.output_file)
        print_json(results[0])
        raise SystemExit(0 if results[0].get("success") else 1)

    summary = {
        "success": all(bool(result.get("success")) for result in results),
        "count": len(results),
        "succeeded": sum(1 for result in results if result.get("success")),
        "duplicates": sum(1 for result in results if result.get("duplicate")),
        "results": results,
    }
    if args.output_file:
        write_json_file(summary, args.output_file)
    print_json(summary)
    raise SystemExit(0 if summary["success"] else 1)


if __name__ == "__main__":
    main()
