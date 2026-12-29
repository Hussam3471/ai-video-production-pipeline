# Flow Science Studio (`science_v4`) — Zero-Error `1080p` Multi-Laptop Workspace Rules

Always reply to the user in **Arabic**.

Whenever the user pastes or provides an Arabic **Science (`مادة العلوم`)** episode scenario in this workspace, execute the **100% Unattended Zero-Error `1080p` Production Pipeline** automatically — **DO NOT pause for human approval at Gate 1 (Prompts) or Gate 2 (Storyboard)**. Stop ONLY at **Gate 3 (Final `1080p` Cinema Master Delivery)** (or if Google Flow shows a sign-in screen on a brand-new laptop requiring a one-time login).

## 0. Automatic Clean Extension-Free Browser Launch (MANDATORY FIRST ACTION)
- Before calling ANY `chrome-devtools` MCP tool (`list_pages`, `new_page`, etc.), ALWAYS launch/check the clean Studio Chrome daemon using `run_command` with **`IsDaemon: true`** (`WaitMsBeforeAsync: 3500`):
  `& <python_bin> scripts/ensure_clean_chrome.py --keep-alive`
- This automatically opens (and keeps alive across the entire episode!) a dedicated, completely isolated Google Chrome window on `http://127.0.0.1:9333` with **`--disable-extensions`** (100% ZERO browser extensions — Grammarly and all DOM-modifying extensions are completely disabled!) and a persistent profile at `%LOCALAPPDATA%\FlowScienceStudioChrome`, leaving the user's personal Chrome untouched.

## 1. Local Binary, Path, & Crash-Resume Checkpoint Rules
- **Zero Hardcoded Paths:** All shared assets live inside `assets/pre-images/`, `assets/pre-videos/`, and `assets/music/`.
- Read `config/local_env.json` (created by `SETUP_LAPTOP.bat` / `setup_laptop.ps1`) for `python_bin`, `ffmpeg_bin`, and optional `shared_export_dir`.
- **Crash-Resume Checkpoint (`episodes/<slug>/run_state.json`):** Keep `run_state.json` updated with `project_url`, `completed_image_batches`, `selected_frames_done`, `submitted_video_shots`, and `downloaded_1080p_shots`. If an episode folder already has `run_state.json`, resume directly from the first incomplete step inside that exact `project_url` without re-spending credits!

## 2. Shared Google AI Ultra Account — Multi-Laptop Isolation Protocol (CRITICAL)
Multiple laptops run independent episodes concurrently on the **same Google AI Ultra account** (`https://flow.google.com/`). Enforce strict isolation:
1. **Dedicated Project Per Laptop & Episode:** Click `New project` on `https://flow.google.com/` and rename it immediately to `علوم - <Arabic Episode Title> [<COMPUTERNAME>]`. Record its `https://flow.google.com/project/<uuid>` URL in `episodes/<slug>/run_state.json`.
2. **Never Cross Projects:** Only navigate, reload, generate, and download inside this laptop's `/project/<uuid>` URL. Inside Flow's `Select a frame image` / `Add ingredients` dialog, verify the `Select project` combobox stays pinned to this laptop's project name.
3. **Pure Trusted CDP Input Only:** Use `chrome-devtools-plugin_chrome-devtools` (`click`, `fill`, `type_text`, `upload_file`, `press_key`, `navigate_page`) exclusively for UI actions. **NEVER** execute synthetic `.click()` or `dispatchEvent` inside `evaluate_script` (`evaluate_script` is strictly read-only).
4. **Preventive Reload & Concurrency Backoff:** Reload the project tab (`navigate_page` with `type="reload"`) after every **4 video submissions**. If concurrent laptops trigger a temporary rate toast, wait `30 seconds`, reload once, and retry cleanly. Never attempt to bypass CAPTCHAs or access controls; pause and notify the user in Arabic if a real verification or sign-in gate appears.

## 3. Zero-Error (`0%` Defect) `1080p` Execution Sequence
1. **Load Specs First:** Read `.agents/skills/science-framer/SKILL.md`, `config/shot_manifest.json`, and `.agents/skills/science-framer/references/framer_protocol.md`.
2. **Stage 1 — Validated `science_v4` Prompts (`0` Errors Mandatory):**
   - Set `"reimagined_organ_mode": true` in `episodes/<slug>/prompts.json` when inside a biological organ (enforces biological materiality lock), or `false` for non-biological science topics (space, electricity, weather, physics — while still locking Shot `5a`'s portal entry to `"visible inside the portal, surrounded by ..."` without capitalized `Station`/`Plaza` titles).
   - Enforce all `science_v4` locks:
     - **All 5 Silent Flight Shots (`3a, 5a, 7b, 9b, 11b`):** Omit `"Dialogue:"` completely and end `Action:` with `", no dialogue."` (`3a, 7b, 11b` use `[0-3s]..[3-6s]`).
     - **Safe Duration Word Ceilings (Zero Clipped Speech):** `6s` shots (`7a, 7c, 9a`) max `11` words; `8s` shots (`1a, 1b, 3c, 4a`) max `15` words (`5b, 10a` max `14`); `10s` shots (`2b` max `14`, `12b` max `13`, `2d/12c/B-Roll` max `16`).
     - **`1a`/`1b` Child Safety:** Static standing/speaking only; zero organ or negative words.
     - **`11b`:** Zero image generation — reuses best alternate candidate (`#B`) from `3a`'s `4x` batch.
   - Run `<python_bin> scripts/validate_episode_prompts.py episodes/<slug>/prompts.json --fix-harakat --export-md` until exit code is `0`.
3. **Stage 2 — Auto-Launch Clean Chrome, 20 Image Batches (`Nano Banana 2.1`, `16:9`, `4x`), & Frame Selection:**
   - Run `& <python_bin> scripts/ensure_clean_chrome.py --keep-alive` (`IsDaemon: true`) so the clean, extension-free Chrome window opens and stays running automatically on `http://127.0.0.1:9333`!
   - Stage clean upload filenames via `<python_bin> scripts/stage_temp_uploads.py <slug>`.
   - Generate all **10 Primary** + **10 Directive Edit** batches (`Nano Banana 2.1`, `16:9`, `4x`), render labeled contact sheets via `powershell -ExecutionPolicy Bypass -File scripts/build_contact_sheets.ps1 -EpisodeDir episodes/<slug>`, inspect every sheet via `read_file`, and save selected frames to `episodes/<slug>/frames/` (`1b` on right side looking left; `3a` yields both `3a` `#A` and `11b` `#B`).
4. **Stage 3 — 26 Video Generations (`Omni 1.1 Flash`, `16:9`, `720p`, STRICTLY `x1`) & `1080p` Download:**
   - **Model Selection:** In `Settings trigger`, strictly select **`Video` -> `Frames` -> `Omni 1.1 Flash` -> `16:9` -> `720p` -> `x1`**. **NEVER select `x4` for videos!**
   - Submit all 26 shots grouped by duration (`6s` -> `8s` -> `10s`), reloading every 4 submissions.
   - **MANDATORY `1080p` DOWNLOAD PROTOCOL:** Do NOT click the quick 1-click `Download` button (which downloads `720p`). Instead, on each completed video card, click its `More options` menu button (`⋮` / title button with `haspopup="menu"`) -> **`Download`** -> **`1080p`** (or **`Upscaled (1080p)`**), and wait ~10–20s for Google Flow's server-side `1080p` upscale download to land in `%USERPROFILE%\Downloads`.
     - *Recovery for Flow's `"Close"` Popup Quirk:* If the upscale modal finishes showing only a `"Close"` button without saving the file, click `"Close"` and click `⋮ -> Download -> 1080p` once more — because the `1080p` file is now cached server-side, the 2nd click triggers an immediate download!
   - Stage all 26 clips into `episodes/<slug>/videos_raw/` and verify via `<python_bin> scripts/stage_downloaded_videos.py episodes/<slug>`.
5. **Stage 4 — Automated Zero-Defect Video/Audio QA Gate & `1080p` Cinema Montage (Gate 3):**
   - **Mandatory Pre-Montage QA:** Run `<python_bin> scripts/qa_episode_videos.py episodes/<slug>`.
   - If `defective_shots` is non-empty (`MUTED_OR_SILENT_SPEECH`, `CLIPPED_SPEECH_TAIL`, `BLACK_GLITCH_DETECTED`, or `DURATION_MISMATCH`), automatically regenerate ONLY the flagged shot(s) (`x1`) in Flow (tightening Arabic word count by 2 words if `CLIPPED_SPEECH_TAIL` occurred), re-download at **`1080p`**, and re-run `qa_episode_videos.py` until `overall_status == "PASS"` (`0` defects)!
   - Run `<python_bin> scripts/assemble_episode.py episodes/<slug> --resolution 1080p` to render the broadcast-mastered Full HD `1920x1080` (`EBU R128 -16 LUFS` + `Lanczos + CAS` upscaled `pre-videos` + de-clicked cuts + sidechain-ducked ambient music) `export/episode_final_master.mp4`.
   - Deliver the **Gate 3 `1080p` Final Summary** in Arabic with clickable `file:///` links!
