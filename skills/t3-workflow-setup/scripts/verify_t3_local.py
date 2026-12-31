#!/usr/bin/env python3
"""Read-only verification script for a local T3 (TriBody-Agents) installation."""
from __future__ import annotations

import json
import os
import shutil
import socket
import sys
import urllib.error
import urllib.request
from pathlib import Path

BASE_URL = "http://127.0.0.1:8765"


def check_python() -> tuple[bool, str]:
    ok = sys.version_info >= (3, 10)
    return ok, f"Python {sys.version.split()[0]}" + ("" if ok else " (requires 3.10+)")


def check_binary(name: str, env_var: str, fallback: Path | None = None) -> tuple[bool, str]:
    env_val = os.environ.get(env_var)
    if env_val and Path(env_val).is_file():
        return True, f"{env_var} -> {env_val}"
    found = shutil.which(name)
    if found:
        return True, f"PATH -> {found}"
    if fallback and fallback.is_file():
        return True, f"Default -> {fallback}"
    return False, f"Not found via {env_var} or PATH"


def check_endpoint(path: str) -> tuple[bool, str]:
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(BASE_URL + path, timeout=3) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            if resp.status != 200:
                return False, f"HTTP {resp.status}"
            if path.startswith("/api/"):
                data = json.loads(body)
                return True, f"HTTP 200 ({', '.join(list(data.keys())[:4])})"
            return True, f"HTTP 200 ({len(body)} bytes)"
    except (urllib.error.URLError, TimeoutError, ValueError, OSError) as exc:
        return False, str(exc)


def check_port(port: int = 8765) -> bool:
    with socket.socket() as sock:
        sock.settimeout(1)
        return sock.connect_ex(("127.0.0.1", port)) == 0


def main() -> int:
    local_app = Path(os.environ.get("LOCALAPPDATA", ""))
    agy_default = local_app / "agy" / "bin" / "agy.exe" if local_app.parts else None

    checks = [
        ("Python 3.10+", check_python()),
        ("Antigravity CLI (agy)", check_binary("agy", "TRIBODY_AGY_BIN", agy_default)),
        ("Codex CLI (codex)", check_binary("codex", "TRIBODY_CODEX")),
    ]

    server_up = check_port(8765)
    checks.append(("Local Server Port 8765", (server_up, "Listening" if server_up else "Not running")))

    if server_up:
        for route in ("/api/health", "/api/state", "/api/handoffs", "/api/live", "/handoffs", "/live"):
            checks.append((f"GET {route}", check_endpoint(route)))

    failed = 0
    for label, (ok, detail) in checks:
        mark = "PASS" if ok else "WARN"
        if not ok and label in ("Python 3.10+", "GET /api/health"):
            failed += 1
            mark = "FAIL"
        print(f"[{mark}] {label}: {detail}")

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
