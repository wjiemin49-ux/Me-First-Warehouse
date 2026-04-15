---
name: content-collector
description: >
  Collect a URL or screenshot into a local Markdown archive and optionally sync it to Feishu Bitable.
  Trigger only when the user explicitly asks to collect, save, archive, or sync content.
---

# Content Collector

Self-contained social content collection for this Codex environment.

## When To Trigger

Only trigger this skill when the user clearly expresses collection intent, for example:

- `收藏这个链接：https://...`
- `把这张截图收藏到飞书`
- `保存这几个链接，并生成摘要`
- `collect this link`
- `save this screenshot to Feishu`

Do not trigger on a bare link with no explicit save or collect intent.

## Primary Workflow

Use the unified entrypoint:

```bash
python scripts/collect_content.py --url "<url>"
python scripts/collect_content.py --url "<url1>" --url "<url2>"
python scripts/collect_content.py --urls-file "C:\path\to\urls.txt"
python scripts/collect_content.py --image "C:\path\to\screenshot.png"
```

What it does:

1. Detect platform and choose the extraction strategy
2. Check the local dedupe cache
3. Extract content into a normalized `CollectedItem`
4. Save a local Markdown archive under `.archive/`
5. Upload the archive to Feishu and create a Bitable record when env vars are configured

## Runtime Behavior

- Local archive is always created first.
- Feishu sync is attempted automatically unless the caller passes `--skip-feishu`.
- If Feishu env vars are missing, the script keeps the local archive and returns a warning.
- Screenshot collection uses local OCR first. If OCR is not ready, run the Windows bootstrap script.
- Batch collection returns a summary object with per-link results.

## Extraction Coverage

- X/Twitter: syndication API first
- WeChat public articles: direct HTML extraction
- Reddit: `.json` endpoint first
- Hacker News: Firebase item API first
- Jike, Zhihu, Bilibili, generic web pages: HTML metadata + visible text fallback
- Screenshot OCR: local Tesseract with `chi_sim+eng`

## Setup

Persist Feishu env vars and install OCR once:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\bootstrap_windows.ps1 `
  -AppToken "your_app_token" `
  -TableId "your_table_id" `
  -UserAccessToken "your_user_access_token"
```

Required env vars:

- `FEISHU_BITABLE_APP_TOKEN`
- `FEISHU_BITABLE_TABLE_ID`
- `FEISHU_USER_ACCESS_TOKEN`

## Useful Commands

```bash
python scripts/extract_content.py "https://example.com/article"
python scripts/deduplicate.py "https://example.com/article"
python scripts/ocr_image.py --self-check
python scripts/save_to_bitable.py --validate-config
python scripts/collect_content.py --url "https://x.com/example/status/123"
python scripts/collect_content.py --url "https://x.com/example/status/123" --url "https://news.ycombinator.com/item?id=123"
```

## Files

- `scripts/collect_content.py`: end-to-end collector entrypoint
- `scripts/collector_extractors.py`: platform detection and content extraction
- `scripts/save_to_bitable.py`: Feishu upload and Bitable record creation
- `scripts/ocr_image.py`: local OCR and self-check
- `scripts/bootstrap_windows.ps1`: Windows setup for env vars and OCR
- `scripts/append_to_feishu.py`: optional Markdown formatter for manual Feishu doc backups
- `references/platforms.md`: extraction strategies by platform
- `references/feishu_config.md`: Feishu field and setup details

## Failure Handling

- If a required file, tool, token, permission, or network precondition is missing, say exactly what is missing and what the user needs to provide or enable.
- If the preferred path is unavailable, fall back to the closest supported workflow and explain the tradeoff.
- If the result is partial or low confidence, label it clearly instead of presenting it as complete.

## Checkpoints

- Pause for user confirmation before destructive, sensitive, high-cost, multi-target, or irreversible actions.
- For low-risk read-only or single-target work, proceed directly and summarize what was done.
