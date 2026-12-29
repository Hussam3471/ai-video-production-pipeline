#!/usr/bin/env python3
"""
Portable Upload Stager for Chrome DevTools MCP.

Copies shared `assets/pre-images/*` (and optional generated episode frames like `1a` and `3a`)
into `<TEMP>/flow_assets_<episode_slug>_<host>/` with clean ASCII filenames so `upload_file` works
reliably even if the user name or path contains spaces or non-ASCII characters.

Usage:
  python scripts/stage_temp_uploads.py <episode_slug>
  python scripts/stage_temp_uploads.py <episode_slug> --extra 1a_selected=episodes/<slug>/frames/1a.jpg
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import tempfile
from pathlib import Path

STUDIO_ROOT = Path(__file__).resolve().parent.parent
PRE_IMAGES_DIR = STUDIO_ROOT / "assets" / "pre-images"

# Character / vehicle reference sheets ship with the repo under clean names.
# Series start/end frames are user-supplied (see assets/pre-images/README.md); the map below
# normalizes their original human-friendly names into upload-safe ASCII names.
CLEAN_NAME_MAP = {
    "ref_hashem.jpeg": "ref_hashem.jpeg",
    "ref_laila.jpg": "ref_laila.jpg",
    "ref_hover_pod.png": "ref_hover_pod.png",
    "1c end frame.jpg": "1c_end_frame.jpg",
    "2b start frame.jpg": "2b_start_frame.jpg",
    "2b end frame.jpg": "2b_end_frame.jpg",
    "2d start frame.jpg": "2d_start_frame.jpg",
    "2d end frame.jpg": "2d_end_frame.jpg",
    "3c start frame only.jpg": "3c_start_frame_only.jpg",
    "4a start frame only.jpg": "4a_start_frame_only.jpg",
    "5a start frame only.jpg": "5a_start_frame_only.jpg",
    "5b start frame only.jpg": "5b_start_frame_only.jpg",
    "7a start frame only.jpg": "7a_start_frame_only.jpg",
    "7c start frame only.jpg": "7c_start_frame_only.jpg",
    "9a start frame only.jpg": "9a_start_frame_only.jpg",
    "10a start frame only.jpg": "10a_start_frame_only.jpg",
    "11a start frame only.jpg": "11a_start_frame_only.jpg",
    "12b start frame .jpg": "12b_start_frame.jpg",
    "12b end frame.jpg": "12b_end_frame.jpg",
    "12c start frame.jpg": "12c_start_frame.jpg",
    "12c end frame.jpg": "12c_end_frame.jpg",
}


def main() -> int:
    parser = argparse.ArgumentParser(description="Stage studio upload assets into %TEMP% for Chrome MCP.")
    parser.add_argument("episode_slug", help="Episode slug (e.g. ep02-heart-pump)")
    parser.add_argument(
        "--extra",
        action="append",
        default=[],
        help="Optional key=path pair to stage additional generated frames (e.g. gen_1a=episodes/ep02/frames/1a.jpg)",
    )
    args = parser.parse_args()

    safe_slug = "".join(c if c.isalnum() or c in "-_" else "_" for c in args.episode_slug)
    host = os.environ.get("COMPUTERNAME") or platform.node() or "PC"
    safe_host = "".join(c if c.isalnum() or c in "-_" else "_" for c in host)
    stage_dir = Path(tempfile.gettempdir()).resolve() / f"flow_assets_{safe_slug}_{safe_host}"
    stage_dir.mkdir(parents=True, exist_ok=True)

    staged: dict[str, str] = {}
    for orig_name, clean_name in CLEAN_NAME_MAP.items():
        src = PRE_IMAGES_DIR / orig_name
        if src.exists():
            dst = stage_dir / clean_name
            shutil.copy2(src, dst)
            staged[clean_name] = str(dst.resolve())

    for item in args.extra:
        if "=" not in item:
            parser.error(f"--extra expects key=path, got: {item!r}")
        key, raw_p = item.split("=", 1)
        src = Path(raw_p) if Path(raw_p).is_absolute() else (STUDIO_ROOT / raw_p)
        if not src.exists():
            raise FileNotFoundError(f"Extra upload file not found: {src}")
        dst = stage_dir / f"{key}{src.suffix.lower() or '.jpg'}"
        shutil.copy2(src, dst)
        staged[key] = str(dst.resolve())

    manifest_out = stage_dir / "staged_manifest.json"
    manifest_out.write_text(json.dumps(staged, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"stage_dir": str(stage_dir), "count": len(staged), "files": staged}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
