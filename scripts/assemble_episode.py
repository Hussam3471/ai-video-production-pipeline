#!/usr/bin/env python3
"""
Flow Science Studio (science_v4) — 1080p Full HD Cinema Assembler, Broadcast EBU R128
Audio Mastering Engine, Smart Speech-Band Trimmer, & Single-Shot Hot-Swapper.

Pro Cinema Pipeline:
  1. Verifies all 30 timeline clips (26 active generated MP4s in `episodes/<slug>/videos_raw/`
     + 4 reusable pre-videos in `assets/pre-videos/`; skips retired `3b`).
  2. Runs speech-band (`250Hz–3400Hz`) `silencedetect` on spoken single-frame shots
     (`auto_trim_silence=true`) to cut post-dialogue staring while keeping a natural `0.38s`
     breathing tail.
  3. Renders crisp Full HD `1920x1080` (`24fps`, `BT.709`, high-bitrate `10M–14M`) normalized clips:
     - Native `1920x1080` Flow downloads retain 1:1 pixel sharpness.
     - `1280x720` `pre-videos` (`2a, 2c, 2e, 12a`) are cinema-upscaled via `Lanczos` + AMD `CAS`
       Contrast Adaptive Sharpening (`cas=strength=0.45`) for seamless visual parity.
     - Applies smooth cinema video fade-in (`0.45s`) on Shot `1a` and fade-to-black (`0.85s`) on `12c`.
  4. Broadcast Audio Mastering (`48kHz`, `256kbps` AAC Stereo):
     - Spoken shots: rumble filter (`highpass=f=65`) + EBU R128 loudness normalization
       (`loudnorm=I=-16:TP=-1.5:LRA=9`) so all voices & B-Roll voiceovers match seamlessly!
     - Silent flight shots: balanced ambient SFX (`-23 LUFS` target) + zero-click `35ms/55ms`
       `afade` head/tail envelopes on every clip so hard cuts NEVER pop or click!
  5. Supports `--only-shot <shot_id>` for 8-second Single-Shot Hot-Swap re-assembly, and
     automatically copies finished `1080p` masters to `shared_export_dir` if configured in `local_env.json`.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

STUDIO_ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = STUDIO_ROOT / "config" / "shot_manifest.json"
LOCAL_ENV_PATH = STUDIO_ROOT / "config" / "local_env.json"
DEFAULT_MUSIC_DIR = STUDIO_ROOT / "assets" / "music"

FALLBACK_FFMPEG_PATHS = [
    Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Links" / "ffmpeg.exe",
    Path(r"C:\ProgramData\chocolatey\bin\ffmpeg.exe"),
    Path(r"C:\ffmpeg\bin\ffmpeg.exe"),
    Path("/usr/bin/ffmpeg"),
    Path("/usr/local/bin/ffmpeg"),
    Path("/opt/homebrew/bin/ffmpeg"),
]

DURATION_RE = re.compile(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)")
VIDEO_DIM_RE = re.compile(r"Video:.*?\b(\d{3,5})x(\d{3,5})\b")
SILENCE_START_RE = re.compile(r"silence_start:\s*([0-9.]+)")
SILENCE_END_RE = re.compile(r"silence_end:\s*([0-9.]+)")
MAX_VOL_RE = re.compile(r"max_volume:\s*(-?[0-9.]+)\s*dB")


def resolve_studio_path(raw_path: str | Path) -> Path:
    p = Path(raw_path)
    if p.is_absolute():
        return p
    return (STUDIO_ROOT / p).resolve()


def configure_stdout() -> None:
    """Force UTF-8 console output so Arabic text never crashes piped/redirected runs on Windows."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def load_local_env() -> dict[str, Any]:
    if LOCAL_ENV_PATH.exists():
        try:
            # utf-8-sig: Windows PowerShell 5.1 `Set-Content -Encoding UTF8` writes a BOM.
            return json.loads(LOCAL_ENV_PATH.read_text(encoding="utf-8-sig"))
        except Exception:
            return {}
    return {}


def find_ffmpeg() -> str:
    cfg = load_local_env()
    cfg_bin = cfg.get("ffmpeg_bin")
    if cfg_bin and Path(cfg_bin).exists():
        return str(cfg_bin)
    env_bin = os.environ.get("FFMPEG_BIN")
    if env_bin and Path(env_bin).exists():
        return env_bin
    which_bin = shutil.which("ffmpeg")
    if which_bin:
        return which_bin
    for candidate in FALLBACK_FFMPEG_PATHS:
        if str(candidate) and candidate.exists():
            return str(candidate)
    winget_pkgs = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Packages"
    if winget_pkgs.exists():
        matches = sorted(winget_pkgs.glob("**/ffmpeg.exe"))
        if matches:
            return str(matches[-1])
    try:
        import imageio_ffmpeg  # type: ignore

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        pass
    raise FileNotFoundError(
        "FFmpeg executable not found. Run SETUP_LAPTOP.bat, set FFMPEG_BIN, or install FFmpeg "
        "(Windows: 'winget install Gyan.FFmpeg', macOS: 'brew install ffmpeg', Linux: 'apt install ffmpeg')."
    )


def encoder_works(ffmpeg_bin: str, encoder: str) -> bool:
    """Run a tiny test encode. Full FFmpeg builds list hardware encoders (nvenc/qsv/amf) even on
    machines without the matching GPU, so being listed in `-encoders` is not enough."""
    proc = subprocess.run(
        [
            ffmpeg_bin, "-hide_banner", "-loglevel", "error",
            "-f", "lavfi", "-i", "color=c=black:s=256x144:r=24:d=0.2",
            "-c:v", encoder, "-pix_fmt", "yuv420p", "-f", "null", "-",
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return proc.returncode == 0


def detect_ffmpeg_capabilities(ffmpeg_bin: str) -> tuple[list[str], bool, bool]:
    """Return (video_encoder_args_1080p, has_cas_filter, has_loudnorm_filter)."""
    proc_enc = subprocess.run(
        [ffmpeg_bin, "-hide_banner", "-encoders"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    out_enc = proc_enc.stdout + "\n" + proc_enc.stderr

    color_tags = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]
    def usable(name: str) -> bool:
        return name in out_enc and encoder_works(ffmpeg_bin, name)

    if usable("h264_nvenc"):
        v_enc = [
            "-c:v",
            "h264_nvenc",
            "-preset",
            "p6",
            "-cq",
            "18",
            "-b:v",
            "10M",
            "-maxrate",
            "14M",
            "-bufsize",
            "20M",
            "-pix_fmt",
            "yuv420p",
        ] + color_tags
    elif "libx264" in out_enc:  # software encoder: always usable when compiled in
        v_enc = ["-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p"] + color_tags
    elif usable("h264_qsv"):
        v_enc = ["-c:v", "h264_qsv", "-global_quality", "18", "-b:v", "10M", "-pix_fmt", "yuv420p"] + color_tags
    elif usable("h264_amf"):
        v_enc = ["-c:v", "h264_amf", "-b:v", "10M", "-pix_fmt", "yuv420p"] + color_tags
    else:
        v_enc = ["-c:v", "h264_mf", "-b:v", "10M", "-pix_fmt", "yuv420p"] + color_tags

    proc_flt = subprocess.run(
        [ffmpeg_bin, "-hide_banner", "-filters"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    out_flt = proc_flt.stdout + "\n" + proc_flt.stderr
    has_cas = bool(re.search(r"\bcas\b", out_flt))
    has_loudnorm = bool(re.search(r"\bloudnorm\b", out_flt))
    return v_enc, has_cas, has_loudnorm


def inspect_media(ffmpeg_bin: str, path: Path) -> tuple[float, bool, int, int]:
    """Return (duration_seconds, has_audio_stream, width, height) using `ffmpeg -i` stderr."""
    proc = subprocess.run(
        [ffmpeg_bin, "-hide_banner", "-i", str(path)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    info = proc.stderr
    m = DURATION_RE.search(info)
    if not m:
        raise RuntimeError(f"Could not parse media duration for {path}:\n{info}")
    hrs, mins, secs = int(m.group(1)), int(m.group(2)), float(m.group(3))
    duration = hrs * 3600 + mins * 60 + secs
    has_audio = "Audio:" in info
    m_dim = VIDEO_DIM_RE.search(info)
    width = int(m_dim.group(1)) if m_dim else 1920
    height = int(m_dim.group(2)) if m_dim else 1080
    return duration, has_audio, width, height


def probe_clip_max_volume(ffmpeg_bin: str, path: Path) -> float:
    proc = subprocess.run(
        [ffmpeg_bin, "-hide_banner", "-i", str(path), "-af", "volumedetect", "-vn", "-f", "null", "-"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    m = MAX_VOL_RE.search(proc.stderr)
    return float(m.group(1)) if m else -91.0


def detect_trailing_speech_cutoff(
    ffmpeg_bin: str,
    clip_path: Path,
    duration: float,
    noise_db: float = -26.0,
    min_silence_sec: float = 0.42,
    tail_pad_sec: float = 0.38,
    min_keep_sec: float = 2.5,
) -> float:
    """
    Detect dead silence at the tail after speech finishes inside the human speech band
    (250Hz-3400Hz) so vehicle/room hum never masks post-dialogue staring.
    """
    proc = subprocess.run(
        [
            ffmpeg_bin,
            "-hide_banner",
            "-i",
            str(clip_path),
            "-af",
            f"highpass=f=250,lowpass=f=3400,silencedetect=noise={noise_db}dB:d={min_silence_sec}",
            "-vn",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    stderr = proc.stderr
    starts = [float(x) for x in SILENCE_START_RE.findall(stderr)]
    ends = [float(x) for x in SILENCE_END_RE.findall(stderr)]

    if not starts:
        return duration

    last_start = starts[-1]
    reaches_eof = (len(starts) > len(ends)) or bool(ends and (duration - ends[-1]) <= 0.18)
    if not reaches_eof or last_start < 1.2:
        return duration

    target = max(min_keep_sec, min(duration, round(last_start + tail_pad_sec, 3)))
    if (duration - target) < 0.25:
        return duration
    return target


def normalize_and_trim_clip(
    ffmpeg_bin: str,
    v_enc_args: list[str],
    has_cas: bool,
    has_loudnorm: bool,
    src_path: Path,
    dst_path: Path,
    target_duration: float,
    has_audio: bool,
    src_w: int,
    src_h: int,
    target_w: int,
    target_h: int,
    is_spoken: bool,
    is_first_clip: bool,
    is_last_clip: bool,
    fps: int = 24,
) -> None:
    # 1. Cinema Video Filter Chain (Native 1080p passthrough OR Lanczos + CAS Upscale from 720p)
    vf_parts: list[str] = []
    needs_upscale = src_w < target_w or src_h < target_h
    if src_w == target_w and src_h == target_h:
        vf_parts.append("setsar=1")
    else:
        vf_parts.append(
            f"scale={target_w}:{target_h}:force_original_aspect_ratio=decrease:flags=lanczos,"
            f"pad={target_w}:{target_h}:(ow-iw)/2:(oh-ih)/2,setsar=1"
        )
        if needs_upscale:
            if has_cas:
                vf_parts.append("cas=strength=0.45")
            else:
                vf_parts.append("unsharp=5:5:0.50:5:5:0.0")

    vf_parts.append(f"fps={fps}")
    if is_first_clip:
        vf_parts.append("fade=t=in:st=0:d=0.45")
    if is_last_clip and target_duration > 1.5:
        vf_parts.append(f"fade=t=out:st={max(0.0, target_duration - 0.85):.3f}:d=0.85")
    vf_chain = ",".join(vf_parts)

    # 2. Broadcast Studio Audio Mastering Chain (EBU R128 + Zero-Click Micro-Fades)
    fade_out_st = max(0.0, target_duration - 0.055)
    declick_fades = f"afade=t=in:st=0:d=0.035,afade=t=out:st={fade_out_st:.3f}:d=0.055"

    cmd = [ffmpeg_bin, "-y", "-hide_banner", "-i", str(src_path)]
    use_synth_silence = not has_audio
    if has_audio:
        max_v = probe_clip_max_volume(ffmpeg_bin, src_path)
        if max_v <= -65.0:
            use_synth_silence = True

    if use_synth_silence:
        cmd += ["-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000"]

    cmd += ["-t", f"{target_duration:.3f}", "-vf", vf_chain] + v_enc_args

    if not use_synth_silence:
        af_parts = ["aresample=48000", "aformat=channel_layouts=stereo", "highpass=f=65"]
        if has_loudnorm:
            if is_spoken:
                af_parts.append("loudnorm=I=-16:TP=-1.5:LRA=9")
            else:
                af_parts.append("loudnorm=I=-23:TP=-2.0:LRA=11")
        else:
            af_parts.append("alimiter=limit=0.92")
        af_parts.append(declick_fades)
        cmd += ["-af", ",".join(af_parts), "-ar", "48000", "-ac", "2", "-c:a", "aac", "-b:a", "256k"]
    else:
        cmd += [
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-c:a",
            "aac",
            "-b:a",
            "256k",
            "-shortest",
        ]

    cmd += ["-movflags", "+faststart", str(dst_path)]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg 1080p cinema normalization failed on {src_path}:\n{proc.stderr}")


def mix_background_music(
    ffmpeg_bin: str,
    voice_master: Path,
    music_track: Path,
    final_master: Path,
    total_duration: float,
    music_volume: float = 0.19,
) -> None:
    """
    Loop royalty-free music bed across the episode, apply smooth cinema fade-in/out,
    sidechain-duck smoothly under Arabic speech, and protect final master true peaks.
    """
    fade_out_start = max(0.0, total_duration - 2.6)
    filter_complex = (
        f"[0:a]asplit=2[vo_main][vo_sc];"
        f"[1:a]aresample=48000,aformat=channel_layouts=stereo,"
        f"volume={music_volume:.3f},"
        f"afade=t=in:st=0:d=1.6,"
        f"afade=t=out:st={fade_out_start:.3f}:d=2.6[bgm_bed];"
        f"[bgm_bed][vo_sc]sidechaincompress=threshold=0.022:ratio=6.5:attack=45:release=620[bgm_ducked];"
        f"[vo_main][bgm_ducked]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,"
        f"alimiter=limit=0.95[a_out]"
    )
    cmd = [
        ffmpeg_bin,
        "-y",
        "-hide_banner",
        "-i",
        str(voice_master),
        "-stream_loop",
        "-1",
        "-i",
        str(music_track),
        "-filter_complex",
        filter_complex,
        "-map",
        "0:v:0",
        "-map",
        "[a_out]",
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "256k",
        "-movflags",
        "+faststart",
        "-t",
        f"{total_duration:.3f}",
        str(final_master),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg sidechain music mix failed:\n{proc.stderr}")


def find_music_bed(music_dir: Path) -> Path | None:
    if not music_dir.exists():
        return None
    for ext in ("*.mp3", "*.wav", "*.m4a", "*.ogg", "*.flac"):
        matches = sorted(music_dir.glob(ext))
        if matches:
            return matches[0]
    return None


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Assemble Flow Science episode in Full HD 1080p with EBU R128 audio, CAS upscaling, & ducked music"
    )
    parser.add_argument("episode_dir", type=Path, help="Path to episodes/<slug>")
    parser.add_argument(
        "--resolution",
        choices=["1080p", "720p"],
        default="1080p",
        help="Master export resolution (default: 1080p / 1920x1080)",
    )
    parser.add_argument(
        "--only-shot",
        type=str,
        default=None,
        help="Single-Shot Hot-Swap: re-process ONLY this shot_id (e.g. 8a) and re-mux master in ~8s",
    )
    parser.add_argument("--tail-pad", type=float, default=0.38, help="Breathing buffer (sec) after speech ends (default: 0.38)")
    parser.add_argument("--noise-db", type=float, default=-26.0, help="Speech-band silence threshold in dB (default: -26.0)")
    parser.add_argument("--no-trim", action="store_true", help="Disable smart speech-tail silence trimming")
    parser.add_argument("--music", type=Path, default=None, help="Explicit background music file")
    parser.add_argument("--music-vol", type=float, default=0.19, help="Base background music gain before ducking (default: 0.19)")
    parser.add_argument("--copy-to", type=Path, default=None, help="Optional central folder to copy finished master MP4")
    args = parser.parse_args()
    configure_stdout()

    target_w, target_h = (1920, 1080) if args.resolution == "1080p" else (1280, 720)

    ffmpeg_bin = find_ffmpeg()
    v_enc_args, has_cas, has_loudnorm = detect_ffmpeg_capabilities(ffmpeg_bin)
    manifest: dict[str, Any] = json.loads(MANIFEST_PATH.read_text(encoding="utf-8-sig"))

    if args.only_shot and args.only_shot not in {s["shot_id"] for s in manifest["shots"]}:
        print(f"ERROR: --only-shot '{args.only_shot}' is not a shot_id in {MANIFEST_PATH.name}", file=sys.stderr)
        return 2

    ep_dir = resolve_studio_path(args.episode_dir)
    if not ep_dir.is_dir():
        print(f"ERROR: Episode directory not found: {ep_dir}", file=sys.stderr)
        return 2
    raw_dir = ep_dir / "videos_raw"
    export_dir = ep_dir / "export"
    trimmed_dir = export_dir / "trimmed_clips"
    trimmed_dir.mkdir(parents=True, exist_ok=True)

    # 1. Verify all 30 timeline clips exist before processing
    timeline_items: list[tuple[int, dict[str, Any], Path]] = []
    missing: list[str] = []
    seq_num = 0
    for spec in manifest["shots"]:
        if spec["image_mode"] == "RETIRED_SKIPPED":
            continue
        seq_num += 1
        if not spec["active"]:
            clip_path = resolve_studio_path(spec["pre_video_path"])
        else:
            clip_path = (raw_dir / f"{spec['shot_id']}.mp4").resolve()
        if not clip_path.exists():
            missing.append(f"{spec['shot_id']} -> {clip_path}")
        else:
            timeline_items.append((seq_num, spec, clip_path))

    if missing:
        print("ERROR: Missing required video clips:", file=sys.stderr)
        for m in missing:
            print(f"  - {m}", file=sys.stderr)
        return 1

    total_clips = len(timeline_items)
    print(f"Using FFmpeg: {ffmpeg_bin}")
    print(
        f"Cinema Master Target: {target_w}x{target_h} @ 24fps | CAS={has_cas} | EBU_R128_Loudnorm={has_loudnorm}"
    )
    print(f"Video encoder args: {' '.join(v_enc_args)}")

    # 2. Trim, CAS-upscale, & loudness-master all 30 clips (or hot-swap a single shot!)
    trim_report: list[dict[str, Any]] = []
    concat_entries: list[str] = []
    total_duration = 0.0

    for idx, spec, src_clip in timeline_items:
        sid = spec["shot_id"]
        out_clip = trimmed_dir / f"{idx:02d}_{sid}.mp4"
        is_spoken = spec.get("speech_mode") not in {"silent", "silent_no_dialogue_tag"}

        # Hot-swap skip if --only-shot is specified and out_clip already exists at target resolution
        if args.only_shot and sid != args.only_shot and out_clip.exists():
            existing_dur, _, ew, eh = inspect_media(ffmpeg_bin, out_clip)
            if ew == target_w and eh == target_h:
                orig_dur, _, sw, sh = inspect_media(ffmpeg_bin, src_clip)
                total_duration += existing_dur
                trim_report.append(
                    {
                        "index": idx,
                        "shot_id": sid,
                        "source": str(src_clip),
                        "source_resolution": f"{sw}x{sh}",
                        "master_resolution": f"{ew}x{eh}",
                        "original_duration_sec": round(orig_dur, 3),
                        "final_duration_sec": round(existing_dur, 3),
                        "trimmed_seconds": max(0.0, round(orig_dur - existing_dur, 3)),
                        "reused_cached_clip": True,
                    }
                )
                safe_concat_path = str(out_clip.resolve()).replace("'", "'\\''")
                concat_entries.append(f"file '{safe_concat_path}'")
                continue

        orig_dur, has_audio, src_w, src_h = inspect_media(ffmpeg_bin, src_clip)
        target_dur = orig_dur

        if (not args.no_trim) and spec.get("auto_trim_silence") and has_audio:
            target_dur = detect_trailing_speech_cutoff(
                ffmpeg_bin,
                src_clip,
                orig_dur,
                noise_db=args.noise_db,
                tail_pad_sec=args.tail_pad,
            )

        normalize_and_trim_clip(
            ffmpeg_bin=ffmpeg_bin,
            v_enc_args=v_enc_args,
            has_cas=has_cas,
            has_loudnorm=has_loudnorm,
            src_path=src_clip,
            dst_path=out_clip,
            target_duration=target_dur,
            has_audio=has_audio,
            src_w=src_w,
            src_h=src_h,
            target_w=target_w,
            target_h=target_h,
            is_spoken=is_spoken,
            is_first_clip=(idx == 1),
            is_last_clip=(idx == total_clips),
        )
        actual_dur, _, out_w, out_h = inspect_media(ffmpeg_bin, out_clip)
        total_duration += actual_dur

        trimmed_diff = round(orig_dur - actual_dur, 3)
        scale_note = "1080p native" if (src_w >= target_w and src_h >= target_h) else f"CAS upscaled {src_w}x{src_h}->{out_w}x{out_h}"
        status_tag = f"trimmed -{trimmed_diff:.2f}s" if trimmed_diff >= 0.2 else "kept full"
        print(
            f"  [{idx:02d}/{total_clips}] Shot {sid:3s}: {orig_dur:5.2f}s -> {actual_dur:5.2f}s ({status_tag} | {scale_note})",
            flush=True,
        )

        trim_report.append(
            {
                "index": idx,
                "shot_id": sid,
                "source": str(src_clip),
                "source_resolution": f"{src_w}x{src_h}",
                "master_resolution": f"{out_w}x{out_h}",
                "original_duration_sec": round(orig_dur, 3),
                "final_duration_sec": round(actual_dur, 3),
                "trimmed_seconds": max(0.0, trimmed_diff),
                "reused_cached_clip": False,
            }
        )
        safe_concat_path = str(out_clip.resolve()).replace("'", "'\\''")
        concat_entries.append(f"file '{safe_concat_path}'")

    (export_dir / "trim_report.json").write_text(
        json.dumps(trim_report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    # 3. Seamless Concatenate into episode_voice_only.mp4
    concat_txt = export_dir / "concat_list.txt"
    concat_txt.write_text("\n".join(concat_entries) + "\n", encoding="utf-8")
    voice_master = export_dir / "episode_voice_only.mp4"

    proc_cat = subprocess.run(
        [
            ffmpeg_bin,
            "-y",
            "-hide_banner",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_txt),
            "-c",
            "copy",
            "-movflags",
            "+faststart",
            str(voice_master),
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc_cat.returncode != 0:
        raise RuntimeError(f"FFmpeg concat failed:\n{proc_cat.stderr}")

    print(f"\nExported {target_w}x{target_h} voice master ({total_duration:.1f}s) -> {voice_master}")
    print(f"Exported {total_clips} normalized {target_w}x{target_h} CapCut-ready clips -> {trimmed_dir}")

    # 4. Cinema Background Music Mix with Sidechain Ducking
    final_output = voice_master
    music_file = args.music or find_music_bed(DEFAULT_MUSIC_DIR)
    if music_file and music_file.exists():
        final_master = export_dir / "episode_final_master.mp4"
        mix_background_music(
            ffmpeg_bin,
            voice_master,
            music_file,
            final_master,
            total_duration=total_duration,
            music_volume=args.music_vol,
        )
        final_output = final_master
        print(f"Exported {target_w}x{target_h} cinema master with ducked music ({music_file.name}) -> {final_master}")
    else:
        print(f"Note: No music file found in {DEFAULT_MUSIC_DIR}; skipped music mix.")

    # 5. Optional Multi-Laptop Central Drop Folder Copy
    local_cfg = load_local_env()
    shared_dir_raw = args.copy_to or local_cfg.get("shared_export_dir")
    if shared_dir_raw:
        shared_dir = Path(shared_dir_raw)
        shared_dir.mkdir(parents=True, exist_ok=True)
        shared_dst = shared_dir / f"{ep_dir.name}_{args.resolution}_master.mp4"
        shutil.copy2(final_output, shared_dst)
        print(f"Copied finished master to central shared folder -> {shared_dst}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
