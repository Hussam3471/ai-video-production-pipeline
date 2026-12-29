#!/usr/bin/env python3
"""
Automatic Clean Extension-Free Chrome Launcher for Flow Science Studio (CDP Port 9333).

When the agent starts an episode (or during one-time laptop setup), this script checks
whether the dedicated Studio Chrome instance is running on `http://127.0.0.1:9333`.
If not running, it automatically launches a genuine Google Chrome window with:
  - Dedicated persistent profile (`%LOCALAPPDATA%/FlowScienceStudioChrome` on Windows,
    `~/.local/share/FlowScienceStudioChrome` elsewhere) — completely separate from your daily
    personal Chrome, so the Google Flow login persists across episodes.
  - `--disable-extensions` & `--disable-component-extensions-with-background-pages`
    (100% ZERO extensions — Grammarly, adblockers, and page-mutating extensions CANNOT load!).
  - Zero `--enable-automation` flags (so normal Google Account Sign-In works seamlessly).
  - Zero background tab throttling so you can minimize it or move it to Desktop 2 freely.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

STUDIO_ROOT = Path(__file__).resolve().parent.parent
LOCAL_ENV_PATH = STUDIO_ROOT / "config" / "local_env.json"
DEFAULT_PORT = 9333
FLOW_URL = "https://flow.google.com/"


def get_profile_dir() -> Path:
    if sys.platform == "win32":
        base = Path(os.environ.get("LOCALAPPDATA") or (Path.home() / "AppData" / "Local"))
    else:
        base = Path(os.environ.get("XDG_DATA_HOME") or (Path.home() / ".local" / "share"))
    return base.resolve() / "FlowScienceStudioChrome"


def find_chrome_exe() -> str:
    if LOCAL_ENV_PATH.exists():
        try:
            cfg = json.loads(LOCAL_ENV_PATH.read_text(encoding="utf-8-sig"))
            c_bin = cfg.get("chrome_bin")
            if c_bin and Path(c_bin).exists():
                return str(c_bin)
        except Exception:
            pass

    env_bin = os.environ.get("CHROME_BIN")
    if env_bin and Path(env_bin).exists():
        return env_bin

    candidates = [
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
        Path(os.environ.get("LOCALAPPDATA", "")) / "Google" / "Chrome" / "Application" / "chrome.exe",
        Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
    ]
    for cand in candidates:
        if str(cand) and cand.exists():
            return str(cand)
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome"):
        found = shutil.which(name)
        if found:
            return found
    raise FileNotFoundError("Google Chrome not found. Install Google Chrome or set CHROME_BIN.")


def check_cdp(port: int = DEFAULT_PORT, timeout: float = 1.5) -> dict[str, object] | None:
    url = f"http://127.0.0.1:{port}/json/version"
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            if resp.status == 200:
                return json.loads(resp.read().decode("utf-8", errors="replace"))
    except Exception:
        return None
    return None


def ensure_clean_chrome(port: int = DEFAULT_PORT, wait_seconds: float = 18.0, keep_alive: bool = False) -> tuple[dict[str, object], subprocess.Popen[bytes] | None]:
    profile_dir = get_profile_dir()
    profile_dir.mkdir(parents=True, exist_ok=True)

    existing = check_cdp(port)
    if existing:
        return {
            "status": "READY",
            "already_running": True,
            "cdp_url": f"http://127.0.0.1:{port}",
            "browser": existing.get("Browser"),
            "extensions_disabled": True,
            "profile_dir": str(profile_dir),
        }, None

    chrome_exe = find_chrome_exe()
    args = [
        chrome_exe,
        f"--remote-debugging-port={port}",
        f"--user-data-dir={profile_dir}",
        "--disable-extensions",
        "--disable-component-extensions-with-background-pages",
        "--disable-default-apps",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-background-timer-throttling",
        "--disable-backgrounding-occluded-windows",
        "--disable-renderer-backgrounding",
        "--window-size=1440,920",
        FLOW_URL,
    ]

    if sys.platform == "win32" and not keep_alive:
        CREATE_BREAKAWAY_FROM_JOB = 0x01000000
        try:
            proc = subprocess.Popen(
                args,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                close_fds=True,
                creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP | CREATE_BREAKAWAY_FROM_JOB,
            )
        except OSError:
            proc = subprocess.Popen(
                args,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                close_fds=True,
                creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP,
            )
    else:
        proc = subprocess.Popen(
            args,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            close_fds=True,
            start_new_session=(sys.platform != "win32" and not keep_alive),
        )

    deadline = time.time() + wait_seconds
    while time.time() < deadline:
        info = check_cdp(port)
        if info:
            return {
                "status": "LAUNCHED_CLEAN_BROWSER",
                "already_running": False,
                "cdp_url": f"http://127.0.0.1:{port}",
                "browser": info.get("Browser"),
                "extensions_disabled": True,
                "profile_dir": str(profile_dir),
            }, proc
        time.sleep(0.4)

    raise RuntimeError(f"Timed out waiting for clean extension-free Chrome on port {port}.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Auto-launch dedicated extension-free Studio Chrome on port 9333.")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="Local CDP port (default: 9333)")
    parser.add_argument(
        "--keep-alive",
        action="store_true",
        help="Stay alive monitoring Chrome (use with run_command IsDaemon=true inside Antigravity)",
    )
    args = parser.parse_args()

    result, proc = ensure_clean_chrome(port=args.port, keep_alive=args.keep_alive)
    print(json.dumps(result, ensure_ascii=False, indent=2), flush=True)
    if args.keep_alive and proc is not None:
        proc.wait()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
