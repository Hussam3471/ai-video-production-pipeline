#!/usr/bin/env python3
"""
Synthetic demo-episode generator (smoke test for the FFmpeg half of the pipeline).

Creates FFmpeg test-pattern clips for every active shot in `config/shot_manifest.json`
so `qa_episode_videos.py` and `assemble_episode.py` can be exercised end-to-end without
Google Flow, credits, or real footage:

  * `episodes/<slug>/videos_raw/<shot_id>.mp4`  — 1920x1080 test pattern; spoken shots get a
    speech-band tone followed by a short silent tail, silent shots get low ambient noise.
  * `--with-pre-videos` also writes 1280x720 stand-ins for the retired reusable shots into
    `assets/pre-videos/` (only files that do not already exist; `*.mp4` there is git-ignored).
  * `--with-music` writes a quiet synthetic music bed to `assets/music/demo_bed.wav`.

Usage:
  python scripts/make_demo_episode.py demo-episode --short --with-pre-videos
  python scripts/qa_episode_videos.py episodes/demo-episode
  python scripts/assemble_episode.py episodes/demo-episode --resolution 720p
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

STUDIO_ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = STUDIO_ROOT / "config" / "shot_manifest.json"
sys.path.insert(0, str(STUDIO_ROOT / "scripts"))

import assemble_episode  # noqa: E402

SILENT_MODES = {"silent", "silent_no_dialogue_tag"}


def run(cmd: list[str]) -> None:
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg failed:\n{' '.join(cmd)}\n{proc.stderr[-2000:]}")


def make_clip(ffmpeg: str, dst: Path, duration: float, width: int, height: int, spoken: bool) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    video = f"testsrc2=size={width}x{height}:rate=24:duration={duration:.3f}"
    if spoken:
        # Tone for ~75% of the clip, then silence -> exercises the speech-tail trimmer.
        # (The `sine` source defaults to 1/8 amplitude, so gain 4 gives a realistic ~-12 dBFS voice level.)
        speech_end = max(0.5, duration * 0.75)
        audio = (
            f"sine=frequency=440:sample_rate=48000:duration={duration:.3f},"
            f"volume='if(lt(t,{speech_end:.3f}),4,0)':eval=frame"
        )
    else:
        audio = f"anoisesrc=color=pink:amplitude=0.02:sample_rate=48000:duration={duration:.3f}"
    run(
        [
            ffmpeg, "-y", "-hide_banner",
            "-f", "lavfi", "-i", video,
            "-f", "lavfi", "-i", audio,
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-ac", "2", "-shortest", str(dst),
        ]
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate a synthetic demo episode for smoke-testing QA + assembly.")
    parser.add_argument("slug", help="Episode slug, e.g. demo-episode")
    parser.add_argument("--short", action="store_true", help="Use 2-second clips instead of manifest durations (fast)")
    parser.add_argument("--with-pre-videos", action="store_true", help="Create stand-ins for missing assets/pre-videos")
    parser.add_argument("--with-music", action="store_true", help="Create a synthetic music bed in assets/music/")
    args = parser.parse_args()

    ffmpeg = assemble_episode.find_ffmpeg()
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8-sig"))
    raw_dir = STUDIO_ROOT / "episodes" / args.slug / "videos_raw"

    count = 0
    for spec in manifest["shots"]:
        if spec["image_mode"] == "RETIRED_SKIPPED":
            continue
        duration = 2.0 if args.short else float(spec.get("duration_sec") or 6)
        spoken = spec.get("speech_mode") not in SILENT_MODES
        if spec.get("active"):
            make_clip(ffmpeg, raw_dir / f"{spec['shot_id']}.mp4", duration, 1920, 1080, spoken)
            count += 1
        elif args.with_pre_videos and spec.get("pre_video_path"):
            dst = assemble_episode.resolve_studio_path(spec["pre_video_path"])
            if not dst.exists():
                make_clip(ffmpeg, dst, duration, 1280, 720, spoken=True)
                count += 1

    if args.with_music:
        bed = STUDIO_ROOT / "assets" / "music" / "demo_bed.wav"
        run(
            [
                ffmpeg, "-y", "-hide_banner", "-f", "lavfi",
                "-i", "sine=frequency=220:sample_rate=48000:duration=20,volume=0.2",
                "-ac", "2", str(bed),
            ]
        )

    print(json.dumps({"episode_dir": str(raw_dir.parent), "clips_created": count}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
