---
name: wechat-desktop-md-export
description: Extract Windows desktop WeChat 4.x database keys, decrypt `xwechat_files/<account>/db_storage`, and export conversations to Markdown. Use when the user wants to preserve, inspect, refresh, or analyze desktop WeChat chats as local `.md` files or decrypted SQLite databases.
---

# WeChat Desktop MD Export

## Overview

Run a deterministic desktop-only workflow:

1. Find or start desktop WeChat.
2. Extract the WeChat 4.x `Data Key`.
3. Decrypt `db_storage` into plain SQLite.
4. Export all conversations to Markdown.

This skill is for **Windows desktop WeChat 4.x**. It does **not** handle mobile-only extraction.

## When To Use

- Convert desktop WeChat chats into local Markdown for archive or AI reading.
- Refresh an existing export after new messages arrive.
- Produce a decrypted `db_storage` snapshot for deeper analysis.
- Verify whether a given `xwechat_files` account directory is readable and exportable.

## Workflow

### 1. Pick the Source

Prefer an existing active WeChat data directory such as:

- `D:\...\xwechat_files\wxid_...`
- A path that contains `db_storage\message\message_0.db`

If the user does not provide a path, run the orchestrator with auto-detection first.

### 2. Run the Orchestrator

Use:

```powershell
python scripts/run_export.py --output-root "D:\tmp_wechat_export"
```

Common flags:

- `--wx-dir <path>`: use a specific WeChat account directory
- `--weixin-exe <path>`: start or attach to a specific desktop WeChat executable
- `--key <hex>`: skip live key extraction and use a known `Data Key`
- `--skip-export`: decrypt only
- `--skip-decrypt`: export from an already decrypted `db_storage`

### 3. Expected Outputs

The orchestrator writes:

- `output-root\meta\key.txt`
- `output-root\decrypted\db_storage\...`
- `output-root\markdown\聊天记录\...`

Treat `meta\key.txt` as sensitive.

## Failure Handling

### No Key Captured

If key extraction times out:

- ensure the user is logged into desktop WeChat
- ask them to open any chat, search once, or trigger a small DB read
- retry the key extraction step

### Media Lookup Errors During Export

The exporter intentionally degrades to **text-first Markdown** if media/hardlink schema lookups do not match the current database shape. Do not fail the whole export just because image or audio paths are unavailable.

### Missing Dependencies

If the script reports missing Python packages, install:

```powershell
python -m pip install --user psutil pycryptodome
```

For the exporter dependency:

```powershell
python -m pip install --user -r <WeChatMsg repo>\requirements.txt
python -m pip install --user python-docx
```

## Bundled Resources

### scripts/run_export.py

End-to-end orchestrator for:

- key extraction
- db decryption
- Markdown export

### references/workflow.md

Detailed operational notes, assumptions, and verification checkpoints.
