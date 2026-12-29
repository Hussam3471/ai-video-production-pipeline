---
name: science-framer
description: Deterministic 3D CGI Animation Production Prompt Architect, Zero-Defect QA Gate, and Multi-Laptop 1080p Google Flow Automation Protocol (v4) for Arabic Science episodes (Hashem, Laila, Commander Rashid, Guard Hazem). Activate whenever converting a Science scenario into the 26 active shot prompts, enforcing Arabic Tashkeel/Tanwin/Identical-Harakah laws, generating frames/1080p videos in Google Flow, running QA, or assembling a 1080p episode.
---

# Science Framer & Multi-Laptop `1080p` Cinema Production Skill (`science_v4` — 0% Error Edition)

This skill governs end-to-end **100% Unattended, Zero-Defect (`0%` Error) `1080p` Production** for **Arabic Science (`مادة العلوم`)** 3D CGI animated episodes inside `flow-science-studio` across one or multiple parallel laptops sharing a single Google AI Ultra account.

## Mandatory Reference Files
Before generating or editing any episode prompts or running Flow automation, ALWAYS load:
1. [shot_manifest.json](../../../config/shot_manifest.json) — Authoritative 31-slot `science_v4` manifest (`26 active 1080p video shots`, **`20` generated image batches** + **`6` non-generated image shots (`1c, 2b, 2d, 11b, 12b, 12c`)** + `4` `assets/pre-videos/` CAS-upscaled to `1080p` + `1` omitted `3b`), per-shot durations (`6s`/`8s`/`10s`), strict duration-matched word ceilings (`6s=11`, `8s=14..15`, `2b=14`, `12b=13`, `10s=16`), and safety/organ locks.
2. [framer_protocol.md](references/framer_protocol.md) — Complete `v4` verbatim English Image & Animation templates, **`no dialogue` lock across ALL 5 silent shots (`3a, 5a, 7b, 9b, 11b`)**, context-aware `reimagined_organ_mode` + Shot `5a` Portal Anti-Hallucination Lock, `1a`/`1b` Child-Safety Zero-Action/Zero-Organ locks, and all **6 Arabic Phonetic Laws**.

## Unattended Zero-Error `1080p` Pipeline (Deliver at Gate 3 Only)

### Stage 1 — Zero-Hallucination Full Episode Prompt Package (`science_v4`)
1. Set `"reimagined_organ_mode": true` in `episodes/<episode_slug>/prompts.json` when inside a human/animal body organ (enforces full biological materiality lock), or `false` for non-biological science topics (space, electricity, weather, physics — while still locking Shot `5a` portal entry to `"visible inside the portal, surrounded by ..."` with zero capitalized `Station`/`Plaza` titles).
2. Generate all **26 active shots** obeying every `science_v4` guarantee:
   - **All 5 Silent Flight Shots (`3a, 5a, 7b, 9b, 11b`):** Omit `"Dialogue:"` completely; end `Action:` with `", no dialogue."` (`3a, 7b, 11b` use `[0-3s]..[3-6s]`).
   - **Duration-Matched Word Ceilings (Zero Cut-Off Words):** `7a, 7c, 9a` max `11` words; `5b, 10a` max `14` words; `1a, 1b, 3c, 4a` max `15` words; `2b` max `14` words (starts with `"أَيُّها المُدير,"`, no `"فرصة"` adjectives); `12b` max `13` words; `2d, 12c, 6a..10c` max `16` words (`12c` bans `"العظيم"` & `"الحكيم"`).
   - **`1a` & `1b`:** Zero body action, zero organ/negative words (`1b` keeps Laila on right side looking left).
   - **`11b`:** Zero image generation (`image_prompt: null`) — directly reuses alternate candidate (`#B`) from `3a`'s `4x` batch.
3. Run `<python_bin> scripts/validate_episode_prompts.py episodes/<episode_slug>/prompts.json --fix-harakat --export-md` until exit code is `0`.

### Stage 2 — Auto-Launch Extension-Free Chrome, Per-Laptop Project Isolation, & 20 Image Batches (`Nano Banana 2.1`, `16:9`, `4x`)
- **Mandatory Step 2.0:** Run `& <python_bin> scripts/ensure_clean_chrome.py --keep-alive` via `run_command` with **`IsDaemon: true`** (`WaitMsBeforeAsync: 3500`) BEFORE calling `list_pages`! This automatically launches and keeps alive a dedicated, extension-free Chrome window (`--disable-extensions`) on `http://127.0.0.1:9333` with its own saved profile (`%LOCALAPPDATA%\FlowScienceStudioChrome`).
- Create a dedicated project on `https://flow.google.com/` named `علوم - <Episode Title> [<COMPUTERNAME>]` and record its `/project/<uuid>` URL in `episodes/<episode_slug>/run_state.json`. Verify `Select project` inside Flow's asset picker always stays on this project.
- Stage clean upload filenames via `<python_bin> scripts/stage_temp_uploads.py <episode_slug>`.
- Generate the **10 Primary** + **10 Directive Edit** batches (`Nano Banana 2.1`, `16:9`, `4x`), build contact sheets via `scripts/build_contact_sheets.ps1`, visually inspect via `read_file`, and save selected frames to `episodes/<episode_slug>/frames/`.

### Stage 3 — 26 Video Generations (`Omni 1.1 Flash`, `x1` Strictly) & `1080p` Upscaled Download
- **Composer Settings:** `Video` -> `Frames` -> **`Omni 1.1 Flash`** -> `16:9` -> `720p` -> **`x1` SINGLE VIDEO ONLY (NEVER `x4`)**.
- Use pure trusted MCP `click` / `fill` / `type_text` and reload the project tab every **4 submissions**.
- **`1080p` Download Rule:** On every completed video card, open its `More options` menu (`⋮` / title menu button with `haspopup="menu"`) -> **`Download`** -> **`1080p`** (`Upscaled (1080p)`). If Flow's upscale modal finishes with only a `"Close"` button without saving, click `"Close"` and click `⋮ -> Download -> 1080p` once more to trigger the cached `1920x1080` download immediately.
- Stage all 26 MP4s via `<python_bin> scripts/stage_downloaded_videos.py episodes/<episode_slug>`.

### Stage 4 — Zero-Defect Pre-Montage QA & `1080p` Broadcast Cinema Montage (Gate 3)
1. Run `<python_bin> scripts/qa_episode_videos.py episodes/<episode_slug>` to verify 0% muted audio, 0% clipped speech tails, 0% black glitches, and `1080p` resolution. Automatically regenerate (`x1`) any shot flagged in `defective_shots` before proceeding!
2. Run `<python_bin> scripts/assemble_episode.py episodes/<episode_slug> --resolution 1080p` (applies speech-band `250Hz–3400Hz` silence trimming, `Lanczos + CAS` `1080p` upscaling on the 4 `pre-videos`, `EBU R128 -16 LUFS` voice normalization, `35ms/55ms` zero-pop audio micro-fades, cinema intro/outro fades, and `256kbps` sidechain-ducked music).
3. Present **Gate 3 (`1080p` Final Cinema Master)** to the user in Arabic!
