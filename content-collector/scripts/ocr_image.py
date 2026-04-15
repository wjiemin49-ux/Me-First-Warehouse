#!/usr/bin/env python3
"""Local OCR helpers for screenshots used by the content collector skill."""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from urllib.parse import urlparse

from collector_common import print_json

try:
    import pytesseract
    from PIL import Image

    OCR_IMPORTS_READY = True
except ImportError:
    OCR_IMPORTS_READY = False
    pytesseract = None  # type: ignore[assignment]
    Image = None  # type: ignore[assignment]


def extract_urls_from_text(text: str) -> list[str]:
    patterns = [
        r"https?://[^\s<>'\"\]]+",
        r"www\.[^\s<>'\"\]]+",
        r"(?:x\.com|twitter\.com|mp\.weixin\.qq\.com|okjike\.com|jike\.cn|reddit\.com|news\.ycombinator\.com|zhihu\.com|bilibili\.com|b23\.tv)[^\s<>'\"\]]*",
    ]
    urls: list[str] = []
    seen: set[str] = set()
    for pattern in patterns:
        for match in re.findall(pattern, text):
            value = match.strip().rstrip(".,)")
            if value.startswith("www."):
                value = f"https://{value}"
            if not value:
                continue
            if any(value in existing or existing in value for existing in seen):
                continue
            if value not in seen:
                seen.add(value)
                urls.append(value)
    return urls


def detect_platform_from_url(url: str) -> str:
    domain = urlparse(url).netloc.lower()
    if any(value in domain for value in ("x.com", "twitter.com")):
        return "twitter"
    if "mp.weixin.qq.com" in domain:
        return "weixin"
    if any(value in domain for value in ("okjike.com", "jike.cn")):
        return "jike"
    if "reddit.com" in domain:
        return "reddit"
    if "news.ycombinator.com" in domain:
        return "hackernews"
    if "bilibili.com" in domain or "b23.tv" in domain:
        return "bilibili"
    if "zhihu.com" in domain:
        return "zhihu"
    return "generic"


def candidate_tesseract_paths() -> list[Path]:
    candidates = []
    if shutil.which("tesseract"):
        candidates.append(Path(shutil.which("tesseract") or ""))
    candidates.extend(
        [
            Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe"),
            Path(r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe"),
            Path.home() / "AppData" / "Local" / "Programs" / "Tesseract-OCR" / "tesseract.exe",
        ]
    )
    return [path for path in candidates if path and path.exists()]


def find_tesseract_binary() -> Path | None:
    for path in candidate_tesseract_paths():
        if path.exists():
            return path
    return None


def candidate_tessdata_dirs(binary: Path | None) -> list[Path]:
    candidates: list[Path] = []
    env_value = os.environ.get("TESSDATA_PREFIX", "").strip()
    if env_value:
        env_path = Path(env_value)
        if env_path.name.lower() == "tessdata":
            candidates.append(env_path)
        else:
            candidates.append(env_path / "tessdata")
            candidates.append(env_path)
    candidates.extend(
        [
            Path.home() / "AppData" / "Local" / "Tesseract-OCR" / "tessdata",
            Path(__file__).resolve().parents[1] / ".tessdata",
        ]
    )
    if binary:
        candidates.append(binary.parent / "tessdata")
    unique: list[Path] = []
    seen: set[str] = set()
    for candidate in candidates:
        marker = str(candidate)
        if marker not in seen:
            seen.add(marker)
            unique.append(candidate)
    return [path for path in unique if path.exists()]


def list_tesseract_languages(binary: Path) -> tuple[list[str], str]:
    for tessdata_dir in candidate_tessdata_dirs(binary):
        completed = subprocess.run(
            [str(binary), "--list-langs", "--tessdata-dir", str(tessdata_dir)],
            capture_output=True,
            text=True,
            check=False,
            encoding="utf-8",
            errors="ignore",
        )
        if completed.returncode == 0:
            languages = [
                line.strip()
                for line in completed.stdout.splitlines()
                if line.strip() and "List of available languages" not in line
            ]
            if languages:
                return languages, str(tessdata_dir)

    completed = subprocess.run(
        [str(binary), "--list-langs"],
        capture_output=True,
        text=True,
        check=False,
        encoding="utf-8",
        errors="ignore",
    )
    if completed.returncode != 0:
        return [], ""
    languages = [line.strip() for line in completed.stdout.splitlines() if line.strip() and "List of available languages" not in line]
    return languages, ""


def ocr_self_check() -> dict[str, object]:
    binary = find_tesseract_binary()
    languages, tessdata_dir = list_tesseract_languages(binary) if binary else ([], "")
    return {
        "success": bool(binary and OCR_IMPORTS_READY and "chi_sim" in languages and "eng" in languages),
        "tesseract_binary": str(binary) if binary else "",
        "python_packages_ready": OCR_IMPORTS_READY,
        "tessdata_dir": tessdata_dir,
        "languages": languages,
        "missing": [
            reason
            for reason, condition in (
                ("tesseract_binary", binary is None),
                ("python_packages", not OCR_IMPORTS_READY),
                ("chi_sim", "chi_sim" not in languages),
                ("eng", "eng" not in languages),
            )
            if condition
        ],
    }


def ocr_image(image_path: str) -> dict[str, object]:
    if not os.path.exists(image_path):
        return {
            "success": False,
            "method": "none",
            "text": "",
            "urls": [],
            "platforms": [],
            "error": f"Image not found: {image_path}",
        }

    check = ocr_self_check()
    if not check["success"]:
        return {
            "success": False,
            "method": "local_tesseract",
            "text": "",
            "urls": [],
            "platforms": [],
            "error": "Local OCR is not ready. Run bootstrap_windows.ps1 to install or repair it.",
            "self_check": check,
        }

    binary = Path(str(check["tesseract_binary"]))
    assert OCR_IMPORTS_READY and pytesseract is not None and Image is not None
    pytesseract.pytesseract.tesseract_cmd = str(binary)
    image = Image.open(image_path)
    config = ""
    if check.get("tessdata_dir"):
        config = f'--tessdata-dir {check["tessdata_dir"]}'
    text = pytesseract.image_to_string(image, lang="chi_sim+eng", config=config)
    urls = extract_urls_from_text(text)
    return {
        "success": True,
        "method": "local_tesseract",
        "text": text.strip(),
        "urls": urls,
        "platforms": [detect_platform_from_url(url) for url in urls],
        "self_check": check,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run OCR on a screenshot for content collection.")
    parser.add_argument("image_path", nargs="?", help="Path to the screenshot image.")
    parser.add_argument("--self-check", action="store_true", help="Check whether local OCR is fully configured.")
    args = parser.parse_args()

    if args.self_check:
        print_json(ocr_self_check())
        return

    if not args.image_path:
        parser.error("image_path is required unless --self-check is used")
    print_json(ocr_image(args.image_path))


if __name__ == "__main__":
    main()
