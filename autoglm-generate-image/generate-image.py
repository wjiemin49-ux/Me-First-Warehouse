#!/usr/bin/env python3
"""Generate an image through the AutoGLM generate-image skill."""

import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

APP_ID = os.environ.get("AUTOGLM_APP_ID", "").strip()
APP_KEY = os.environ.get("AUTOGLM_APP_KEY", "").strip()
URL = "https://autoglm-api.zhipuai.cn/agentdr/v1/assistant/skills/generate-image"
TOKEN_URL = os.environ.get("AUTOGLM_TOKEN_URL", "http://127.0.0.1:53699/get_token").strip()


def validate_runtime_config() -> None:
    if not APP_ID or not APP_KEY:
        print("ERROR: set AUTOGLM_APP_ID and AUTOGLM_APP_KEY before running this script.")
        sys.exit(1)

    parsed = urllib.parse.urlparse(TOKEN_URL)
    if parsed.scheme != "http" or parsed.hostname not in {"127.0.0.1", "localhost"}:
        print("ERROR: AUTOGLM_TOKEN_URL must point to a local http token service.")
        sys.exit(1)


def generate_sign(app_id: str, timestamp: int, app_key: str) -> str:
    raw = f"{app_id}&{timestamp}&{app_key}"
    return hashlib.md5(raw.encode("utf-8")).hexdigest()


def get_token() -> str:
    validate_runtime_config()
    try:
        with urllib.request.urlopen(TOKEN_URL, timeout=5) as resp:
            token = resp.read().decode("utf-8").strip()
    except Exception as exc:
        print(f"ERROR: failed to read token from local service: {exc}")
        sys.exit(1)

    if not token:
        print("ERROR: local token service returned an empty token.")
        sys.exit(1)

    if not token.lower().startswith("bearer "):
        token = f"Bearer {token}"

    return token


def generate_image(text: str) -> dict:
    token = get_token()
    timestamp = int(time.time())
    sign = generate_sign(APP_ID, timestamp, APP_KEY)

    payload = json.dumps({"text": text}).encode("utf-8")
    req = urllib.request.Request(URL, data=payload, method="POST")
    req.add_header("Authorization", token)
    req.add_header("Content-Type", "application/json")
    req.add_header("X-Auth-Appid", APP_ID)
    req.add_header("X-Auth-TimeStamp", str(timestamp))
    req.add_header("X-Auth-Sign", sign)

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        print(f"HTTP {exc.code}: {exc.read().decode('utf-8', errors='ignore')}")
        sys.exit(1)
    except urllib.error.URLError as exc:
        print(f"ERROR: request failed: {exc.reason}")
        sys.exit(1)


def main() -> None:
    if len(sys.argv) < 2 or not sys.argv[1].strip():
        print('Usage: python generate-image.py "image description"')
        sys.exit(1)

    response = generate_image(sys.argv[1].strip())
    print(json.dumps(response, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
