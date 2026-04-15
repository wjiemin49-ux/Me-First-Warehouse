---
name: phone-notes-to-personal-engine
description: Use when extracting unencrypted notes from the user's connected vivo/iQOO phone, converting exported `.txt` notes into deduplicated Markdown, splitting them by year, or preparing a source corpus for later personal-engine consolidation.
---

# Phone Notes To Personal Engine

## Overview

Use this skill for the user's verified vivo Notes workflow. Prefer the Notes app's batch path over per-note scraping: select all notes inside the app, export them as plain text, then convert the exported files into a deduplicated corpus with year buckets and manifests.

This skill prepares a source corpus. It does not perform the final personal-engine interpretation itself.

## Workflow

### 1. Export from the connected phone

Use the batch workflow first when the phone is connected and the user wants fresh data.

Run:

```powershell
python "C:\Users\MACHENIKE\.agents\skills\phone-notes-to-personal-engine\scripts\prepare_phone_notes_corpus.py" batch-export --output-dir "D:\me\脚本\output\phone_notes_corpus"
```

What it does:

- Verifies `adb` sees a connected device.
- Launches `com.android.notes/.Notes`.
- Uses the validated UI path: `笔记` tab -> long-press first note -> `全选` -> `更多` -> `导出` -> `导出为纯文本`.
- Waits for `/sdcard/Download/Notes/Export` to stabilize.
- Pulls the remote export directory to the local output folder.
- Converts the raw exports into Markdown and year buckets.

### 2. Prepare an already-exported directory

Use this when raw `.txt` exports already exist locally and you only need corpus preparation.

Run:

```powershell
python "C:\Users\MACHENIKE\.agents\skills\phone-notes-to-personal-engine\scripts\prepare_phone_notes_corpus.py" prepare-local --input-dir "D:\me\脚本\output\vivo_notes_batch\remote_export" --output-dir "D:\me\脚本\output\vivo_notes_batch_prepared" --current-year 2026
```

This mode:

- Reads exported `.txt` files.
- Deduplicates by raw content hash.
- Writes one Markdown file per unique note.
- Splits notes into `by_year/<year>/`.
- Creates a `recent_2025_2026/` shortcut tree.
- Writes `index.md`, `year_summary.md`, `source_manifest.md`, and `extraction_manifest.md`.

### 3. Hand off to later personal-engine analysis

For the next-turn consolidation pass, use these files as the source registry:

- `source_manifest.md`
- `extraction_manifest.md`
- `year_summary.md`
- `recent_2025_2026/2025`
- `recent_2025_2026/2026`

Treat the corpus as staged evidence. Do not flatten all years into one summary. The user explicitly wants `2025` and `2026` distinguished.

## Output Layout

After a successful run, expect:

- `remote_export/` for raw pulled `.txt` files
- `markdown/` for deduplicated note Markdown
- `by_year/<year>/` for year buckets
- `recent_2025_2026/2025/`
- `recent_2025_2026/2026/`
- `index.md`
- `year_summary.md`
- `source_manifest.md`
- `extraction_manifest.md`

## Validation

Minimum validation after running the workflow:

```powershell
python "C:\Users\MACHENIKE\.agents\skills\phone-notes-to-personal-engine\scripts\prepare_phone_notes_corpus.py" prepare-local --input-dir "D:\me\脚本\output\vivo_notes_batch\remote_export" --output-dir "D:\me\脚本\output\vivo_notes_batch_validation" --current-year 2026
```

Then confirm:

- `year_summary.md` exists.
- `source_manifest.md` exists.
- `markdown/` contains note files.
- `by_year/2025/` and `by_year/2026/` exist when those years are present.

## References

- For the validated UI path and caveats, read [references/workflow.md](references/workflow.md).
- For the downstream personal-engine handoff shape, read [references/personal-engine-handoff.md](references/personal-engine-handoff.md).

## Failure Handling

- If a required file, tool, token, permission, or network precondition is missing, say exactly what is missing and what the user needs to provide or enable.
- If the preferred path is unavailable, fall back to the closest supported workflow and explain the tradeoff.
- If the result is partial or low confidence, label it clearly instead of presenting it as complete.
