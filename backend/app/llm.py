"""Satu-satunya pintu ke LLM: bridge antigravity-cli (`agy`). Tidak ada model yang dimuat di mesin ini.

Ganti penyedia (mis. API resmi untuk versi komersial) cukup dengan mengganti `generate`.
"""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
import threading
from dataclasses import dataclass, field
from typing import Callable, Optional

AGY = os.environ.get("AGY_BIN", "agy")
MODEL = os.environ.get("AGY_MODEL", "gemini-4-hydrogen-low")
TIMEOUT = int(os.environ.get("AGY_TIMEOUT", "120"))
# shortcut: batas proses agy bersamaan dalam satu server; antrean terdistribusi bila server lebih dari satu.
SLOTS = threading.BoundedSemaphore(int(os.environ.get("AGY_CONCURRENCY", "3")))
# agy adalah agen ber-tool (teruji bisa membaca/menulis file di luar folder kerja walau --sandbox). Karena prompt memuat
# teks dari pengguna, semua aksi ditolak khusus untuk proses ini; pengaturan global agy tidak diubah.
LOCKDOWN = json.dumps({
    "toolPermission": "strict", "agentMode": "", "allowNonWorkspaceAccess": False,
    "permissions": {"allow": [], "ask": [], "deny": [f"{a}(*)" for a in
                    ("read_file", "write_file", "read_url", "execute_url", "command", "unsandboxed", "mcp")]},
})
TOOL_BLOCKED = "agy mencoba memakai tool; jawaban dibuang"


@dataclass
class LLMResult:
    text: str = ""
    error: Optional[str] = None
    usage: dict = field(default_factory=dict)


def parse_stream(lines, on_delta: Callable[[str], None] | None = None) -> LLMResult:
    """Baca keluaran `agy --output-format stream-json`."""
    res = LLMResult()
    parts: list[str] = []
    for line in lines:
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("event") == "step_update":
            step = ev.get("step_update") or {}
            if step.get("step_type") == "tool":  # lapis kedua: generator teks tidak boleh memakai tool apa pun
                return LLMResult(error=TOOL_BLOCKED)
            if step.get("step_type") == "agent_response" and step.get("text_delta"):
                parts.append(step["text_delta"])
                if on_delta:
                    on_delta("".join(parts))
        elif ev.get("event") == "result":
            r = ev.get("result") or {}
            res.text = (r.get("response") or "".join(parts)).strip()
            res.usage = r.get("usage") or {}
            if r.get("status") != "SUCCESS":
                res.error = f"agy status {r.get('status')}"
    if not res.text and not res.error:
        res.error = "agy tidak mengembalikan jawaban"
    return res


def command(prompt: str) -> list[str]:
    return [AGY, "-p", prompt, "--model", MODEL, "--sandbox", "--disable-slash-commands", "--settings", LOCKDOWN,
            "--output-format", "stream-json"]


def generate(prompt: str, on_delta: Callable[[str], None] | None = None) -> LLMResult:
    """Dijalankan di folder kosong dengan --sandbox dan tanpa izin otomatis untuk tool agen."""
    if os.environ.get("USE_LLM", "1") != "1":
        return LLMResult(error="LLM dimatikan (USE_LLM=0)")
    cmd = command(prompt)
    with SLOTS, tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        try:
            p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL,
                                 text=True, encoding="utf-8", errors="replace", cwd=tmp)
        except OSError as e:
            return LLMResult(error=f"agy tidak bisa dijalankan: {type(e).__name__}")
        killer = threading.Timer(TIMEOUT, p.kill)
        killer.start()
        try:
            res = parse_stream(p.stdout, on_delta)
            if res.error == TOOL_BLOCKED:
                p.kill()
            p.wait()
        finally:
            killer.cancel()
            if p.poll() is None:
                p.kill()
    return res
