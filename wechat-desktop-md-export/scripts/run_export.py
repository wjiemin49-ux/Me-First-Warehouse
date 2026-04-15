import argparse
import ctypes
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request
import zipfile
from pathlib import Path


def configure_stdio():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
        sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")
    except Exception:
        pass


def require_module(name, install_hint):
    try:
        return __import__(name)
    except Exception as exc:
        raise SystemExit(f"Missing Python module '{name}'. Install with: {install_hint}\n{exc}")


def local_appdata_root():
    return Path(os.getenv("LOCALAPPDATA", str(Path.home() / "AppData" / "Local")))


def skill_cache_root():
    return local_appdata_root() / "wechat-desktop-md-export"


def guess_weixin_exe():
    candidates = [
        Path(r"D:\Weixin\Weixin.exe"),
        Path(r"C:\Program Files\Tencent\Weixin\Weixin.exe"),
        Path(r"C:\Program Files\Tencent\WeChat\WeChat.exe"),
        Path(r"C:\Program Files (x86)\Tencent\Weixin\Weixin.exe"),
        Path(r"C:\Program Files (x86)\Tencent\WeChat\WeChat.exe"),
    ]
    for path in candidates:
        if path.exists():
            return path
    return None


def find_root_weixin_process(weixin_exe=None):
    psutil = require_module("psutil", "python -m pip install --user psutil")
    matches = []
    want = str(weixin_exe).lower() if weixin_exe else None
    for proc in psutil.process_iter(["pid", "name", "exe", "ppid", "memory_info"]):
        try:
            name = (proc.info["name"] or "").lower()
            exe = (proc.info["exe"] or "").lower()
            if name != "weixin.exe":
                continue
            if want and exe != want:
                continue
            parent_name = ""
            try:
                parent_name = proc.parent().name().lower()
            except Exception:
                pass
            if parent_name == "weixin.exe":
                continue
            rss = getattr(proc.info["memory_info"], "rss", 0)
            matches.append((rss, proc.info["pid"], exe))
        except Exception:
            continue
    matches.sort(reverse=True)
    return matches[0][1] if matches else None


def start_weixin(exe_path):
    proc = subprocess.Popen([str(exe_path)])
    time.sleep(1.2)
    pid = find_root_weixin_process(exe_path)
    return pid or proc.pid


def stop_wechat_processes():
    subprocess.run(
        [
            "powershell",
            "-NoProfile",
            "-Command",
            "Get-Process Weixin,WeChatAppEx -ErrorAction SilentlyContinue | Stop-Process -Force",
        ],
        check=False,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    time.sleep(1.5)


def find_wechat_files_root():
    psutil = require_module("psutil", "python -m pip install --user psutil")
    for proc in psutil.process_iter(["name", "cmdline"]):
        try:
            if (proc.info["name"] or "").lower() != "wechatappex.exe":
                continue
            cmdline = " ".join(proc.info.get("cmdline") or [])
            m = re.search(r'--wechat-files-path="([^"]+)"', cmdline)
            if m:
                root = Path(m.group(1))
                if root.exists():
                    return root
        except Exception:
            continue
    return None


def detect_account_dir(wechat_files_root):
    candidates = []
    for child in wechat_files_root.iterdir():
        if not child.is_dir():
            continue
        name = child.name.lower()
        if name in {"backup", "all_users", "login"}:
            continue
        if not name.startswith("wxid_"):
            continue
        msg_db = child / "db_storage" / "message" / "message_0.db"
        if msg_db.exists():
            candidates.append((msg_db.stat().st_mtime, child))
    if not candidates:
        return None
    candidates.sort(reverse=True)
    return candidates[0][1]


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "codex-wechat-export/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def download_file(url, dst):
    req = urllib.request.Request(url, headers={"User-Agent": "codex-wechat-export/1.0"})
    with urllib.request.urlopen(req, timeout=120) as resp, open(dst, "wb") as fh:
        shutil.copyfileobj(resp, fh)


def ensure_wx_key_dll(cache_root):
    dll_path = cache_root / "wx_key" / "wx_key.dll"
    if dll_path.exists():
        return dll_path

    cache_root.mkdir(parents=True, exist_ok=True)
    release = fetch_json("https://api.github.com/repos/ycccccccy/wx_key/releases/latest")
    asset_url = None
    for asset in release.get("assets", []):
        name = asset.get("name", "").lower()
        if "windows" in name and name.endswith(".zip"):
            asset_url = asset.get("browser_download_url")
            break
    if not asset_url:
        raise SystemExit("Could not find a Windows release asset for wx_key.")

    zip_path = cache_root / "wx_key_release.zip"
    download_file(asset_url, zip_path)
    extract_root = cache_root / "wx_key_extract"
    if extract_root.exists():
        shutil.rmtree(extract_root)
    extract_root.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path) as zf:
        zf.extractall(extract_root)

    found = list(extract_root.rglob("wx_key.dll"))
    if not found:
        raise SystemExit("Downloaded wx_key release but could not locate wx_key.dll.")

    dll_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(found[0], dll_path)
    return dll_path


def extract_key_from_process(pid, dll_path, timeout_sec=90):
    dll = ctypes.CDLL(str(dll_path))
    dll.InitializeHook.argtypes = [ctypes.c_uint32]
    dll.InitializeHook.restype = ctypes.c_bool
    dll.PollKeyData.argtypes = [ctypes.c_char_p, ctypes.c_int]
    dll.PollKeyData.restype = ctypes.c_bool
    dll.GetStatusMessage.argtypes = [ctypes.c_char_p, ctypes.c_int, ctypes.POINTER(ctypes.c_int)]
    dll.GetStatusMessage.restype = ctypes.c_bool
    dll.CleanupHook.argtypes = []
    dll.CleanupHook.restype = ctypes.c_bool
    dll.GetLastErrorMsg.argtypes = []
    dll.GetLastErrorMsg.restype = ctypes.c_char_p

    ok = dll.InitializeHook(pid)
    print(f"InitializeHook={ok} pid={pid}")
    if not ok:
        print(dll.GetLastErrorMsg())
        return None

    key_buf = ctypes.create_string_buffer(128)
    status_buf = ctypes.create_string_buffer(2048)
    level = ctypes.c_int()
    found_key = None
    try:
        end = time.time() + timeout_sec
        while time.time() < end:
            while dll.GetStatusMessage(status_buf, ctypes.sizeof(status_buf), ctypes.byref(level)):
                try:
                    msg = status_buf.value.decode("utf-8", errors="replace")
                except Exception:
                    msg = repr(status_buf.value)
                print(f"LOG[{level.value}] {msg}")
            if dll.PollKeyData(key_buf, ctypes.sizeof(key_buf)):
                found_key = key_buf.value.decode("ascii", errors="replace").strip()
                break
            time.sleep(0.15)
    finally:
        dll.CleanupHook()
    return found_key


def extract_username_from_dir(wx_dir):
    m = re.match(r"^(wxid_[^_]+)", wx_dir.name)
    if m:
        return m.group(1)
    return wx_dir.name


def write_info_json(dst_db_root, wx_dir):
    info = {
        "username": extract_username_from_dir(wx_dir),
        "nickname": extract_username_from_dir(wx_dir),
        "wx_dir": str(wx_dir),
        "xor_key": 0,
    }
    with open(dst_db_root / "info.json", "w", encoding="utf-8") as fh:
        json.dump(info, fh, ensure_ascii=False, indent=2)


def decrypt_db_file_v4(pkey, in_db_path, out_db_path):
    from Crypto.Cipher import AES
    from Crypto.Protocol.KDF import PBKDF2
    from Crypto.Hash import SHA512
    import hmac
    import struct

    IV_SIZE = 16
    HMAC_SHA512_SIZE = 64
    KEY_SIZE = 32
    AES_BLOCK_SIZE = 16
    ROUND_COUNT = 256000
    PAGE_SIZE = 4096
    SALT_SIZE = 16
    SQLITE_HEADER = b"SQLite format 3"

    with open(in_db_path, "rb") as f_in, open(out_db_path, "wb") as f_out:
        salt = f_in.read(SALT_SIZE)
        if not salt:
            return False
        mac_salt = bytes(x ^ 0x3A for x in salt)
        passphrase = bytes.fromhex(pkey)
        key = PBKDF2(passphrase, salt, dkLen=KEY_SIZE, count=ROUND_COUNT, hmac_hash_module=SHA512)
        mac_key = PBKDF2(key, mac_salt, dkLen=KEY_SIZE, count=2, hmac_hash_module=SHA512)
        f_out.write(SQLITE_HEADER)
        f_out.write(b"\x00")
        reserve = IV_SIZE + HMAC_SHA512_SIZE
        reserve = ((reserve + AES_BLOCK_SIZE - 1) // AES_BLOCK_SIZE) * AES_BLOCK_SIZE
        cur_page = 0
        while True:
            if cur_page == 0:
                page = f_in.read(PAGE_SIZE - SALT_SIZE)
                if not page:
                    break
                page = salt + page
            else:
                page = f_in.read(PAGE_SIZE)
            if not page:
                break
            offset = SALT_SIZE if cur_page == 0 else 0
            end = len(page)
            if all(x == 0 for x in page):
                f_out.write(page)
                break
            mac = hmac.new(mac_key, page[offset : end - reserve + IV_SIZE], SHA512)
            mac.update(struct.pack("<I", cur_page + 1))
            hash_mac = mac.digest()
            hash_mac_start_offset = end - reserve + IV_SIZE
            if hash_mac != page[hash_mac_start_offset : hash_mac_start_offset + len(hash_mac)]:
                raise ValueError(f"HMAC verification failed for {in_db_path}")
            iv = page[end - reserve : end - reserve + IV_SIZE]
            cipher = AES.new(key, AES.MODE_CBC, iv)
            decrypted_data = cipher.decrypt(page[offset : end - reserve])
            f_out.write(decrypted_data)
            f_out.write(page[end - reserve : end])
            cur_page += 1
    return True


def decrypt_db_tree(key_hex, wx_dir, output_root):
    src_db_root = wx_dir / "db_storage"
    dst_db_root = output_root / "decrypted" / "db_storage"
    for root, _, files in os.walk(src_db_root):
        for file in files:
            if not file.endswith(".db"):
                continue
            src = Path(root) / file
            rel = src.parent.relative_to(src_db_root)
            dst_dir = dst_db_root / rel
            dst_dir.mkdir(parents=True, exist_ok=True)
            dst = dst_dir / file
            print(f"DECRYPT {src} -> {dst}")
            decrypt_db_file_v4(key_hex, src, dst)
    write_info_json(dst_db_root, wx_dir)
    return dst_db_root


def ensure_wechatmsg_repo(cache_root):
    repo_root = cache_root / "deps" / "WeChatMsg"
    if repo_root.exists():
        return repo_root
    repo_root.parent.mkdir(parents=True, exist_ok=True)
    subprocess.check_call(
        ["git", "clone", "--depth", "1", "https://github.com/hkhere/WeChatMsg.git", str(repo_root)]
    )
    return repo_root


def maybe_bootstrap_wechatmsg_deps(repo_root, bootstrap):
    try:
        sys.path.insert(0, str(repo_root))
        import wxManager  # noqa: F401
        import exporter  # noqa: F401
        return
    except Exception as exc:
        if not bootstrap:
            raise SystemExit(
                "WeChatMsg dependencies are missing. Rerun with --bootstrap-deps "
                f"or install manually from {repo_root / 'requirements.txt'}.\n{exc}"
            )
    subprocess.check_call([sys.executable, "-m", "pip", "install", "--user", "-r", str(repo_root / "requirements.txt")])
    subprocess.check_call([sys.executable, "-m", "pip", "install", "--user", "python-docx"])


def export_markdown_batch(repo_root, db_dir, output_root):
    sys.path.insert(0, str(repo_root))
    from wxManager import DatabaseConnection
    from wxManager.manager_v4 import DataBaseV4
    from exporter.exporter_markdown import MarkdownExporter
    from exporter.config import FileType

    # Degrade gracefully on media lookup mismatches.
    DataBaseV4.get_image = lambda self, *a, **k: ""
    DataBaseV4.get_video = lambda self, *a, **k: ""
    DataBaseV4.get_file = lambda self, *a, **k: ""
    DataBaseV4.get_audio = lambda self, *a, **k: ""
    DataBaseV4.get_audio_path = lambda self, *a, **k: ""
    DataBaseV4.get_audio_text = lambda self, *a, **k: ""
    DataBaseV4.get_media_buffer = lambda self, *a, **k: b""
    DataBaseV4.get_emoji_url = lambda self, *a, **k: ""

    conn = DatabaseConnection(str(db_dir), 4)
    db = conn.get_interface()
    if not db:
        raise SystemExit(f"Failed to initialize WeChatMsg database from {db_dir}")

    sessions = db.get_session() or []
    markdown_root = output_root / "markdown"
    exported = 0
    skipped = 0
    failed = 0
    for idx, session in enumerate(sessions, start=1):
        username = session[0]
        contact = db.get_contact_by_username(username)
        target_dir = markdown_root / "聊天记录" / f"{contact.remark}({contact.wxid})"
        target_file = target_dir / f"{contact.remark}.md"
        if target_file.exists():
            skipped += 1
            continue
        print(f"EXPORT [{idx}/{len(sessions)}] {contact.remark} {contact.wxid}")
        try:
            exporter = MarkdownExporter(
                db,
                contact,
                output_dir=str(markdown_root),
                type_=FileType.MARKDOWN,
                message_types=None,
                time_range=["2020-01-01 00:00:00", "2035-12-31 23:59:59"],
                group_members=None,
            )
            exporter.start()
            exported += 1
        except Exception as exc:
            failed += 1
            print(f"FAILED {contact.wxid}: {exc!r}")
    return {"exported": exported, "skipped": skipped, "failed": failed, "session_count": len(sessions)}


def main():
    configure_stdio()
    parser = argparse.ArgumentParser()
    parser.add_argument("--wx-dir", help="Specific WeChat account directory containing db_storage")
    parser.add_argument("--weixin-exe", help="Path to Weixin.exe")
    parser.add_argument("--output-root", required=True)
    parser.add_argument("--key", help="Known WeChat 4.x Data Key in hex")
    parser.add_argument("--skip-decrypt", action="store_true")
    parser.add_argument("--skip-export", action="store_true")
    parser.add_argument("--bootstrap-deps", action="store_true")
    args = parser.parse_args()

    cache_root = skill_cache_root()
    output_root = Path(args.output_root).resolve()
    output_root.mkdir(parents=True, exist_ok=True)
    meta_root = output_root / "meta"
    meta_root.mkdir(parents=True, exist_ok=True)

    wx_dir = Path(args.wx_dir).resolve() if args.wx_dir else None
    if not wx_dir:
        root = find_wechat_files_root()
        if not root:
            raise SystemExit("Could not auto-detect the xwechat_files root. Pass --wx-dir explicitly.")
        wx_dir = detect_account_dir(root)
        if not wx_dir:
            raise SystemExit(f"Found xwechat_files root at {root} but could not locate an account directory.")
    print(f"wx_dir={wx_dir}")

    key_hex = args.key
    if not key_hex:
        weixin_exe = Path(args.weixin_exe).resolve() if args.weixin_exe else guess_weixin_exe()
        if not weixin_exe or not weixin_exe.exists():
            raise SystemExit("Could not find Weixin.exe. Pass --weixin-exe explicitly.")
        pid = find_root_weixin_process(weixin_exe)
        if not pid:
            pid = start_weixin(weixin_exe)
            time.sleep(2.0)
            pid = find_root_weixin_process(weixin_exe) or pid
        dll_path = ensure_wx_key_dll(cache_root)
        key_hex = extract_key_from_process(pid, dll_path)
        if not key_hex:
            raise SystemExit(
                "Key extraction did not capture a Data Key. Open any chat/search in desktop WeChat and rerun."
            )
        with open(meta_root / "key.txt", "w", encoding="utf-8") as fh:
            fh.write(key_hex + "\n")
        print(f"key saved to {meta_root / 'key.txt'}")

    stop_wechat_processes()

    decrypted_db_root = output_root / "decrypted" / "db_storage"
    if not args.skip_decrypt:
        decrypted_db_root = decrypt_db_tree(key_hex, wx_dir, output_root)
    if args.skip_export:
        print("skip-export requested")
        return

    repo_root = ensure_wechatmsg_repo(cache_root)
    maybe_bootstrap_wechatmsg_deps(repo_root, args.bootstrap_deps)
    result = export_markdown_batch(repo_root, decrypted_db_root, output_root)
    with open(meta_root / "export_result.json", "w", encoding="utf-8") as fh:
        json.dump(result, fh, ensure_ascii=False, indent=2)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
