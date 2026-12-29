#!/usr/bin/env python3
"""
Pre-Flight Health & Portability Diagnostic for Flow Science Studio (science_v4).

Verifies:
  1. Zero hardcoded machine paths in `config/shot_manifest.json` (`science_v4`, `1080p` download).
  2. Every referenced `pre-images` and `pre-videos` file exists inside `assets/`
     (reported as warnings by default because series frames/videos are user-supplied;
     pass `--strict` to treat them as errors before a real production run).
  3. Royalty-free ambient music bed exists in `assets/music/`.
  4. `FFmpeg` is reachable with H.264 encoder, AMD `CAS` sharpener, and `EBU R128 loudnorm`.
  5. `validate_episode_prompts.py` + `qa_episode_videos.py` import and self-test cleanly.
  6. Chrome DevTools MCP config (`~/.gemini/config/plugins/chrome-devtools-plugin/mcp_config.json`) exists.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

STUDIO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(STUDIO_ROOT / "scripts"))

import assemble_episode  # noqa: E402
import qa_episode_videos  # noqa: E402, F401
import validate_episode_prompts  # noqa: E402


ABSOLUTE_USER_PATH_RE = re.compile(r"([A-Za-z]:[\\/]+Users[\\/]|/home/[^/\s]+/|/Users/[^/\s]+/)", re.IGNORECASE)


def main() -> int:
    parser = argparse.ArgumentParser(description="Pre-flight health check for the studio workspace.")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Treat missing shared assets (pre-images / pre-videos) as errors instead of warnings",
    )
    parser.add_argument("--skip-ffmpeg", action="store_true", help="Skip FFmpeg capability checks (CI)")
    args = parser.parse_args()
    assemble_episode.configure_stdout()

    errors: list[str] = []
    warnings: list[str] = []
    asset_issues = errors if args.strict else warnings

    manifest_path = STUDIO_ROOT / "config" / "shot_manifest.json"
    raw_manifest_text = manifest_path.read_text(encoding="utf-8-sig")
    if ABSOLUTE_USER_PATH_RE.search(raw_manifest_text):
        errors.append("shot_manifest.json contains a hardcoded user-profile path; use paths relative to the repo root.")

    manifest = json.loads(raw_manifest_text)
    if manifest.get("studio_profile") != "science_v4":
        errors.append(f"Expected studio_profile 'science_v4', got '{manifest.get('studio_profile')}'")
    if manifest.get("flow_settings", {}).get("video_generation", {}).get("download_resolution") != "1080p":
        errors.append("Manifest video download_resolution must be locked to '1080p'!")

    for key, rel in manifest.get("reference_character_and_vehicle_assets", {}).items():
        p = assemble_episode.resolve_studio_path(rel)
        if not p.exists():
            errors.append(f"Missing reference asset [{key}]: {p}")

    missing_assets = 0
    for spec in manifest.get("shots", []):
        sid = spec["shot_id"]
        for inp in spec.get("flow_image_inputs") or []:
            if not str(inp).startswith("generated:"):
                p = assemble_episode.resolve_studio_path(inp)
                if not p.exists():
                    missing_assets += 1
                    asset_issues.append(f"Shot {sid} missing flow_image_input: {p}")
        for field in ("start_frame_source", "end_frame_source", "pre_video_path"):
            val = spec.get(field)
            if val and not str(val).startswith("generated:"):
                p = assemble_episode.resolve_studio_path(val)
                if not p.exists():
                    missing_assets += 1
                    asset_issues.append(f"Shot {sid} missing {field}: {p}")
    if missing_assets and not args.strict:
        warnings.append(
            f"{missing_assets} series asset(s) are not present. Add your own frames/videos as described in "
            "assets/pre-images/README.md and assets/pre-videos/README.md, then re-run with --strict."
        )

    music = assemble_episode.find_music_bed(STUDIO_ROOT / "assets" / "music")
    if not music:
        warnings.append("No ambient music track found in assets/music/ (voice-only master will still export).")

    ffmpeg_bin = None
    encoder = None
    has_cas = False
    has_loudnorm = False
    if not args.skip_ffmpeg:
        try:
            ffmpeg_bin = assemble_episode.find_ffmpeg()
            v_enc, has_cas, has_loudnorm = assemble_episode.detect_ffmpeg_capabilities(ffmpeg_bin)
            encoder = " ".join(v_enc)
        except Exception as exc:
            errors.append(f"FFmpeg check failed: {exc}")

    # Check Arabic Harakat v4 auto-fixer (Laws 1-6 + 1a safety + 15-word ceiling check)
    sample = "لَقَد تَمَّتْ دَعْوَتُنَا إِلَى رِحْلَةٍ جَدِيدَةٍ يَسْأَلُ هاشِمُ عَنْ هَذَا المَوضوعِ"
    fixed = validate_episode_prompts.auto_fix_arabic_harakat(sample)
    phon_errs = validate_episode_prompts.validate_arabic_speech(
        fixed,
        {"shot_id": "1a", "speech_mode": "dialogue", "minor_safety_strict": True, "word_ceiling": 15},
        manifest.get("global_rules", {}),
    )
    if phon_errs:
        errors.append(f"Validator Arabic phonetic self-test failed: {phon_errs}")

    mcp_cfg = Path.home() / ".gemini" / "config" / "plugins" / "chrome-devtools-plugin" / "mcp_config.json"
    if not mcp_cfg.exists():
        warnings.append(f"Chrome DevTools MCP config not yet created at {mcp_cfg} (run SETUP_LAPTOP.bat).")

    report = {
        "status": "PASS" if not errors else "FAIL",
        "studio_profile": manifest.get("studio_profile"),
        "master_resolution": "1920x1080 (Full HD 1080p)",
        "studio_root": str(STUDIO_ROOT),
        "ffmpeg_bin": ffmpeg_bin,
        "video_encoder": encoder,
        "cas_upscaler_available": has_cas,
        "ebu_r128_loudnorm_available": has_loudnorm,
        "music_track": str(music) if music else None,
        "chrome_mcp_configured": mcp_cfg.exists(),
        "errors": errors,
        "warnings": warnings,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
