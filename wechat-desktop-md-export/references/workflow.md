# Desktop Workflow Notes

## Scope

This workflow is intentionally limited to:

- Windows desktop WeChat 4.x
- local `xwechat_files/<account>/db_storage`
- local Markdown export

It is not the mobile extraction workflow.

## Preconditions

- Desktop WeChat is installed.
- The user has logged in at least once and the target account directory exists.
- Python is available.
- `psutil` and `pycryptodome` are installed.
- `git` is available if the script needs to clone `WeChatMsg`.

## Output Layout

Given `--output-root D:\tmp_wechat_export`, expect:

- `D:\tmp_wechat_export\meta\key.txt`
- `D:\tmp_wechat_export\meta\export_result.json`
- `D:\tmp_wechat_export\decrypted\db_storage\...`
- `D:\tmp_wechat_export\markdown\聊天记录\...`

## Verification

Verify all three layers:

1. `meta\key.txt` exists and contains a 64-char hex string.
2. `decrypted\db_storage\message\message_0.db` opens as plain SQLite.
3. `markdown\聊天记录\...` contains per-conversation `.md` files.

## Known Caveats

- Key extraction hooks a live WeChat process. If it times out, the user usually needs to interact with WeChat once.
- Some current v4 database shapes do not expose media via the same hardlink tables expected by `WeChatMsg`. The bundled workflow treats this as non-fatal and still exports text-first Markdown.
- The decrypted database and exported chats are sensitive local artifacts. Do not echo the key in normal user-facing replies unless the user explicitly asks for it.
