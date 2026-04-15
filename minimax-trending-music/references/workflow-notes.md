# Workflow Notes

## Proven API Behavior

The bundled script was hardened from a real working session.

Key findings:

- `https://api.minimax.chat/v1` worked with the tested MiniMax key.
- `https://api.minimaxi.com/v1` can act as a fallback.
- `https://api.minimax.io/v1` returned `invalid api key` during the same session.
- `output_format=url` returned signed OSS links that later failed with `403`.
- `output_format=hex` worked reliably and should remain the default.

Do not simplify the script back to a single endpoint or URL-only downloads without retesting.

## Output Contract

For each song, expect:

- one `.mp3`
- one `.lyrics.txt`
- one `.json` manifest

For each batch, expect:

- one `run_summary.json`

The script writes timestamped filenames in the form:

- `YYYYMMDD_HHMMSS_index_title.mp3`

## Retry Rules

Retry a song when one of these is true:

- duration is under about `90` seconds and the user asked for `1.5-3` minutes
- lyrics are too short to support a fuller arrangement
- the hook is weak or not memorable enough
- the emotional angle misses the requested scene

Preferred fix order:

1. Expand lyric structure to two verses plus repeated choruses.
2. Add a clearer memory phrase in the chorus.
3. Supply `manual_lyrics` and `manual_style_tags`.
4. Rerun only the failed song instead of the full batch.

## Metadata Rule

If `mutagen` is installed, the script embeds:

- title
- artist placeholder
- style tags
- lyrics

If `mutagen` is not installed, rely on the sidecar `.lyrics.txt` file.
