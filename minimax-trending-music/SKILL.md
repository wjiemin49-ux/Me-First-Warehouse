---
name: minimax-trending-music
description: Generate short-video-ready AI songs with MiniMax Music, save MP3 + lyrics + JSON manifests locally, and shape prompts from KuGou or Douyin-style trend cues. Use when the user mentions MiniMax Music, `music-2.5`, KuGou/抖音/快手热歌参考, viral BGM, batch song generation, local music export, or wants a reusable workflow for Chinese AI music creation.
---

# MiniMax Trending Music

## Overview

Reuse a proven workflow for Chinese short-video-style AI music generation:

- Shape one or more song concepts around current trend cues.
- Generate lyrics and music through MiniMax.
- Save `.mp3`, `.lyrics.txt`, `.json`, and `run_summary.json`.
- Retry short or weak outputs with manual lyrics when needed.

Default output directory: `D:\me\音乐\AI音乐尝试存放处`

## Decide The Path

1. If the user asks for the latest trend fit, inspect KuGou rank pages first and extract current hook, rhythm, emotion, and chorus patterns. Use [references/trend-playbook.md](references/trend-playbook.md).
2. If the user already gave clear style requirements, skip browsing and start from the bundled concept JSON.
3. If the user wants finished files on disk, run the bundled script instead of rewriting MiniMax API code.
4. If one song comes out too short or the lyrics are weak, switch that concept to `manual_lyrics` and rerun only that song.

## Run The Bundled Script

Use [scripts/generate_trending_batch.py](scripts/generate_trending_batch.py) as the default entry point.

PowerShell:

```powershell
$env:MINIMAX_API_KEY='your-key'
python .\scripts\generate_trending_batch.py --count 3
```

Use custom concepts:

```powershell
$env:MINIMAX_API_KEY='your-key'
python .\scripts\generate_trending_batch.py --concepts-file .\scripts\douyin_concepts.json --count 3 --model music-2.5 --continue-on-error
```

Retry a single song with manual lyrics:

```powershell
$env:MINIMAX_API_KEY='your-key'
python .\scripts\generate_trending_batch.py --concepts-file .\scripts\heart_retry.json --count 1
```

## Prepare Concepts

Edit [scripts/douyin_concepts.json](scripts/douyin_concepts.json) for normal batch generation.

Each concept supports:

- `seed_title`
- `lyrics_prompt`
- `music_prompt`
- optional `manual_lyrics`
- optional `manual_style_tags`

Use `manual_lyrics` when you need stricter structure, longer duration, or tighter control over the hook and phrasing.

Use [scripts/heart_retry.json](scripts/heart_retry.json) as the pattern for manual retry.

## Validate Output

After each run:

1. Check that the output directory contains `.mp3`, `.lyrics.txt`, `.json`, and `run_summary.json`.
2. Read `music_response.extra_info.music_duration` from the JSON manifest.
3. Treat tracks under about 90 seconds as retry candidates when the user asked for 1.5-3 minutes.
4. Keep the newest passing version and remove or ignore earlier weak attempts.

## Follow Runtime Rules

- Pass `MINIMAX_API_KEY` through the environment only. Do not write the key into any skill file.
- Prefer model `music-2.5` unless the user asks for another model.
- Let the bundled script handle endpoint fallback and audio decoding. Do not revert to the older `output_format=url` flow unless you have verified the download link works.
- Use sidecar lyrics files by default. If `mutagen` is installed, the script will also embed title and lyrics into MP3 metadata automatically.

## Use References

- Use [references/trend-playbook.md](references/trend-playbook.md) for KuGou trend extraction and prompt shaping.
- Use [references/workflow-notes.md](references/workflow-notes.md) for the proven API and retry rules from this session.

## Checkpoints

- Pause for user confirmation before destructive, sensitive, high-cost, multi-target, or irreversible actions.
- For low-risk read-only or single-target work, proceed directly and summarize what was done.
