from __future__ import annotations

import argparse
import hashlib
import shutil
import subprocess
import time
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
import re


NOTES_COMPONENT = "com.android.notes/.Notes"
REMOTE_EXPORT_DIR = "/sdcard/Download/Notes/Export"

# Validated on the user's current vivo/iQOO phone layout.
NOTE_TAB_TAP = (135, 2275)
FIRST_NOTE_LONG_PRESS = (540, 520, 1200)
SELECT_ALL_TAP = (110, 210)
MORE_TAP = (900, 2240)
EXPORT_TAP = (720, 2030)
EXPORT_TEXT_TAP = (540, 2060)


@dataclass(frozen=True)
class PreparedNote:
    title: str
    exported_at: str
    body: str
    source_file_name: str
    duplicate_copies: int
    year: str
    digest: str


def run_adb(*args: str, timeout: float = 60.0) -> str:
    completed = subprocess.run(
        ["adb", *args],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )
    return completed.stdout


def run_adb_shell(script: str, timeout: float = 60.0) -> str:
    completed = subprocess.run(
        ["adb", "shell", script],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )
    return completed.stdout


def adb_device_ready() -> bool:
    output = run_adb("devices", "-l", timeout=15.0)
    for line in output.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("List of devices attached"):
            continue
        columns = stripped.split()
        if len(columns) >= 2 and columns[1] == "device":
            return True
    return False


def remote_snapshot(remote_dir: str) -> dict[str, float]:
    output = run_adb_shell(
        f'for f in "{remote_dir}"/*; do [ -f "$f" ] && stat -c "%Y|%n" "$f"; done',
        timeout=30.0,
    )
    snapshot: dict[str, float] = {}
    for line in output.splitlines():
        if "|" not in line:
            continue
        timestamp, path = line.split("|", 1)
        try:
            snapshot[path] = float(timestamp)
        except ValueError:
            continue
    return snapshot


def safe_name(text: str, fallback: str) -> str:
    cleaned = re.sub(r"[\t\r\n]+", " ", text).strip()
    cleaned = re.sub(r'[<>:"/\\|?*]', "", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned)
    cleaned = cleaned[:80].rstrip(" .")
    return cleaned or fallback


def parse_exported_text(raw_text: str) -> tuple[str, str]:
    normalized = raw_text.replace("\r\n", "\n").strip()
    if not normalized:
        return ("", "")
    first_line, *rest = normalized.split("\n")
    return (first_line.strip(), "\n".join(rest).strip())


def infer_year(exported_at: str, current_year: int) -> str:
    if exported_at.startswith("20") and len(exported_at) >= 4:
        return exported_at[:4]
    if exported_at:
        return str(current_year)
    return "unknown"


def collect_prepared_notes(input_dir: Path, current_year: int) -> list[PreparedNote]:
    grouped: dict[str, dict[str, object]] = {}
    for path in sorted(input_dir.rglob("*.txt")):
        raw_text = path.read_text(encoding="utf-8")
        digest = hashlib.sha1(raw_text.encode("utf-8")).hexdigest()
        bucket = grouped.setdefault(
            digest,
            {
                "paths": [],
                "raw_text": raw_text,
            },
        )
        bucket["paths"].append(path)

    prepared: list[PreparedNote] = []
    for digest, bucket in sorted(grouped.items(), key=lambda item: item[1]["paths"][0].name):
        primary = bucket["paths"][0]
        exported_at, body = parse_exported_text(bucket["raw_text"])
        title = safe_name(primary.stem, fallback=f"note-{len(prepared) + 1:04d}")
        prepared.append(
            PreparedNote(
                title=title,
                exported_at=exported_at,
                body=body,
                source_file_name=primary.name,
                duplicate_copies=len(bucket["paths"]),
                year=infer_year(exported_at, current_year),
                digest=digest,
            )
        )
    return prepared


def write_markdown_outputs(
    notes: list[PreparedNote],
    *,
    output_dir: Path,
    input_dir: Path,
    current_year: int,
) -> None:
    markdown_dir = output_dir / "markdown"
    by_year_dir = output_dir / "by_year"
    recent_dir = output_dir / "recent_2025_2026"

    markdown_dir.mkdir(parents=True, exist_ok=True)
    by_year_dir.mkdir(parents=True, exist_ok=True)
    recent_dir.mkdir(parents=True, exist_ok=True)

    year_counts = Counter(note.year for note in notes)

    index_lines = [
        "# Phone Notes Corpus",
        "",
        f"- raw_export_file_count: {len(list(input_dir.rglob('*.txt')))}",
        f"- deduplicated_markdown_count: {len(notes)}",
        f"- current_year_for_implicit_timestamps: {current_year}",
        "",
        "## Notes",
        "",
    ]

    for idx, note in enumerate(notes, 1):
        file_name = f"{idx:04d}_{note.title}.md"
        md_text = "\n".join(
            [
                f"# {note.title}",
                "",
                f"- exported_at: {note.exported_at or 'unknown'}",
                f"- inferred_year: {note.year}",
                f"- source_file: {note.source_file_name}",
                f"- duplicate_copies: {note.duplicate_copies}",
                f"- content_sha1: {note.digest}",
                "",
                "## Body",
                "",
                note.body,
                "",
            ]
        )
        markdown_path = markdown_dir / file_name
        markdown_path.write_text(md_text, encoding="utf-8")

        year_path = by_year_dir / note.year
        year_path.mkdir(parents=True, exist_ok=True)
        shutil.copy2(markdown_path, year_path / file_name)

        if note.year in {"2025", "2026"}:
            recent_year_path = recent_dir / note.year
            recent_year_path.mkdir(parents=True, exist_ok=True)
            shutil.copy2(markdown_path, recent_year_path / file_name)

        index_lines.append(
            f"{idx}. {note.title} | exported_at={note.exported_at or 'unknown'} | inferred_year={note.year} | duplicate_copies={note.duplicate_copies}"
        )

    (output_dir / "index.md").write_text("\n".join(index_lines) + "\n", encoding="utf-8")

    year_summary_lines = [
        "# Notes Year Summary",
        "",
        "Rules:",
        "- Explicit timestamps like `2025.07.01 22:11` stay in their explicit year.",
        f"- Timestamps without explicit years are assigned to `{current_year}`.",
        "",
        "## Counts",
        "",
    ]
    for year in sorted(year_counts):
        year_summary_lines.append(f"- {year}: {year_counts[year]}")
    year_summary_lines.extend(
        [
            "",
            "## Paths",
            "",
            f"- by_year: {by_year_dir}",
            f"- recent_2025_2026: {recent_dir}",
        ]
    )
    (output_dir / "year_summary.md").write_text(
        "\n".join(year_summary_lines) + "\n",
        encoding="utf-8",
    )

    source_manifest_lines = [
        "# Source Manifest",
        "",
        f"- source_name: phone_notes_export_{datetime.now().strftime('%Y-%m-%d_%H%M%S')}",
        "- source_type: phone_notes_export",
        "- phone_app: com.android.notes",
        f"- remote_export_dir: {REMOTE_EXPORT_DIR}",
        f"- local_input_dir: {input_dir}",
        f"- local_markdown_dir: {markdown_dir}",
        f"- raw_export_file_count: {len(list(input_dir.rglob('*.txt')))}",
        f"- deduplicated_markdown_count: {len(notes)}",
        "",
        "## Year Counts",
        "",
    ]
    for year in sorted(year_counts):
        source_manifest_lines.append(f"- {year}: {year_counts[year]}")
    (output_dir / "source_manifest.md").write_text(
        "\n".join(source_manifest_lines) + "\n",
        encoding="utf-8",
    )

    extraction_manifest_lines = [
        "# Extraction Manifest",
        "",
        "## Completed",
        "",
        "- Read exported plain-text notes from the local input directory.",
        "- Deduplicated notes by raw content hash.",
        "- Converted unique notes into Markdown.",
        "- Split Markdown into year buckets.",
        "- Created a recent-only view for 2025 and 2026.",
        "",
        "## Output Paths",
        "",
        f"- markdown: {markdown_dir}",
        f"- by_year: {by_year_dir}",
        f"- recent_2025_2026: {recent_dir}",
        f"- index: {output_dir / 'index.md'}",
        f"- year_summary: {output_dir / 'year_summary.md'}",
        f"- source_manifest: {output_dir / 'source_manifest.md'}",
        "",
        "## Pending",
        "",
        "- Personal-engine interpretation should happen in a later analysis pass.",
        "- Keep 2025 and 2026 distinct during later consolidation.",
    ]
    (output_dir / "extraction_manifest.md").write_text(
        "\n".join(extraction_manifest_lines) + "\n",
        encoding="utf-8",
    )


def prepare_local(input_dir: Path, output_dir: Path, current_year: int) -> None:
    if not input_dir.exists():
        raise FileNotFoundError(f"input directory not found: {input_dir}")
    notes = collect_prepared_notes(input_dir, current_year=current_year)
    output_dir.mkdir(parents=True, exist_ok=True)
    write_markdown_outputs(notes, output_dir=output_dir, input_dir=input_dir, current_year=current_year)
    print(
        {
            "raw_export_file_count": len(list(input_dir.rglob("*.txt"))),
            "deduplicated_markdown_count": len(notes),
            "output_dir": str(output_dir),
        }
    )


def wait_for_export_completion(before: dict[str, float], *, timeout_seconds: int, poll_seconds: float) -> None:
    deadline = time.time() + timeout_seconds
    changed_once = False
    stable_polls = 0
    previous = None

    while time.time() < deadline:
        current = remote_snapshot(REMOTE_EXPORT_DIR)
        if current != before:
            changed_once = True
        if current == previous:
            stable_polls += 1
        else:
            stable_polls = 0
        previous = current
        if changed_once and stable_polls >= 3:
            return
        time.sleep(poll_seconds)

    raise TimeoutError("batch export did not stabilize before timeout")


def batch_export(output_dir: Path, *, timeout_seconds: int, poll_seconds: float, current_year: int) -> None:
    if not adb_device_ready():
        raise RuntimeError("adb device is not connected in `device` state")

    before = remote_snapshot(REMOTE_EXPORT_DIR)

    run_adb("shell", "am", "start", "-W", "-n", NOTES_COMPONENT, timeout=20.0)
    time.sleep(1.2)
    run_adb("shell", "input", "tap", str(NOTE_TAB_TAP[0]), str(NOTE_TAB_TAP[1]), timeout=10.0)
    time.sleep(1.0)
    run_adb(
        "shell",
        "input",
        "swipe",
        str(FIRST_NOTE_LONG_PRESS[0]),
        str(FIRST_NOTE_LONG_PRESS[1]),
        str(FIRST_NOTE_LONG_PRESS[0]),
        str(FIRST_NOTE_LONG_PRESS[1]),
        str(FIRST_NOTE_LONG_PRESS[2]),
        timeout=10.0,
    )
    time.sleep(1.0)
    run_adb("shell", "input", "tap", str(SELECT_ALL_TAP[0]), str(SELECT_ALL_TAP[1]), timeout=10.0)
    time.sleep(1.0)
    run_adb("shell", "input", "tap", str(MORE_TAP[0]), str(MORE_TAP[1]), timeout=10.0)
    time.sleep(1.0)
    run_adb("shell", "input", "tap", str(EXPORT_TAP[0]), str(EXPORT_TAP[1]), timeout=10.0)
    time.sleep(1.0)
    run_adb(
        "shell",
        "input",
        "tap",
        str(EXPORT_TEXT_TAP[0]),
        str(EXPORT_TEXT_TAP[1]),
        timeout=10.0,
    )

    wait_for_export_completion(
        before,
        timeout_seconds=timeout_seconds,
        poll_seconds=poll_seconds,
    )

    raw_dir = output_dir / "remote_export"
    raw_dir.parent.mkdir(parents=True, exist_ok=True)
    run_adb("pull", REMOTE_EXPORT_DIR, str(raw_dir), timeout=600.0)
    prepare_local(raw_dir, output_dir, current_year=current_year)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Prepare a phone-notes corpus for personal-engine work.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    batch_parser = subparsers.add_parser("batch-export", help="Trigger the validated vivo batch export path, pull files, and prepare the corpus.")
    batch_parser.add_argument("--output-dir", required=True, help="Local output directory.")
    batch_parser.add_argument("--timeout-seconds", type=int, default=180, help="How long to wait for the remote export to stabilize.")
    batch_parser.add_argument("--poll-seconds", type=float, default=1.0, help="Polling interval while waiting for batch export completion.")
    batch_parser.add_argument("--current-year", type=int, default=datetime.now().year, help="Year assigned to implicit timestamps without explicit years.")

    local_parser = subparsers.add_parser("prepare-local", help="Convert a local exported `.txt` directory into the prepared corpus structure.")
    local_parser.add_argument("--input-dir", required=True, help="Local directory containing exported `.txt` files.")
    local_parser.add_argument("--output-dir", required=True, help="Local output directory.")
    local_parser.add_argument("--current-year", type=int, default=datetime.now().year, help="Year assigned to implicit timestamps without explicit years.")

    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.command == "batch-export":
        batch_export(
            Path(args.output_dir),
            timeout_seconds=args.timeout_seconds,
            poll_seconds=args.poll_seconds,
            current_year=args.current_year,
        )
        return 0

    if args.command == "prepare-local":
        prepare_local(
            Path(args.input_dir),
            Path(args.output_dir),
            current_year=args.current_year,
        )
        return 0

    raise RuntimeError(f"unsupported command: {args.command}")


if __name__ == "__main__":
    raise SystemExit(main())
