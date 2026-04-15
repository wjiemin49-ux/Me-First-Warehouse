# Project Map

## Current Local Project

- Project root: `D:\me\jietu`
- Primary entrypoint: `D:\me\jietu\main.py`
- Runtime config: `D:\me\jietu\.env`
- Central settings model: `D:\me\jietu\config\settings.py`
- Processing pipeline: `D:\me\jietu\src\app\pipeline.py`
- File watchers: `D:\me\jietu\src\watcher\poll_watcher.py`, `D:\me\jietu\src\watcher\fs_watcher.py`
- Clipboard watcher: `D:\me\jietu\src\watcher\clipboard_watcher.py`
- Clipboard helpers: `D:\me\jietu\src\utils\clipboard_utils.py`
- Clipboard save script: `D:\me\jietu\scripts\save_clipboard_image.ps1`
- Runtime logs: `D:\me\jietu\logs\app.log`, `D:\me\jietu\logs\launcher.log`
- Record store: `D:\me\jietu\data\processed_records.db`

## Important Config Keys

- `SOURCE_DIRS`: semicolon-separated screenshot source directories
- `TARGET_DIR`: archive root, currently `D:\截图`
- `WATCH_MODE`: `poll` or `fs`
- `ENABLE_CLIPBOARD_WATCHER`: ingest clipboard images such as `Win + Shift + S`
- `CLIPBOARD_POLL_INTERVAL_SECONDS`: clipboard polling interval
- `CLIPBOARD_STAGE_DIR`: staging directory for clipboard images before pipeline processing
- `ARCHIVE_MODE`: `date`, `month`, or `flat`
- `FILE_PREFIX`: final file prefix, currently `screenshot-`

## Runtime Notes

- If `WATCH_MODE=fs` but `watchdog` is unavailable, the project now falls back to fast polling instead of failing startup.
- Clipboard ingestion works by:
  1. Watching the Windows clipboard sequence number
  2. Saving a new clipboard image into `CLIPBOARD_STAGE_DIR`
  3. Submitting the staged file to the normal processing pipeline
  4. Reusing the same rename, move, archive, and record-store logic as file-based screenshots
- Clipboard mode can ingest any newly copied image, not only screenshots. Keep that in mind when changing defaults.

## Fast Troubleshooting Checklist

1. Read `.env` and confirm the right source/target paths.
2. Check `logs/app.log` for startup, watcher mode, and recent candidate detection.
3. Check `logs/launcher.log` if the background process may not have started.
4. Verify whether a new screenshot produced a real file in `SOURCE_DIRS`.
5. If no file appeared, treat it as a clipboard path issue and check `ENABLE_CLIPBOARD_WATCHER`.
6. If `WATCH_MODE=fs`, confirm whether it actually used file system events or fell back to polling.
