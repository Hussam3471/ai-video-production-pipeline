#!/usr/bin/env python3
"""
Automated Zero-Defect Pre-Montage Video & Audio QA Gate (science_v4).

Runs on `episodes/<slug>/videos_raw/*.mp4` BEFORE `assemble_episode.py` to guarantee
a 0% video defect rate:
  1. Verifies all 26 active MP4 files exist, decode cleanly, and match target duration (`6s`/`8s`/`10s`).
  2. Checks video resolution (`1920x1080` expected from Flow 1080p Upscaled download).
  3. Runs `blackdetect` (segments `>= 0.40s`) and flags clips with `>= 0.50s` of black frames.
  4. Runs speech-band (`250Hz–3400Hz`) `volumedetect` on all 21 spoken shots to confirm
     audible voice generation (catches rare muted/silent TTS failures).
  5. Checks the final `0.12s` of spoken single-frame shots (`auto_trim_silence=true`) in the
     speech band + `silencedetect` to catch clipped end-of-shot words (`CLIPPED_SPEECH_TAIL`).

Outputs `episodes/<slug>/export/qa_report.json`.
Exits 0 if `defective_shots` is empty; exits 1 if any shot must be regenerated (`x1`) in Flow.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

STUDIO_ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = STUDIO_ROOT / "config" / "shot_manifest.json"
sys.path.insert(0, str(STUDIO_ROOT / "scripts"))

import assemble_episode  # noqa: E402

MEAN_VOL_RE = re.compile(r"mean_volume:\s*(-?[0-9.]+)\s*dB")
MAX_VOL_RE = re.compile(r"max_volume:\s*(-?[0-9.]+)\s*dB")
BLACK_DUR_RE = re.compile(r"black_duration:\s*([0-9.]+)")
SILENCE_START_RE = re.compile(r"silence_start:\s*([0-9.]+)")
SILENCE_END_RE = re.compile(r"silence_end:\s*([0-9.]+)")


def probe_speech_band_volume(
    ffmpeg_bin: str, clip_path: Path, start_sec: float | None = None
) -> tuple[float | None, float | None]:
    cmd = [ffmpeg_bin, "-hide_banner"]
    if start_sec is not None and start_sec > 0:
        cmd += ["-ss", f"{start_sec:.3f}"]
    cmd += [
        "-i",
        str(clip_path),
        "-af",
        "highpass=f=250,lowpass=f=3400,volumedetect",
        "-vn",
        "-f",
        "null",
        "-",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    m_mean = MEAN_VOL_RE.search(proc.stderr)
    m_max = MAX_VOL_RE.search(proc.stderr)
    mean_v = float(m_mean.group(1)) if m_mean else None
    max_v = float(m_max.group(1)) if m_max else None
    return mean_v, max_v


def probe_black_glitches(ffmpeg_bin: str, clip_path: Path) -> float:
    cmd = [
        ffmpeg_bin,
        "-hide_banner",
        "-i",
        str(clip_path),
        "-vf",
        "blackdetect=d=0.40:pix_th=0.06",
        "-an",
        "-f",
        "null",
        "-",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    durs = [float(x) for x in BLACK_DUR_RE.findall(proc.stderr)]
    return round(sum(durs), 3) if durs else 0.0


def has_trailing_speech_pause(ffmpeg_bin: str, clip_path: Path, duration: float) -> bool:
    cmd = [
        ffmpeg_bin,
        "-hide_banner",
        "-i",
        str(clip_path),
        "-af",
        "highpass=f=250,lowpass=f=3400,silencedetect=noise=-25dB:d=0.14",
        "-vn",
        "-f",
        "null",
        "-",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    starts = [float(x) for x in SILENCE_START_RE.findall(proc.stderr)]
    ends = [float(x) for x in SILENCE_END_RE.findall(proc.stderr)]
    if not starts:
        return False
    return (len(starts) > len(ends)) or bool(ends and (duration - ends[-1]) <= 0.12)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run automated Video & Audio QA on 26 raw Flow clips.")
    parser.add_argument("episode_dir", type=Path, help="Path to episodes/<slug>")
    parser.add_argument(
        "--require-1080p",
        action="store_true",
        help="Treat <1080p raw clips as hard QA failure rather than warning (default warns since assembler CAS-upscales)",
    )
    args = parser.parse_args()
    assemble_episode.configure_stdout()

    ep_dir = assemble_episode.resolve_studio_path(args.episode_dir)
    if not ep_dir.is_dir():
        print(f"ERROR: Episode directory not found: {ep_dir}", file=sys.stderr)
        return 2
    raw_dir = ep_dir / "videos_raw"
    export_dir = ep_dir / "export"
    export_dir.mkdir(parents=True, exist_ok=True)

    ffmpeg_bin = assemble_episode.find_ffmpeg()
    manifest: dict[str, Any] = json.loads(MANIFEST_PATH.read_text(encoding="utf-8-sig"))
    active_specs = [s for s in manifest["shots"] if s.get("active")]

    clip_reports: list[dict[str, Any]] = []
    defective_shots: list[dict[str, Any]] = []
    resolution_warnings: list[str] = []

    for spec in active_specs:
        sid = spec["shot_id"]
        expected_dur = float(spec["duration_sec"])
        speech_mode = spec["speech_mode"]
        is_spoken = speech_mode not in {"silent", "silent_no_dialogue_tag"}
        mp4 = raw_dir / f"{sid}.mp4"

        issues: list[str] = []
        warnings: list[str] = []

        if not mp4.exists() or mp4.stat().st_size < 50_000:
            issues.append("MISSING_OR_EMPTY_MP4")
            defective_shots.append({"shot_id": sid, "issues": issues})
            clip_reports.append({"shot_id": sid, "status": "FAIL", "issues": issues})
            continue

        try:
            dur, has_audio, width, height = assemble_episode.inspect_media(ffmpeg_bin, mp4)
        except Exception as exc:
            issues.append(f"CORRUPT_MEDIA: {exc}")
            defective_shots.append({"shot_id": sid, "issues": issues})
            clip_reports.append({"shot_id": sid, "status": "FAIL", "issues": issues})
            continue

        if abs(dur - expected_dur) > 1.2:
            issues.append(f"DURATION_MISMATCH(actual={dur:.2f}s, expected={expected_dur:.1f}s)")

        is_1080p = width >= 1920 and height >= 1080
        if not is_1080p:
            msg = f"{sid}: {width}x{height} (expected 1920x1080)"
            resolution_warnings.append(msg)
            if args.require_1080p:
                issues.append(f"LOW_RESOLUTION({width}x{height})")
            else:
                warnings.append(f"Will be Lanczos+CAS upscaled to 1920x1080 during assembly ({width}x{height})")

        # Black-frame render glitch check (skip 1c swirl / 12c if brief, threshold >= 0.40s)
        black_sec = probe_black_glitches(ffmpeg_bin, mp4)
        if black_sec >= 0.50:
            issues.append(f"BLACK_GLITCH_DETECTED({black_sec:.2f}s)")

        mean_vol, max_vol = (None, None)
        tail_mean_vol = None

        if is_spoken:
            if not has_audio:
                issues.append("MISSING_AUDIO_STREAM")
            else:
                mean_vol, max_vol = probe_speech_band_volume(ffmpeg_bin, mp4)
                if max_vol is None or max_vol < -28.0 or (mean_vol is not None and mean_vol < -48.0):
                    issues.append(f"MUTED_OR_SILENT_SPEECH(mean={mean_vol}dB, max={max_vol}dB)")
                elif spec.get("auto_trim_silence"):
                    # Check if speech was violently cut mid-word at the exact end of the clip
                    has_pause = has_trailing_speech_pause(ffmpeg_bin, mp4, dur)
                    if not has_pause:
                        tail_mean_vol, tail_max_vol = probe_speech_band_volume(
                            ffmpeg_bin, mp4, start_sec=max(0.0, dur - 0.12)
                        )
                        if tail_mean_vol is not None and tail_mean_vol > -16.5 and (tail_max_vol if tail_max_vol is not None else -99.0) > -11.0:
                            issues.append(
                                f"CLIPPED_SPEECH_TAIL(last_120ms_mean={tail_mean_vol:.1f}dB — regenerate x1 or shorten speech)"
                            )

        status = "FAIL" if issues else "PASS"
        if issues:
            defective_shots.append({"shot_id": sid, "issues": issues})

        clip_reports.append(
            {
                "shot_id": sid,
                "status": status,
                "resolution": f"{width}x{height}",
                "is_1080p": is_1080p,
                "duration_sec": round(dur, 3),
                "expected_duration_sec": expected_dur,
                "speech_band_mean_db": mean_vol,
                "speech_band_max_db": max_vol,
                "tail_120ms_mean_db": tail_mean_vol,
                "black_seconds": black_sec,
                "issues": issues,
                "warnings": warnings,
            }
        )

    summary = {
        "overall_status": "PASS" if not defective_shots else "FAIL_REGENERATE_REQUIRED",
        "checked_clips": len(clip_reports),
        "native_1080p_count": sum(1 for c in clip_reports if c.get("is_1080p")),
        "defective_count": len(defective_shots),
        "defective_shots": defective_shots,
        "resolution_warnings": resolution_warnings,
        "clips": clip_reports,
    }

    report_path = export_dir / "qa_report.json"
    report_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(
        json.dumps(
            {
                "overall_status": summary["overall_status"],
                "checked_clips": summary["checked_clips"],
                "native_1080p_count": summary["native_1080p_count"],
                "defective_shots": defective_shots,
                "resolution_warnings_count": len(resolution_warnings),
                "qa_report": str(report_path),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0 if not defective_shots else 1


if __name__ == "__main__":
    raise SystemExit(main())
