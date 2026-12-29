#!/usr/bin/env python3
"""
Portable 1080p Video Download Organizer & Resolution Verifier (science_v4).

Populates `episodes/<slug>/videos_raw/<shot_id>.mp4` cleanly and verifies resolution:
  1. `--url-map`: Direct HTTP download of `{shot_id: video_url}` into `videos_raw/`.
  2. `--file-map`: Copies mapped files from `%USERPROFILE%/Downloads` into `videos_raw/`
     (if duplicate `(1).mp4` copies exist, automatically picks the highest-resolution valid file,
     preferring `1920x1080` over `1280x720`).
  3. Reports exact `1080p` vs `720p` counts across all 26 active shots.
"""

from __future__ import annotations

import argparse
import glob
import json
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path
from typing import Any

STUDIO_ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = STUDIO_ROOT / "config" / "shot_manifest.json"
sys.path.insert(0, str(STUDIO_ROOT / "scripts"))

import assemble_episode  # noqa: E402


def resolve_path(raw: str | Path) -> Path:
    p = Path(raw)
    return p if p.is_absolute() else (STUDIO_ROOT / p).resolve()


def download_url(url: str, dst: Path) -> str | None:
    """Download `url` to `dst` using curl when available, else urllib. Returns an error string or None."""
    curl_bin = shutil.which("curl.exe") or shutil.which("curl")
    if curl_bin:
        proc = subprocess.run(
            [curl_bin, "-sSL", "--retry", "3", "-o", str(dst), url], capture_output=True, text=True
        )
        if proc.returncode != 0:
            return proc.stderr.strip() or f"curl exited with code {proc.returncode}"
        return None
    try:
        with urllib.request.urlopen(url, timeout=120) as resp, dst.open("wb") as fh:
            shutil.copyfileobj(resp, fh)
    except Exception as exc:  # network errors are reported, not fatal
        return str(exc)
    return None


def pick_best_candidate_file(ffmpeg_bin: str, base_src: Path) -> Path:
    """If Browser created `Title_hex (1).mp4`, compare candidates and pick highest resolution."""
    parent = base_src.parent
    stem = base_src.stem
    # glob.escape: Flow/browser file names may contain glob metacharacters such as '[' or ']'.
    candidates = [
        p for p in parent.glob(f"{glob.escape(stem)}*.mp4") if p.is_file() and p.stat().st_size > 50_000
    ]
    if not candidates and base_src.exists():
        return base_src
    if len(candidates) <= 1:
        return candidates[0] if candidates else base_src

    scored: list[tuple[int, float, int, Path]] = []
    for c in candidates:
        try:
            _, _, w, h = assemble_episode.inspect_media(ffmpeg_bin, c)
            scored.append((w * h, c.stat().st_mtime, c.stat().st_size, c))
        except Exception:
            continue
    if not scored:
        return base_src
    scored.sort(reverse=True)
    return scored[0][3]


def main() -> int:
    parser = argparse.ArgumentParser(description="Stage and verify all 26 generated Flow 1080p MP4 clips.")
    parser.add_argument("episode_dir", type=Path, help="Path to episodes/<slug>")
    parser.add_argument("--url-map", type=Path, default=None, help="JSON list/dict of {shot_id: video_url}")
    parser.add_argument("--downloads-dir", type=Path, default=Path.home() / "Downloads", help="Browser Downloads folder")
    parser.add_argument("--file-map", type=Path, default=None, help="JSON dict {shot_id: downloaded_filename}")
    args = parser.parse_args()

    ep_dir = resolve_path(args.episode_dir)
    raw_dir = ep_dir / "videos_raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    ffmpeg_bin = assemble_episode.find_ffmpeg()

    if args.url_map:
        umap_path = resolve_path(args.url_map)
        data = json.loads(umap_path.read_text(encoding="utf-8-sig"))
        pairs = data.items() if isinstance(data, dict) else [(x["shot_id"], x["url"]) for x in data]
        for shot_id, url in pairs:
            dst = raw_dir / f"{shot_id}.mp4"
            if dst.exists() and dst.stat().st_size > 50_000:
                continue
            err = download_url(str(url), dst)
            if err or not dst.exists() or dst.stat().st_size < 10_000:
                print(f"WARNING: Direct download failed for {shot_id}: {err}", file=sys.stderr)

    if args.file_map:
        fmap_path = resolve_path(args.file_map)
        fmap: dict[str, str] = json.loads(fmap_path.read_text(encoding="utf-8-sig"))
        for shot_id, fname in fmap.items():
            raw_src = Path(fname) if Path(fname).is_absolute() else (args.downloads_dir / fname)
            best_src = pick_best_candidate_file(ffmpeg_bin, raw_src)
            dst = raw_dir / f"{shot_id}.mp4"
            if best_src.exists():
                shutil.copy2(best_src, dst)
            else:
                print(f"WARNING: Downloaded file for {shot_id} not found: {raw_src}", file=sys.stderr)

    manifest: dict[str, Any] = json.loads(MANIFEST_PATH.read_text(encoding="utf-8-sig"))
    active_shots = [s["shot_id"] for s in manifest["shots"] if s.get("active")]
    missing: list[str] = []
    present: list[str] = []
    resolutions: dict[str, str] = {}
    count_1080p = 0

    for sid in active_shots:
        mp4 = raw_dir / f"{sid}.mp4"
        if not mp4.exists() or mp4.stat().st_size < 20_000:
            missing.append(sid)
        else:
            try:
                _, _, w, h = assemble_episode.inspect_media(ffmpeg_bin, mp4)
                resolutions[sid] = f"{w}x{h}"
                present.append(sid)
                if w >= 1920 and h >= 1080:
                    count_1080p += 1
            except Exception:
                # Unreadable clips count as missing only (previously they were counted as both).
                resolutions[sid] = "unreadable"
                missing.append(sid)

    summary = {
        "episode_dir": str(ep_dir),
        "videos_raw_dir": str(raw_dir),
        "ready_count": len(present),
        "expected_count": len(active_shots),
        "native_1080p_count": count_1080p,
        "missing_shots": missing,
        "resolutions": resolutions,
        "ready_for_qa_and_assemble": len(missing) == 0,
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if not missing else 1


if __name__ == "__main__":
    raise SystemExit(main())
