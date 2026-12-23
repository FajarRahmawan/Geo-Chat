# -*- coding: utf-8 -*-
"""Client adapters for OpenCode (HTTP Server / CLI) and 9Router API."""

import base64
import json
import logging
import mimetypes
import os
import re
import shutil
import subprocess  # nosec B404
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

LOGGER = logging.getLogger("OCAsisten.Client")


MODE_OPENCODE_SERVER = "opencode_server"
MODE_OPENCODE_CLI = "opencode_cli"
MODE_ROUTER9_DIRECT = "router9_direct"
MODE_GEMINI_DIRECT = "gemini_direct"


@dataclass
class ClientConfig:
    """Configuration for connecting to OpenCode, 9Router, and Gemini."""

    mode: str = MODE_OPENCODE_SERVER
    opencode_url: str = "http://127.0.0.1:4096"
    opencode_username: str = "opencode"
    opencode_password: str = ""
    opencode_cli_path: str = "opencode"
    router9_url: str = "http://localhost:20128/v1"
    router9_api_key: str = ""
    gemini_api_key: str = ""
    model: str = ""
    timeout: int = 180


@dataclass
class ChatResult:
    """Result returned from an AI backend request."""

    ok: bool
    text: str = ""
    error: str = ""
    raw: Optional[dict] = None


def _normalize_base_url(url: str) -> str:
    return (url or "").strip().rstrip("/")


def _normalize_v1_url(url: str) -> str:
    base = _normalize_base_url(url)
    if not base:
        return ""
    if base.endswith("/v1"):
        return base
    return f"{base}/v1"


def _split_model_id(model_str: str) -> Tuple[Optional[str], Optional[str]]:
    """Split 'providerID/modelID' into (providerID, modelID).

    For 9Router models in OpenCode, users may pass e.g.
    'router9/kr/claude-sonnet-4.5' -> ('router9', 'kr/claude-sonnet-4.5').
    """
    cleaned = (model_str or "").strip()
    if not cleaned:
        return None, None
    if "/" in cleaned:
        provider_id, model_id = cleaned.split("/", 1)
        return provider_id.strip(), model_id.strip()
    return None, cleaned


def resolve_opencode_executable(
    configured_path: str = "opencode",
) -> Optional[str]:
    """Locate native opencode.exe (avoiding .cmd truncation on Windows)."""
    candidate = (configured_path or "opencode").strip()

    if os.name == "nt":
        appdata = os.environ.get("APPDATA", "")
        localappdata = os.environ.get("LOCALAPPDATA", "")
        userprofile = os.environ.get("USERPROFILE", "")
        native_candidates = [
            os.path.join(
                appdata, "npm", "node_modules",
                "opencode-ai", "bin", "opencode.exe",
            ),
            os.path.join(userprofile, ".opencode", "bin", "opencode.exe"),
            os.path.join(userprofile, ".bun", "bin", "opencode.exe"),
            os.path.join(
                localappdata, "Programs", "opencode", "opencode.exe"
            ),
        ]
        default_names = ("opencode", "opencode.cmd", "opencode.ps1")
        if candidate.lower() in default_names:
            for path in native_candidates:
                if path and os.path.exists(path):
                    return path

    if os.path.isabs(candidate) and os.path.exists(candidate):
        if os.name == "nt" and candidate.lower().endswith((".cmd", ".ps1")):
            native_sibling = os.path.join(
                os.path.dirname(candidate),
                "node_modules",
                "opencode-ai",
                "bin",
                "opencode.exe",
            )
            if os.path.exists(native_sibling):
                return native_sibling
        return candidate

    found = shutil.which(candidate)
    if found:
        if os.name == "nt" and found.lower().endswith((".cmd", ".ps1")):
            native_sibling = os.path.join(
                os.path.dirname(found),
                "node_modules",
                "opencode-ai",
                "bin",
                "opencode.exe",
            )
            if os.path.exists(native_sibling):
                return native_sibling
        return found

    if os.name == "nt":
        appdata = os.environ.get("APPDATA", "")
        fallbacks = [
            os.path.join(appdata, "npm", "opencode.cmd"),
            os.path.join(appdata, "npm", "opencode.ps1"),
        ]
        for path in fallbacks:
            if path and os.path.exists(path):
                return path
    return None


IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".webp", ".gif")
TEXT_EXTS = (
    ".txt", ".md", ".csv", ".tsv", ".json", ".geojson", ".py", ".xml", ".qml",
    ".sld", ".html", ".htm", ".log", ".yaml", ".yml", ".ini", ".sql", ".prj",
    ".wkt",
)
ATTACH_FILE_FILTER = (
    "Gambar & Dokumen (*.png *.jpg *.jpeg *.webp *.gif *.pdf *.docx *.txt "
    "*.md *.csv *.tsv *.json *.geojson *.py *.xml *.qml *.sld *.html *.log "
    "*.yaml *.yml *.sql *.prj *.wkt);;Semua File (*.*)"
)
MAX_ATTACH_BYTES = 15 * 1024 * 1024
MAX_TEXT_CHARS = 60000


def _extract_docx_text(path: str) -> str:
    with zipfile.ZipFile(path) as zf:
        xml = zf.read("word/document.xml").decode("utf-8", errors="replace")
    xml = re.sub(r"</w:p>", "\n", xml)
    xml = re.sub(r"<w:tab/>", "\t", xml)
    text = re.sub(r"<[^>]+>", "", xml)
    return (
        text.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
        .replace("&quot;", '"').replace("&apos;", "'")
    )


def _extract_pdf_text(path: str) -> str:
    try:
        from pypdf import PdfReader
    except Exception:
        try:
            from PyPDF2 import PdfReader
        except Exception:
            return ""
    try:
        reader = PdfReader(path)
        return "\n".join((p.extract_text() or "") for p in reader.pages)
    except Exception:
        return ""


def prepare_attachments(
    paths: Optional[List[str]], keep_pdf_binary: bool = False
) -> dict:
    """Classify attachments into binary files and inline text blocks."""
    result: dict = {"files": [], "text": "", "names": [], "notes": []}
    blocks: List[str] = []
    for path in paths or []:
        name = os.path.basename(path)
        result["names"].append(name)
        if not os.path.isfile(path):
            result["notes"].append(f"{name}: file tidak ditemukan")
            continue
        if os.path.getsize(path) > MAX_ATTACH_BYTES:
            result["notes"].append(f"{name}: lebih dari 15 MB, dilewati")
            continue
        ext = os.path.splitext(path)[1].lower()
        mime = mimetypes.guess_type(path)[0] or "application/octet-stream"
        try:
            if ext in IMAGE_EXTS:
                with open(path, "rb") as fh:
                    b64 = base64.b64encode(fh.read()).decode("ascii")
                    result["files"].append(
                        {"name": name, "mime": mime, "b64": b64, "path": path}
                    )
                continue
            if ext == ".pdf":
                if keep_pdf_binary:
                    with open(path, "rb") as fh:
                        b64 = base64.b64encode(fh.read()).decode("ascii")
                        result["files"].append(
                            {
                                "name": name,
                                "mime": "application/pdf",
                                "b64": b64,
                                "path": path,
                            }
                        )
                    continue
                text = _extract_pdf_text(path)
                if not text.strip():
                    result["notes"].append(
                        f"{name}: teks PDF tidak bisa dibaca "
                        "(pasang pypdf atau pakai mode Gemini)"
                    )
                    continue
            elif ext == ".docx":
                text = _extract_docx_text(path)
            elif ext in TEXT_EXTS:
                with open(path, "r", encoding="utf-8", errors="replace") as fh:
                    text = fh.read()
            else:
                result["notes"].append(f"{name}: tipe file tidak didukung")
                continue
        except Exception as exc:
            result["notes"].append(f"{name}: gagal dibaca ({exc})")
            continue
        if len(text) > MAX_TEXT_CHARS:
            text = text[:MAX_TEXT_CHARS] + "\n...[dipotong]"
        blocks.append(
            f"[Dokumen terlampir: {name}]\n{text}\n[Akhir dokumen: {name}]"
        )
    result["text"] = "\n\n".join(blocks)
    return result


class AssistantClient:
    """Unified client for OpenCode Server, OpenCode CLI, 9Router, Gemini."""

    def __init__(self, config: Optional[ClientConfig] = None):
        self.config = config or ClientConfig()
        self._opencode_session_id: Optional[str] = None
        self._history: List[Dict[str, str]] = []

    def update_config(self, config: ClientConfig) -> None:
        if config.opencode_url != self.config.opencode_url:
            self._opencode_session_id = None
        self.config = config

    def reset_session(self) -> None:
        self._opencode_session_id = None
        self._history.clear()

    def load_history(self, turns: List[Dict[str, str]]) -> None:
        self._opencode_session_id = None
        self._history = [dict(t) for t in turns]

    def _http_request(
        self,
        url: str,
        method: str = "GET",
        payload: Optional[dict] = None,
        headers: Optional[Dict[str, str]] = None,
        timeout: Optional[int] = None,
    ) -> Tuple[int, str]:
        if urllib.parse.urlparse(url).scheme not in ("http", "https"):
            raise RuntimeError(f"Skema URL tidak diizinkan: {url}")
        req_headers = {"Accept": "application/json"}
        if headers:
            req_headers.update(headers)

        data = None
        if payload is not None:
            req_headers["Content-Type"] = "application/json"
            data = json.dumps(payload).encode("utf-8")

        req = urllib.request.Request(
            url, data=data, headers=req_headers, method=method
        )
        try:
            req_timeout = timeout or self.config.timeout
            with urllib.request.urlopen(  # nosec B310
                req, timeout=req_timeout
            ) as resp:
                body = resp.read().decode("utf-8", errors="replace")
                return resp.status, body
        except urllib.error.HTTPError as err:
            err_body = err.read().decode("utf-8", errors="replace")
            detail = err_body or err.reason
            raise RuntimeError(f"HTTP {err.code}: {detail}") from err
        except urllib.error.URLError as err:
            raise RuntimeError(f"Koneksi gagal ({url}): {err.reason}") from err

    def _opencode_headers(self) -> Dict[str, str]:
        headers: Dict[str, str] = {}
        if self.config.opencode_password:
            user = self.config.opencode_username or "opencode"
            token = base64.b64encode(
                f"{user}:{self.config.opencode_password}".encode("utf-8")
            ).decode("ascii")
            headers["Authorization"] = f"Basic {token}"
        return headers

    def _router9_headers(self) -> Dict[str, str]:
        headers: Dict[str, str] = {}
        if self.config.router9_api_key:
            key = self.config.router9_api_key.strip()
            headers["Authorization"] = f"Bearer {key}"
        return headers

    def fetch_models(self) -> Tuple[List[str], List[str]]:
        """Discover models from 9Router and/or OpenCode server.

        Returns (models, warnings).
        """
        models: List[str] = []
        warnings: List[str] = []

        r9_v1 = _normalize_v1_url(self.config.router9_url)
        if r9_v1 and self.config.mode != MODE_GEMINI_DIRECT:
            try:
                _, body = self._http_request(
                    f"{r9_v1}/models",
                    method="GET",
                    headers=self._router9_headers(),
                    timeout=10,
                )
                data = json.loads(body)
                items = data.get("data", []) if isinstance(data, dict) else []
                oc_modes = (MODE_OPENCODE_SERVER, MODE_OPENCODE_CLI)
                for item in items:
                    mid = item.get("id") if isinstance(item, dict) else None
                    if mid:
                        if self.config.mode in oc_modes:
                            if not mid.startswith("9router/"):
                                models.append(f"9router/{mid}")
                            models.append(mid)
                        else:
                            models.append(mid)
            except Exception as exc:
                warnings.append(f"9Router ({r9_v1}/models): {exc}")

        if self.config.mode == MODE_OPENCODE_CLI:
            exe = resolve_opencode_executable(self.config.opencode_cli_path)
            if exe:
                try:
                    cmd = (
                        [
                            "powershell",
                            "-ExecutionPolicy",
                            "Bypass",
                            "-File",
                            exe,
                            "models",
                        ]
                        if exe.lower().endswith(".ps1")
                        else [exe, "models"]
                    )
                    has_no_win = (
                        os.name == "nt"
                        and hasattr(subprocess, "CREATE_NO_WINDOW")
                    )
                    creation_flags = (
                        subprocess.CREATE_NO_WINDOW if has_no_win else 0
                    )
                    proc = subprocess.run(  # nosec B603
                        cmd,
                        capture_output=True,
                        text=True,
                        encoding="utf-8",
                        errors="replace",
                        timeout=15,
                        creationflags=creation_flags,
                    )
                    if proc.returncode == 0:
                        cli_models = [
                            line.strip()
                            for line in (proc.stdout or "").splitlines()
                            if line.strip() and "/" in line
                        ]
                        models = cli_models + models
                except Exception as exc:
                    warnings.append(f"OpenCode CLI models: {exc}")

        if self.config.gemini_api_key.strip():
            g_key = self.config.gemini_api_key.strip()
            g_url = (
                "https://generativelanguage.googleapis.com/v1beta/models"
                f"?key={g_key}"
            )
            try:
                _, body = self._http_request(g_url, method="GET", timeout=10)
                data = json.loads(body)
                for item in data.get("models", []):
                    name = item.get("name", "")
                    methods = item.get("supportedGenerationMethods", [])
                    is_gen = "generateContent" in methods
                    if name.startswith("models/gemini") and is_gen:
                        short_name = name.replace("models/", "", 1)
                        models.append(short_name)
            except Exception as exc:
                warnings.append(f"Gemini API: {exc}")

        if self.config.mode == MODE_OPENCODE_SERVER:
            oc_base = _normalize_base_url(self.config.opencode_url)
            if oc_base:
                for path in ("/provider", "/config/providers"):
                    try:
                        _, body = self._http_request(
                            f"{oc_base}{path}",
                            method="GET",
                            headers=self._opencode_headers(),
                            timeout=10,
                        )
                        parsed = json.loads(body)
                        providers = parsed.get(
                            "all", parsed.get("providers", parsed)
                        )
                        if isinstance(providers, list):
                            for prov in providers:
                                if not isinstance(prov, dict):
                                    continue
                                pid = prov.get("id", "")
                                pmodels = prov.get("models", {})
                                if isinstance(pmodels, dict):
                                    for mid in pmodels.keys():
                                        entry = f"{pid}/{mid}" if pid else mid
                                        models.append(entry)
                        elif isinstance(providers, dict):
                            for pid, prov in providers.items():
                                pmodels = (
                                    prov.get("models")
                                    if isinstance(prov, dict)
                                    else None
                                )
                                if isinstance(pmodels, dict):
                                    for mid in pmodels.keys():
                                        models.append(f"{pid}/{mid}")
                        break
                    except Exception as exc:
                        LOGGER.debug(
                            "Provider endpoint %s gagal: %s", path, exc
                        )

        # Deduplicate preserving order
        seen = set()
        unique_models = []
        for m in models:
            if m and m not in seen:
                seen.add(m)
                unique_models.append(m)
        return unique_models, warnings

    def test_connection(self) -> Tuple[bool, str]:
        """Test connectivity for the currently configured mode and 9Router."""
        notes: List[str] = []
        primary_ok = False

        if self.config.mode == MODE_OPENCODE_SERVER:
            oc_base = _normalize_base_url(self.config.opencode_url)
            try:
                status, _ = self._http_request(
                    f"{oc_base}/session",
                    method="GET",
                    headers=self._opencode_headers(),
                    timeout=8,
                )
                primary_ok = True
                notes.append(f"OpenCode Server OK ({oc_base}, HTTP {status})")
            except Exception as exc:
                notes.append(f"OpenCode Server GAGAL ({oc_base}): {exc}")

        elif self.config.mode == MODE_OPENCODE_CLI:
            exe = resolve_opencode_executable(self.config.opencode_cli_path)
            if exe:
                primary_ok = True
                notes.append(f"OpenCode CLI ditemukan: {exe}")
            else:
                cli_p = self.config.opencode_cli_path
                notes.append(
                    f"OpenCode CLI '{cli_p}' tidak ditemukan di PATH."
                )

        elif self.config.mode == MODE_ROUTER9_DIRECT:
            r9_v1 = _normalize_v1_url(self.config.router9_url)
            try:
                _, body = self._http_request(
                    f"{r9_v1}/models",
                    method="GET",
                    headers=self._router9_headers(),
                    timeout=8,
                )
                data = json.loads(body)
                items = data.get("data", []) if isinstance(data, dict) else []
                count = len(items)
                primary_ok = True
                notes.append(
                    f"9Router API OK ({r9_v1}, {count} model tersedia)"
                )
            except Exception as exc:
                notes.append(f"9Router API GAGAL ({r9_v1}): {exc}")

        elif self.config.mode == MODE_GEMINI_DIRECT:
            g_key = self.config.gemini_api_key.strip()
            if not g_key:
                notes.append(
                    "Gemini API Key belum diisi. "
                    "Klik 'Login Gemini (Buka Web)' terlebih dahulu."
                )
            else:
                g_url = (
                    "https://generativelanguage.googleapis.com/v1beta/models"
                    f"?key={g_key}"
                )
                try:
                    _, body = self._http_request(
                        g_url, method="GET", timeout=8
                    )
                    data = json.loads(body)
                    count = len(data.get("models", []))
                    primary_ok = True
                    notes.append(
                        f"Gemini Direct API OK ({count} model tersedia)"
                    )
                except Exception as exc:
                    notes.append(f"Gemini Direct API GAGAL: {exc}")

        if (
            self.config.mode != MODE_ROUTER9_DIRECT
            and self.config.router9_url
        ):
            r9_v1 = _normalize_v1_url(self.config.router9_url)
            try:
                _, body = self._http_request(
                    f"{r9_v1}/models",
                    method="GET",
                    headers=self._router9_headers(),
                    timeout=6,
                )
                data = json.loads(body)
                items = data.get("data", []) if isinstance(data, dict) else []
                notes.append(f"9Router OK ({r9_v1}, {len(items)} model)")
            except Exception as exc:
                notes.append(f"9Router belum terjangkau ({r9_v1}): {exc}")

        return primary_ok, "\n".join(notes)

    def send_message(
        self,
        user_prompt: str,
        system_prompt: str = "",
        attachments: Optional[List[str]] = None,
    ) -> ChatResult:
        """Send a prompt to the active backend and return ChatResult."""
        paths = attachments or []
        if self.config.mode == MODE_OPENCODE_SERVER:
            return self._send_opencode_server(
                user_prompt, system_prompt, paths
            )
        if self.config.mode == MODE_OPENCODE_CLI:
            return self._send_opencode_cli(user_prompt, system_prompt, paths)
        if self.config.mode == MODE_ROUTER9_DIRECT:
            return self._send_router9_direct(
                user_prompt, system_prompt, paths
            )
        if self.config.mode == MODE_GEMINI_DIRECT:
            return self._send_gemini_direct(user_prompt, system_prompt, paths)
        return ChatResult(
            ok=False, error=f"Mode tidak dikenal: {self.config.mode}"
        )

    def _ensure_opencode_session(self) -> str:
        if self._opencode_session_id:
            return self._opencode_session_id
        oc_base = _normalize_base_url(self.config.opencode_url)
        _, body = self._http_request(
            f"{oc_base}/session",
            method="POST",
            payload={"title": "QGIS OC Asisten"},
            headers=self._opencode_headers(),
            timeout=15,
        )
        data = json.loads(body)
        sid = data.get("id")
        if not sid:
            raise RuntimeError(
                f"OpenCode tidak mengembalikan session id: {body[:300]}"
            )
        self._opencode_session_id = sid
        return sid

    def _send_opencode_server(
        self,
        user_prompt: str,
        system_prompt: str,
        attachments: Optional[List[str]] = None,
    ) -> ChatResult:
        try:
            fresh_session = self._opencode_session_id is None
            sid = self._ensure_opencode_session()
            oc_base = _normalize_base_url(self.config.opencode_url)
            att = prepare_attachments(attachments, keep_pdf_binary=True)
            if att["text"]:
                user_prompt = f"{user_prompt}\n\n{att['text']}"

            full_text = user_prompt
            if fresh_session and self._history:
                lines = [
                    (
                        f"{'Pengguna' if t['role'] == 'user' else 'Erza'}: "
                        f"{t['content']}"
                    )
                    for t in self._history[-16:]
                ]
                joined = "\n\n".join(lines)
                full_text = (
                    f"Riwayat Percakapan Sebelumnya:\n{joined}"
                    f"\n\n---\n\n{user_prompt}"
                )
            if system_prompt and fresh_session:
                full_text = f"{system_prompt}\n\n---\n\n{full_text}"

            parts: List[dict] = [{"type": "text", "text": full_text}]
            for f in att["files"]:
                parts.append(
                    {
                        "type": "file",
                        "mime": f["mime"],
                        "filename": f["name"],
                        "url": f"data:{f['mime']};base64,{f['b64']}",
                    }
                )
            payload: dict = {"parts": parts}
            if system_prompt:
                payload["system"] = system_prompt

            provider_id, model_id = _split_model_id(self.config.model)
            if provider_id and model_id:
                payload["model"] = {
                    "providerID": provider_id,
                    "modelID": model_id,
                }

            _, body = self._http_request(
                f"{oc_base}/session/{sid}/message",
                method="POST",
                payload=payload,
                headers=self._opencode_headers(),
            )
            data = json.loads(body)
            text = self._extract_opencode_text(data)
            self._history.append({"role": "user", "content": user_prompt})
            self._history.append({"role": "assistant", "content": text})
            return ChatResult(ok=True, text=text, raw=data)
        except Exception as exc:
            self._opencode_session_id = None
            return ChatResult(ok=False, error=str(exc))

    @staticmethod
    def _extract_opencode_text(data: dict) -> str:
        if not isinstance(data, dict):
            return str(data)
        parts = data.get("parts")
        if isinstance(parts, list):
            texts = [
                p.get("text", "")
                for p in parts
                if isinstance(p, dict)
                and p.get("type") == "text"
                and p.get("text")
            ]
            if texts:
                return "\n".join(texts).strip()
        info = data.get("info", {})
        if isinstance(info, dict) and info.get("error"):
            err = info["error"]
            if isinstance(err, dict):
                detail = err.get("message") or json.dumps(err)
                return f"[Error OpenCode] {detail}"
            return f"[Error OpenCode] {err}"
        if "text" in data and isinstance(data["text"], str):
            return data["text"].strip()
        if "content" in data and isinstance(data["content"], str):
            return data["content"].strip()
        return json.dumps(data, indent=2, ensure_ascii=False)

    def _send_opencode_cli(
        self,
        user_prompt: str,
        system_prompt: str,
        attachments: Optional[List[str]] = None,
    ) -> ChatResult:
        att = prepare_attachments(attachments, keep_pdf_binary=True)
        if att["text"]:
            user_prompt = f"{user_prompt}\n\n{att['text']}"
        exe = resolve_opencode_executable(self.config.opencode_cli_path)
        if not exe:
            cli_p = self.config.opencode_cli_path
            return ChatResult(
                ok=False,
                error=(
                    f"Executable '{cli_p}' tidak ditemukan. "
                    "Isi path lengkap di Pengaturan -> OpenCode CLI Path."
                ),
            )
        history_block = ""
        if self._history:
            lines = [
                (
                    f"{'Pengguna' if t['role'] == 'user' else 'Erza'}: "
                    f"{t['content']}"
                )
                for t in self._history[-16:]
            ]
            joined = "\n\n".join(lines)
            history_block = (
                f"Riwayat Percakapan Sebelumnya:\n{joined}\n\n---\n\n"
            )
        combined_prompt = (
            f"{system_prompt}\n\n---\n\n{history_block}{user_prompt}"
            if system_prompt
            else f"{history_block}{user_prompt}"
        )
        if exe.lower().endswith(".ps1"):
            cmd = [
                "powershell", "-ExecutionPolicy", "Bypass", "-File", exe, "run"
            ]
        else:
            cmd = [exe, "run"]
        if self.config.model.strip():
            cmd.extend(["-m", self.config.model.strip()])
        for f in att["files"]:
            cmd.extend(["-f", f["path"]])
        cmd.append("--")
        cmd.append(combined_prompt)

        creation_flags = 0
        if os.name == "nt" and hasattr(subprocess, "CREATE_NO_WINDOW"):
            creation_flags = subprocess.CREATE_NO_WINDOW

        try:
            proc = subprocess.run(  # nosec B603
                cmd,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=self.config.timeout,
                creationflags=creation_flags,
            )
            stdout = (proc.stdout or "").strip()
            stderr = (proc.stderr or "").strip()
            if proc.returncode != 0:
                fallback = f"opencode run keluar dengan kode {proc.returncode}"
                return ChatResult(
                    ok=False,
                    error=stderr or stdout or fallback,
                )
            reply = stdout or stderr
            self._history.append({"role": "user", "content": user_prompt})
            self._history.append({"role": "assistant", "content": reply})
            return ChatResult(ok=True, text=reply)
        except FileNotFoundError:
            return ChatResult(
                ok=False,
                error=(
                    f"Executable '{exe}' tidak ditemukan. "
                    "Pastikan opencode terpasang di PATH."
                ),
            )
        except subprocess.TimeoutExpired:
            return ChatResult(
                ok=False, error="Timeout saat menjalankan opencode run."
            )
        except Exception as exc:
            return ChatResult(ok=False, error=str(exc))

    def _send_router9_direct(
        self,
        user_prompt: str,
        system_prompt: str,
        attachments: Optional[List[str]] = None,
    ) -> ChatResult:
        att = prepare_attachments(attachments, keep_pdf_binary=False)
        if att["text"]:
            user_prompt = f"{user_prompt}\n\n{att['text']}"
        r9_v1 = _normalize_v1_url(self.config.router9_url)
        if not r9_v1:
            return ChatResult(ok=False, error="URL 9Router belum diatur.")
        if not self.config.model.strip():
            return ChatResult(
                ok=False,
                error=(
                    "Pilih atau isi nama model 9Router terlebih dahulu "
                    "(klik Refresh Model)."
                ),
            )

        messages: List[Dict[str, str]] = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.extend(self._history[-24:])
        if att["files"]:
            content: list = [{"type": "text", "text": user_prompt}]
            for f in att["files"]:
                data_url = f"data:{f['mime']};base64,{f['b64']}"
                content.append(
                    {
                        "type": "image_url",
                        "image_url": {"url": data_url},
                    }
                )
            messages.append({"role": "user", "content": content})
        else:
            messages.append({"role": "user", "content": user_prompt})

        payload = {
            "model": self.config.model.strip(),
            "messages": messages,
            "temperature": 0.2,
        }
        try:
            _, body = self._http_request(
                f"{r9_v1}/chat/completions",
                method="POST",
                payload=payload,
                headers=self._router9_headers(),
            )
            data = json.loads(body)
            choices = data.get("choices", [])
            if not choices:
                return ChatResult(
                    ok=False, error=f"Respons 9Router kosong: {body[:300]}"
                )
            msg = choices[0].get("message", {})
            text = (msg.get("content") or "").strip()
            self._history.append({"role": "user", "content": user_prompt})
            self._history.append({"role": "assistant", "content": text})
            return ChatResult(ok=True, text=text, raw=data)
        except Exception as exc:
            return ChatResult(ok=False, error=str(exc))

    def _send_gemini_direct(
        self,
        user_prompt: str,
        system_prompt: str,
        attachments: Optional[List[str]] = None,
    ) -> ChatResult:
        att = prepare_attachments(attachments, keep_pdf_binary=True)
        if att["text"]:
            user_prompt = f"{user_prompt}\n\n{att['text']}"
        g_key = self.config.gemini_api_key.strip()
        if not g_key:
            return ChatResult(
                ok=False,
                error=(
                    "Gemini API Key belum diisi. Buka tab Pengaturan "
                    "dan klik 'Login Gemini (Buka Web)'."
                ),
            )
        model_id = self.config.model.strip() or "gemini-3.5-flash-lite"
        if "/" in model_id:
            model_id = model_id.split("/")[-1]
        if not model_id.startswith("gemini"):
            model_id = "gemini-3.5-flash-lite"

        contents = []
        for turn in self._history[-20:]:
            role = "model" if turn["role"] == "assistant" else "user"
            contents.append(
                {"role": role, "parts": [{"text": turn["content"]}]}
            )
        user_parts: List[dict] = [{"text": user_prompt}]
        for f in att["files"]:
            user_parts.append(
                {"inlineData": {"mimeType": f["mime"], "data": f["b64"]}}
            )
        contents.append({"role": "user", "parts": user_parts})

        payload: dict = {
            "contents": contents,
            "generationConfig": {"temperature": 0.2},
        }
        if system_prompt:
            payload["systemInstruction"] = {"parts": [{"text": system_prompt}]}

        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{model_id}:generateContent?key={g_key}"
        )
        try:
            _, body = self._http_request(url, method="POST", payload=payload)
            data = json.loads(body)
            candidates = data.get("candidates", [])
            if not candidates:
                return ChatResult(
                    ok=False, error=f"Respons Gemini kosong: {body[:300]}"
                )
            parts = candidates[0].get("content", {}).get("parts", [])
            text = "\n".join(
                p.get("text", "") for p in parts if p.get("text")
            ).strip()
            self._history.append({"role": "user", "content": user_prompt})
            self._history.append({"role": "assistant", "content": text})
            return ChatResult(ok=True, text=text, raw=data)
        except Exception as exc:
            return ChatResult(ok=False, error=str(exc))
