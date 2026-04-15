from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_PATH = ROOT / "assets" / "manifest-template.json"


def _slugify(label: str | None) -> str:
    if not label:
        return ""
    slug = re.sub(r"[^A-Za-z0-9\u4e00-\u9fff_-]+", "-", label.strip())
    slug = re.sub(r"-{2,}", "-", slug).strip("-_")
    return slug


def _load_template() -> dict:
    if TEMPLATE_PATH.exists():
        return json.loads(TEMPLATE_PATH.read_text(encoding="utf-8"))
    return {
        "platform": "douyin",
        "mode": "backend-only",
        "output_style": "recommended-digest",
        "workflow_version": "2.0.0",
        "session_id": "",
        "created_at": "",
        "target_count": 5,
        "entries": [],
    }


def create_session(
    base_dir: str | Path,
    count: int,
    session_label: str | None = None,
    platform: str = "douyin",
) -> Path:
    if not 5 <= count <= 10:
        raise ValueError("count must be between 5 and 10")

    base_path = Path(base_dir)
    base_path.mkdir(parents=True, exist_ok=True)

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    slug = _slugify(session_label)
    session_name = f"{stamp}-{slug}" if slug else stamp
    session_dir = base_path / session_name
    session_dir.mkdir(parents=True, exist_ok=False)

    manifest = _load_template()
    manifest["platform"] = platform
    manifest["mode"] = "backend-only"
    manifest["output_style"] = "recommended-digest"
    manifest["workflow_version"] = "2.0.0"
    manifest["session_id"] = session_name
    manifest["created_at"] = datetime.now(timezone.utc).isoformat()
    manifest["target_count"] = count
    manifest["entries"] = []

    manifest_path = session_dir / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    raw_notes = ["# Raw Notes", "", f"Target videos: {count}", ""]
    for idx in range(1, count + 1):
        raw_notes.extend(
            [
                f"## Video {idx}",
                "- status: pending",
                "- source_mode: backend-feed-json",
                "- item_id:",
                "- title_or_caption:",
                "- author:",
                "- video_url:",
                "- engagement:",
                "- raw_signals:",
                "- recommendation_guess:",
                "- confidence: low | medium | high",
                "",
            ]
        )
    (session_dir / "raw_notes.md").write_text(
        "\n".join(raw_notes) + "\n",
        encoding="utf-8",
    )

    return session_dir


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Scaffold a backend-only Douyin feed digest session.",
    )
    parser.add_argument("--count", type=int, default=5, help="Target video count, 5-10.")
    parser.add_argument(
        "--base-dir",
        default=str(Path.cwd() / "output" / "douyin-feed-digest"),
        help="Base directory for generated session folders.",
    )
    parser.add_argument("--session-label", default=None, help="Optional label suffix.")
    args = parser.parse_args()

    session_dir = create_session(
        base_dir=args.base_dir,
        count=args.count,
        session_label=args.session_label,
    )
    print(session_dir)


if __name__ == "__main__":
    main()
