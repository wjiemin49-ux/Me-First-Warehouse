# Content Collector Incremental Report

## Current Status

The skill is now self-contained for this Codex environment and supports:

- Manual link collection
- Screenshot OCR collection
- Batch collection through repeated `--url` flags or `--urls-file`
- Local Markdown archiving
- Optional Feishu upload and Bitable record creation
- Windows bootstrap for OCR and environment setup

## Findings From This Review

1. Extraction quality still had room to improve.
   - Some titles kept HTML entities such as `&#34;`
   - Some site suffixes like `| Hacker News` leaked into archived titles

2. The CLI was usable for interactive runs but less convenient for automation.
   - Results were only printed to stdout
   - There was no built-in way to save a structured JSON report to disk

3. The feature surface was ahead of the docs in one place.
   - The skill now supports batch collection, so the interface should explicitly document that

## Incremental Directions

### Direction A: Improve Extraction Output Quality

Focus on better normalization rather than more complex scraping logic.

- Normalize extracted titles
- Decode HTML entities early
- Strip common site suffixes from titles
- Keep fallback behavior simple and explicit

Why this direction:

- It immediately improves archive readability
- It reduces noisy record titles in Feishu
- It avoids deeper architectural change

### Direction B: Improve Automation Friendliness

Expose a stable machine-readable interface around the collector.

- Add `--output-file` support to `collect_content.py`
- Preserve stdout output for interactive use
- Write the exact JSON result to a file when requested

Why this direction:

- It makes the collector easier to compose in future workflows
- It supports cron jobs, wrapper scripts, and downstream processing
- It does not complicate the core collection flow

## Changes Implemented In This Increment

- Reworked shared normalization helpers in `scripts/collector_common.py`
- Added title normalization and HTML entity cleanup in `scripts/collector_extractors.py`
- Added `--output-file` support in `scripts/collect_content.py`
- Updated `SKILL.md` to document batch collection
- Kept the existing Feishu and OCR flow unchanged to avoid unnecessary surface area changes

## Validation

- Python compile checks passed
- Unit tests passed
- Batch collection smoke test passed

## Recommended Next Increment

1. Add a dedicated `--report-file` or `--markdown-report` mode for human-friendly run summaries
2. Add optional field auto-probing for Feishu URL vs text field compatibility
3. Add a lightweight fixture-based extraction regression suite for representative platform samples
