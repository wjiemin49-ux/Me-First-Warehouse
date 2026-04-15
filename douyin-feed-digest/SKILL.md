---
name: douyin-feed-digest
description: Use when a user says things like 帮我刷视频, 给我刷视频, 我想刷视频, or asks for a short-video recommendation digest. Default to Douyin, a 5-item sample, backend-only network metadata capture, and a short recommendation summary unless the user specifies otherwise.
---

# Douyin Feed Digest

Build a 5-10 item Douyin recommendation digest from backend/network metadata only.

This is the strict low-traffic default workflow:
- launch or attach to a dedicated CDP Chrome instance
- open Douyin without intentionally playing video media
- capture recommendation JSON from network responses
- extract 5 usable recommendation items
- compile one short markdown digest

## When To Use

- The user wants "watch a few Douyin videos and give me a text digest"
- The user says casual shortcut phrases like:
  - "帮我刷视频"
  - "给我刷视频"
  - "我想刷视频"
  - "帮我刷刷视频"
  - "你替我刷会儿视频"
- The user wants a short feed sample, not a full account audit
- The target is 5-10 videos, not one share link
- The user values structured notes over screenshots

Do not use this for:
- bulk downloading entire accounts
- publishing or uploading
- open-ended endless scrolling without a fixed sample size
- any run that must rely on playback, audio extraction, or DOM补看 to succeed

## Preconditions

- Prefer a dedicated clean Chrome CDP instance on port `9333`
- If `9333` is unavailable, use a nearby fixed fallback such as `9334` or `9335`
- Backend-only mode does not require `douyin-video-summary`, `ffmpeg`, or `whisper-cli`
- The browser may still need a valid logged-in Douyin state to expose recommendation feed metadata
- On Windows PowerShell, an ASCII-only base output path is safer for shell-captured smoke runs

## Zero-Friction Defaults

If the user gives a casual request without details, do not stop to ask for workflow confirmation first.

Default assumptions:
- platform: `Douyin`
- sample size: `5`
- mode: `backend-only`
- output: `text digest only`
- capture mode: network metadata only

Only ask follow-up questions if:
- the user explicitly wants a different platform
- the requested count is outside `5-10`
- login or CDP access blocks the task completely

## Workflow

### 1. Run backend capture

Run:

```powershell
python "{baseDir}\scripts\capture_feed_metadata.py" --count 5 --base-dir "D:\me\output\douyin-feed-digest" --port 9333
```

This flow should:
- launch or attach to dedicated CDP Chrome
- open Douyin
- block media resource loading
- listen for recommendation/feed JSON responses
- stop once 5 usable items are captured

Each entry written into `manifest.json` should look roughly like:

```json
{
  "index": 1,
  "source_mode": "backend-feed-json",
  "item_id": "734...",
  "title_or_caption": "AI editing tutorial",
  "author": "creator-name",
  "video_url": "https://www.douyin.com/video/123",
  "engagement": {
    "digg_count": 1234,
    "comment_count": 42
  },
  "raw_signals": {
    "hashtags": ["ai", "editing"],
    "music_title": "focus beat"
  },
  "recommendation_guess": "ai productivity",
  "confidence": "medium"
}
```

### 2. Compile the final text report

The capture script should already write `manifest.json` and compile `report.md`.

If you need to recompile manually, run:

```powershell
python "{baseDir}\scripts\compile_feed_report.py" --manifest "D:\me\output\douyin-feed-digest\<session>\manifest.json"
```

## Output

The final report contains:
- session metadata
- one overview section
- one section per video
- engagement, source mode, and confidence per item
- one short "Why it was likely recommended" line per item

Default output shape:

```text
D:\me\output\douyin-feed-digest\
  YYYYMMDD-HHMMSS-optional-label\
    manifest.json
    raw_notes.md
    report.md
```

## Recommended Agent Behavior

- If the user uses a shortcut phrase like "帮我刷视频", start the run directly instead of explaining the workflow first
- Stop exactly at the requested sample size
- Prefer concise metadata-backed notes over inflated interpretation
- Keep uncertain inferences labeled as guesses
- If backend metadata is unavailable, fail fast and ask for login or browser repair
- Do not fall back to playback, audio extraction, or DOM补看 in backend-only mode

## Common Mistakes

- Treating one shared link like a feed sample
- Keeping the old single-video summarizer in the default path
- Pretending metadata capture succeeded when no recommendation JSON was actually collected
- Claiming the report is complete before `report.md` is actually generated

## Verification

- Check `manifest.json` has `5-10` entries
- Check every entry has `source_mode=backend-feed-json`
- Run `compile_feed_report.py`
- Confirm `report.md` exists and includes `# Douyin Feed Digest`

If verification fails, report the actual blocker instead of claiming success.
