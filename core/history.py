# -*- coding: utf-8 -*-
"""Persistent chat history storage for Erza (JSON file in QGIS profile)."""

import json
import os
import time
import uuid
from typing import Dict, List, Optional

MAX_CONVERSATIONS = 100


def _history_path() -> str:
    base = ""
    try:
        from qgis.core import QgsApplication

        base = QgsApplication.qgisSettingsDirPath()
    except Exception:
        base = ""
    if not base:
        base = os.path.join(os.path.expanduser("~"), ".oc_asisten")
    os.makedirs(base, exist_ok=True)
    return os.path.join(base, "oc_asisten_history.json")


def _load_all() -> List[dict]:
    path = _history_path()
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, list) else []
    except Exception:
        return []


def _save_all(items: List[dict]) -> None:
    path = _history_path()
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(items[:MAX_CONVERSATIONS], fh, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


def new_conversation_id() -> str:
    return uuid.uuid4().hex


def make_title(messages: List[Dict[str, str]]) -> str:
    for m in messages:
        if m.get("speaker") in ("Saya", "Me") and m.get("text", "").strip():
            first = m["text"].strip().splitlines()[0]
            return first[:60] + ("..." if len(first) > 60 else "")
    return "New conversation"


def list_conversations() -> List[dict]:
    items = _load_all()
    items.sort(key=lambda c: c.get("updated", 0), reverse=True)
    return items


def get_conversation(conv_id: str) -> Optional[dict]:
    for c in _load_all():
        if c.get("id") == conv_id:
            return c
    return None


def save_conversation(conv_id: str, messages: List[Dict[str, str]]) -> None:
    if not any(m.get("speaker") in ("Saya", "Me") for m in messages):
        return
    items = [c for c in _load_all() if c.get("id") != conv_id]
    existing_created = time.time()
    for c in _load_all():
        if c.get("id") == conv_id:
            existing_created = c.get("created", existing_created)
    items.insert(
        0,
        {
            "id": conv_id,
            "title": make_title(messages),
            "created": existing_created,
            "updated": time.time(),
            "messages": messages,
        },
    )
    _save_all(items)


def delete_conversation(conv_id: str) -> None:
    _save_all([c for c in _load_all() if c.get("id") != conv_id])


def clear_all() -> None:
    _save_all([])
