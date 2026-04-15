# Workflow Reference

## Verified Device and App Context

- Verified phone family: vivo / iQOO
- Verified package: `com.android.notes`
- Verified launcher activity: `com.android.notes/.Notes`
- Verified remote export directory: `/sdcard/Download/Notes/Export`

This workflow was validated on the user's current phone setup and workspace on April 13, 2026.

## Validated Batch UI Path

The stable in-app path is:

1. Open the Notes app.
2. Switch to the bottom `笔记` tab if needed.
3. Long-press the first visible note to enter multi-select mode.
4. Tap `全选`.
5. Tap bottom `更多`.
6. Tap `导出`.
7. Tap `导出为纯文本`.

This path is preferred over opening notes one by one.

## Why Batch Export Wins

- It captures many notes in one run.
- It avoids the unstable per-note view-mode and document-tab transitions.
- It preserves the Notes app's own export timestamps.
- It keeps encrypted notes out of scope instead of pretending to decrypt them.

## Caveats

- The automated tap path assumes the current validated device profile and portrait layout.
- The export may leave the app on the `文档` tab or in multi-select mode. The automation should relaunch or retarget the `笔记` tab before the next batch run.
- Some exported timestamps are explicit, like `2025.07.01 22:11`. Others omit the year, like `03.13 14:47`.
- Notes without explicit years should be bucketed into the export year unless a better source of truth is available.

## Out-of-Scope

- Decrypting encrypted notes
- Semantic interpretation inside the exporter itself
- Writing directly into canonical personal-engine memory without a later analysis pass
