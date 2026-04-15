#!/usr/bin/env python3
"""Persist archived content into Feishu Bitable and upload the source markdown file."""

from __future__ import annotations

import argparse
import json
import mimetypes
import os
from pathlib import Path
import secrets
from typing import Any
import urllib.error
import urllib.request

from collector_common import CollectedItem, print_json

FEISHU_API_BASE = "https://open.feishu.cn/open-apis"
DEFAULT_APP_TOKEN = os.environ.get("FEISHU_BITABLE_APP_TOKEN", "")
DEFAULT_TABLE_ID = os.environ.get("FEISHU_BITABLE_TABLE_ID", "")
REQUIRED_FIELD_NAMES = {"标题", "来源", "分类", "原文链接", "摘要内容", "原文文件"}


class FeishuConfigError(RuntimeError):
    """Raised when required Feishu configuration is missing."""


def get_user_access_token() -> str:
    token = os.environ.get("FEISHU_USER_ACCESS_TOKEN", "").strip()
    if not token:
        raise FeishuConfigError("Missing FEISHU_USER_ACCESS_TOKEN. Run bootstrap_windows.ps1 or set the env var first.")
    return token


def ensure_bitable_config(app_token: str, table_id: str) -> tuple[str, str]:
    app_token = (app_token or DEFAULT_APP_TOKEN).strip()
    table_id = (table_id or DEFAULT_TABLE_ID).strip()
    if not app_token or not table_id:
        raise FeishuConfigError(
            "Missing FEISHU_BITABLE_APP_TOKEN or FEISHU_BITABLE_TABLE_ID. "
            "Run bootstrap_windows.ps1 or set the env vars first."
        )
    return app_token, table_id


def feishu_json_request(method: str, path: str, token: str, body: dict[str, Any] | None = None) -> dict[str, Any]:
    url = f"{FEISHU_API_BASE}{path}"
    data = None if body is None else json.dumps(body).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json; charset=utf-8",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        error_payload = exc.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"Feishu API HTTP {exc.code}: {error_payload}") from exc

    if payload.get("code") != 0:
        raise RuntimeError(f"Feishu API error: {payload.get('msg', payload)}")
    return payload.get("data", {})


def build_multipart_body(fields: dict[str, str], file_field: str, file_path: Path) -> tuple[str, bytes]:
    boundary = f"----CodexBoundary{secrets.token_hex(12)}"
    file_bytes = file_path.read_bytes()
    file_type = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
    parts: list[bytes] = []

    for key, value in fields.items():
        parts.append(
            (
                f"--{boundary}\r\n"
                f'Content-Disposition: form-data; name="{key}"\r\n\r\n'
                f"{value}\r\n"
            ).encode("utf-8")
        )

    parts.append(
        (
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="{file_field}"; filename="{file_path.name}"\r\n'
            f"Content-Type: {file_type}\r\n\r\n"
        ).encode("utf-8")
        + file_bytes
        + b"\r\n"
    )
    parts.append(f"--{boundary}--\r\n".encode("utf-8"))
    return f"multipart/form-data; boundary={boundary}", b"".join(parts)


def upload_file_to_bitable(app_token: str, token: str, archive_path: Path) -> dict[str, Any]:
    content_type, payload = build_multipart_body(
        fields={
            "file_name": archive_path.name,
            "parent_type": "bitable_file",
            "parent_node": app_token,
            "size": str(archive_path.stat().st_size),
        },
        file_field="file",
        file_path=archive_path,
    )
    request = urllib.request.Request(
        f"{FEISHU_API_BASE}/drive/v1/files/upload_all",
        data=payload,
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": content_type,
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        error_payload = exc.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"Feishu upload failed with HTTP {exc.code}: {error_payload}") from exc

    if data.get("code") != 0:
        raise RuntimeError(f"Feishu upload failed: {data.get('msg', data)}")
    return data.get("data", {})


def build_download_url(file_token: str) -> str:
    return f"{FEISHU_API_BASE}/drive/v1/medias/{file_token}/download"


def build_bitable_fields(item: CollectedItem, file_token: str, archive_name: str) -> dict[str, Any]:
    category = str(item.metadata.get("category") or "技术教程")
    return {
        "标题": item.title,
        "来源": item.source,
        "分类": category,
        "原文链接": item.original_url,
        "摘要内容": item.summary,
        "原文文件": build_download_url(file_token),
    }


def create_bitable_record(app_token: str, table_id: str, token: str, fields: dict[str, Any]) -> dict[str, Any]:
    return feishu_json_request(
        "POST",
        f"/bitable/v1/apps/{app_token}/tables/{table_id}/records",
        token,
        body={"fields": fields},
    )


def get_bitable_fields(app_token: str, table_id: str, token: str) -> list[dict[str, Any]]:
    data = feishu_json_request("GET", f"/bitable/v1/apps/{app_token}/tables/{table_id}/fields", token)
    return list(data.get("items") or [])


def validate_bitable_config(app_token: str = "", table_id: str = "", token: str = "") -> dict[str, Any]:
    token = token or get_user_access_token()
    app_token, table_id = ensure_bitable_config(app_token, table_id)
    fields = get_bitable_fields(app_token, table_id, token)
    field_names = {str(field.get("field_name", "")) for field in fields}
    missing = sorted(REQUIRED_FIELD_NAMES - field_names)
    return {
        "success": not missing,
        "app_token": app_token,
        "table_id": table_id,
        "required_fields": sorted(REQUIRED_FIELD_NAMES),
        "field_names": sorted(name for name in field_names if name),
        "missing_fields": missing,
        "message": "Bitable field validation passed." if not missing else "Bitable is missing required fields.",
    }


def persist_item_and_archive(
    item: CollectedItem,
    archive_path: Path,
    *,
    app_token: str = "",
    table_id: str = "",
    token: str = "",
) -> dict[str, Any]:
    token = token or get_user_access_token()
    app_token, table_id = ensure_bitable_config(app_token, table_id)
    upload_data = upload_file_to_bitable(app_token, token, archive_path)
    file_token = upload_data.get("file_token", "")
    if not file_token:
        raise RuntimeError(f"Upload succeeded but no file_token returned: {upload_data}")

    fields = build_bitable_fields(item, file_token=file_token, archive_name=archive_path.name)
    record_data = create_bitable_record(app_token, table_id, token, fields)
    return {
        "record_id": (record_data.get("record") or {}).get("record_id", ""),
        "file_token": file_token,
        "file_download_url": build_download_url(file_token),
        "archive_name": archive_path.name,
        "fields": fields,
    }


def parse_item(value: str) -> CollectedItem:
    path = Path(value)
    payload = json.loads(path.read_text(encoding="utf-8")) if path.exists() else json.loads(value)
    return CollectedItem.from_dict(payload)


def main() -> None:
    parser = argparse.ArgumentParser(description="Upload an archived markdown file and create a Feishu Bitable record.")
    parser.add_argument("--item", help="CollectedItem JSON string or path to a JSON file.")
    parser.add_argument("--archive-file", help="Path to the local markdown archive.")
    parser.add_argument("--app-token", default=DEFAULT_APP_TOKEN, help="Feishu Bitable app token.")
    parser.add_argument("--table-id", default=DEFAULT_TABLE_ID, help="Feishu Bitable table id.")
    parser.add_argument("--token", default="", help="Feishu user access token. Defaults to FEISHU_USER_ACCESS_TOKEN.")
    parser.add_argument("--validate-config", action="store_true", help="Validate that the configured Bitable has the required fields.")
    args = parser.parse_args()

    try:
        if args.validate_config:
            print_json(validate_bitable_config(args.app_token, args.table_id, args.token))
            return

        if not args.item or not args.archive_file:
            parser.error("--item and --archive-file are required unless --validate-config is used")

        item = parse_item(args.item)
        archive_path = Path(args.archive_file)
        if not archive_path.exists():
            raise SystemExit(f"Archive file does not exist: {archive_path}")

        result = persist_item_and_archive(
            item,
            archive_path,
            app_token=args.app_token,
            table_id=args.table_id,
            token=args.token,
        )
        print_json({"success": True, **result})
    except FeishuConfigError as exc:
        print_json({"success": False, "error": str(exc)})
        raise SystemExit(1)
    except RuntimeError as exc:
        print_json({"success": False, "error": str(exc)})
        raise SystemExit(1)


if __name__ == "__main__":
    main()
