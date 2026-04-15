---
name: windows-screenshot-automation
description: Build, debug, and extend Windows local screenshot automation workflows that watch screenshot folders and clipboard images, rename and archive captures, and run quietly in the background. Use when working on screenshot auto-handler scripts, clipboard screenshot ingestion, Windows startup/background behavior, screenshot path discovery, or troubleshooting why screenshots did not reach the target archive.
---

# Windows Screenshot Automation

## Overview

Inspect the current Windows screenshot automation project before changing behavior. Distinguish whether the user created a real image file or only copied an image into the clipboard, then debug the matching ingestion path.

Read [references/project-map.md](references/project-map.md) when you need the current project layout, config keys, or the clipboard ingestion flow.

## Workflow

1. Inspect the existing project first.
   Run `scripts/inspect-runtime.ps1` when debugging a live setup, especially if the user says screenshots are not appearing in the target folder.
2. Decide which ingestion path is failing.
   If a new image file appeared under `SOURCE_DIRS`, debug the file watcher path.
   If no new file appeared and the user used `Win + Shift + S`, `Print Screen`, or a screenshot tool that copies into the clipboard, debug the clipboard watcher path.
3. Keep the pipeline deterministic.
   Reuse the main processing pipeline for renaming, moving, archiving, and record storage. Add new watchers or staging steps rather than duplicating file-processing logic.
4. Keep configuration centralized.
   Put user-adjustable paths and intervals in `.env` and `config/settings.py`. Do not hide Windows-specific paths inside deep modules.
5. Prefer graceful degradation.
   If an optional dependency such as `watchdog` is unavailable, fall back to fast polling instead of failing startup.

## Clipboard Cases

- Treat clipboard screenshots as a separate input source.
- Verify `ENABLE_CLIPBOARD_WATCHER`, `CLIPBOARD_POLL_INTERVAL_SECONDS`, and `CLIPBOARD_STAGE_DIR`.
- Save clipboard images into a staging directory, then submit the staged file to the normal pipeline.
- Assume clipboard mode may ingest any newly copied image, not just screenshots, unless the project has stricter heuristics.
- When troubleshooting clipboard behavior, verify both:
  - whether the clipboard currently contains an image
  - whether the project started after the clipboard watcher code was deployed

## File Cases

- Confirm `SOURCE_DIRS` points to the real screenshot save folder.
- Check `logs/app.log` for watcher startup and candidate detection.
- Check `data/processed_records.db` to see whether the file was already processed or failed earlier.
- Keep the write-complete check in place. Do not trade correctness for raw speed when files are still being written.

## Resources

- Use `scripts/inspect-runtime.ps1` to gather the current configuration, running processes, clipboard image state, and recent logs.
- Read [references/project-map.md](references/project-map.md) for the current local project map and the existing troubleshooting checklist.

## Validation

- Run the project test suite after code changes: `python -m pytest -q`
- If troubleshooting a live issue, confirm the path end-to-end:
  - produce a file-based screenshot and verify it reaches the dated archive
  - produce a clipboard-based screenshot and verify it is staged, then archived

## Failure Handling

- If a required file, tool, token, permission, or network precondition is missing, say exactly what is missing and what the user needs to provide or enable.
- If the preferred path is unavailable, fall back to the closest supported workflow and explain the tradeoff.
- If the result is partial or low confidence, label it clearly instead of presenting it as complete.

## Output Format and Examples

- Prefer copy-paste-ready output instead of abstract advice alone.
- Include a short example when helpful, such as a command block, checklist, table, path list, or next-step list.
- State assumptions, blockers, limitations, and verification status explicitly.
