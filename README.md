# AI Video Production Pipeline

**An AI-agent-orchestrated studio that turns a written episode script into a finished 1080p, broadcast-loudness 3D educational video — prompts, image and video generation, QA and editing included.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![FFmpeg](https://img.shields.io/badge/FFmpeg-EBU%20R128-007808?logo=ffmpeg&logoColor=white)
![Chrome DevTools Protocol](https://img.shields.io/badge/Chrome-CDP%20automation-4285F4?logo=googlechrome&logoColor=white)
![PowerShell](https://img.shields.io/badge/PowerShell-setup-5391FE?logo=powershell&logoColor=white)
![Platform](https://img.shields.io/badge/platform-Windows-0078D6?logo=windows&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

The studio runs inside an AI coding agent (Google **Antigravity**). You paste an Arabic episode
script into the agent's chat; the workspace rules in [`AGENTS.md`](AGENTS.md) and the
[`science-framer`](.agents/skills/science-framer/SKILL.md) skill drive the agent through the
whole pipeline on its own. It writes and validates 26 shot prompts, generates keyframes and clips in
**Google Flow** through a dedicated, extension-free Chrome instance controlled over the Chrome
DevTools Protocol, downloads 1080p upscales, runs automated audio/video QA, regenerates any
defective shot, and assembles a mastered `episode_final_master.mp4`. Several machines can produce
different episodes in parallel on the same Flow account without stepping on each other.

> Screenshots aren't included. The output is a rendered video, and the generated episodes stay
> private. You can reproduce the FFmpeg half of the pipeline with synthetic clips; see
> [Smoke test](#smoke-test-no-flow-account-needed).

---

## Features

- **Agent-driven, unattended production.** `AGENTS.md` defines a staged pipeline with checkpoints
  (`run_state.json`). The agent resumes a crashed run inside the same Flow project, so credits
  aren't spent twice.
- **Deterministic prompt engineering.** `validate_episode_prompts.py` enforces 26-shot structure,
  per-duration word ceilings (so speech never gets clipped), silent-shot rules, camera-lock prefixes,
  continuity and child-safety locks, and six Arabic diacritic (harakat) pronunciation rules. With
  `--fix-harakat` it fixes them in place, and it can export a Markdown review sheet.
- **Isolated browser automation.** `ensure_clean_chrome.py` starts a dedicated Chrome profile on CDP
  port `9333` with every extension disabled and background throttling off. Your personal browser is
  never touched, and the agent drives it with trusted CDP input only.
- **Multi-machine isolation.** Each machine works in its own Flow project, named after the
  `COMPUTERNAME`. The agent reloads preventively every 4 submissions and backs off on rate-limit
  toasts.
- **Automated video QA gate.** `qa_episode_videos.py` checks every clip for duration mismatch,
  black-frame glitches (`blackdetect`), muted speech and clipped final words (speech-band
  `volumedetect` and `silencedetect`). It writes `qa_report.json` and returns a non-zero exit code
  when a shot must be regenerated.
- **Contact sheets for frame selection.** `build_contact_sheets.ps1` renders labeled 2×2 sheets of
  each 4-image batch so the agent can compare the candidates visually.
- **Broadcast-grade assembly.** `assemble_episode.py` does:
  - speech-band silence trimming with a natural breathing tail;
  - Lanczos + AMD CAS upscaling of 720p clips to 1080p;
  - EBU R128 loudness normalization (−16 LUFS for dialogue, −23 LUFS for ambience);
  - 35/55 ms de-click fades on every cut;
  - a looped music bed, sidechain-ducked under the dialogue, behind a true-peak limiter;
  - hardware encoder auto-detection (NVENC / QSV / AMF, falling back to libx264);
  - `--only-shot` hot-swap re-renders that take seconds.
- **One-click machine setup.** `setup_laptop.ps1` installs Python, Node.js, FFmpeg and Chrome via
  `winget`, configures the Chrome DevTools MCP server (backing up any existing config first), writes
  `config/local_env.json` and runs a health check.

## Architecture

```mermaid
flowchart TD
    S["Episode script (pasted in agent chat)"] --> A["Antigravity agent + AGENTS.md rules + science-framer skill"]
    A --> P["Stage 1: prompts.json (26 shots)"]
    P --> V{"validate_episode_prompts.py --fix-harakat"}
    V -- "errors" --> P
    V -- "0 errors" --> C["ensure_clean_chrome.py: isolated Chrome on CDP :9333"]
    C --> U["stage_temp_uploads.py: upload-safe reference images"]
    U --> I["Stage 2: Google Flow image batches (Nano Banana, 4x)"]
    I --> K["build_contact_sheets.ps1, then frame selection"]
    K --> G["Stage 3: Google Flow video generation (Omni Flash, x1)"]
    G --> D["Download Upscaled 1080p, then stage_downloaded_videos.py"]
    D --> Q{"qa_episode_videos.py"}
    Q -- "defective shots" --> G
    Q -- "PASS" --> M["assemble_episode.py: trim, CAS upscale, EBU R128, ducked music"]
    M --> O["export/episode_final_master.mp4 (1920x1080)"]
    O -. "optional" .-> X["shared_export_dir (multi-machine drop folder)"]
    A -. "checkpoint / resume" .-> R[("episodes/slug/run_state.json")]
```

```mermaid
flowchart LR
    subgraph L1["Machine 1"]
        A1["Agent"] --> C1["Studio Chrome :9333"]
    end
    subgraph L2["Machine 2"]
        A2["Agent"] --> C2["Studio Chrome :9333"]
    end
    C1 --> F1["Flow project: Episode A [MACHINE-1]"]
    C2 --> F2["Flow project: Episode B [MACHINE-2]"]
    F1 & F2 --- ACC[("Shared Google Flow account")]
```

## Tech Stack

| Area | Tools |
| --- | --- |
| Orchestration | Google Antigravity agent, workspace rules (`AGENTS.md`), agent skill (`.agents/skills`) |
| Browser automation | Chrome DevTools Protocol, `chrome-devtools-mcp`, isolated Chrome profile |
| Generative AI | Google Flow: Nano Banana (images), Omni Flash (video + speech) |
| Media processing | FFmpeg (`loudnorm`, `cas`, `silencedetect`, `blackdetect`, `sidechaincompress`, NVENC/x264) |
| Scripting | Python 3.10+ (standard library only), PowerShell 5.1 + System.Drawing |
| CI | GitHub Actions: `py_compile`, Ruff, PowerShell parse check, synthetic end-to-end render |

## Getting Started

### Prerequisites

- Windows 10/11. The Python scripts are cross-platform, but setup and contact sheets use PowerShell.
- Python 3.10+, FFmpeg, Google Chrome and Node.js. `SETUP_LAPTOP.bat` installs any that are
  missing via `winget`.
- The [Antigravity](https://antigravity.google) agent and a Google Flow account, for the generative
  stages only.

### Install

```powershell
git clone https://github.com/Hussam3471/ai-video-production-pipeline.git
cd ai-video-production-pipeline
.\SETUP_LAPTOP.bat          # or: powershell -ExecutionPolicy Bypass -File setup_laptop.ps1
```

Then sign in to <https://flow.google.com> once in the clean Chrome window that opens. Open the folder
in Antigravity (*File → Open Folder*) and paste an episode script, ideally after `/goal`. The full
operator guide is in [docs/OPERATIONS.md](docs/OPERATIONS.md).

### Run individual stages manually

```bash
python scripts/verify_studio_health.py [--strict]
python scripts/validate_episode_prompts.py episodes/<slug>/prompts.json --fix-harakat --export-md
python scripts/ensure_clean_chrome.py --keep-alive
python scripts/stage_temp_uploads.py <slug>
python scripts/stage_downloaded_videos.py episodes/<slug> --file-map map.json
python scripts/qa_episode_videos.py episodes/<slug>
python scripts/assemble_episode.py episodes/<slug> --resolution 1080p [--only-shot 8a]
```

### Smoke test (no Flow account needed)

Generate test-pattern clips for every shot, then run QA and the full assembly:

```bash
python scripts/make_demo_episode.py demo-episode --with-pre-videos --with-music
python scripts/qa_episode_videos.py episodes/demo-episode
python scripts/assemble_episode.py episodes/demo-episode --resolution 720p
```

## Configuration

`setup_laptop.ps1` generates `config/local_env.json` per machine. It's git-ignored; see
[`config/local_env.example.json`](config/local_env.example.json).

| Key | Purpose |
| --- | --- |
| `python_bin`, `ffmpeg_bin`, `chrome_bin`, `node_bin` | Resolved tool paths. |
| `chrome_cdp_url` | CDP endpoint of the Studio Chrome (default `http://127.0.0.1:9333`). |
| `chrome_mcp_js` | Entry point of the `chrome-devtools-mcp` server. |
| `shared_export_dir` | Optional. Finished masters are copied here (multi-machine drop folder). |

| Environment variable | Purpose |
| --- | --- |
| `FFMPEG_BIN` | FFmpeg override, used when `local_env.json` has none. |
| `CHROME_BIN` | Chrome/Chromium override for `ensure_clean_chrome.py`. |

The shot list lives in [`config/shot_manifest.json`](config/shot_manifest.json): durations, image
modes, speech modes, word ceilings, tagging rules and trim flags. Generation settings are under
`flow_settings`. No API keys are needed. Flow is used through your own signed-in browser session.

## Project Structure

```text
.
├── AGENTS.md                      # Workspace rules: the agent's production protocol
├── .agents/skills/science-framer/ # Prompt-architect skill + detailed framing protocol
├── config/
│   ├── shot_manifest.json         # 31 shot slots → 26 generated + 4 reusable clips
│   └── local_env.example.json
├── scripts/
│   ├── validate_episode_prompts.py
│   ├── ensure_clean_chrome.py
│   ├── stage_temp_uploads.py
│   ├── build_contact_sheets.ps1
│   ├── stage_downloaded_videos.py
│   ├── qa_episode_videos.py
│   ├── assemble_episode.py
│   ├── make_demo_episode.py       # Synthetic smoke-test episode
│   ├── verify_studio_health.py
│   └── export_portable_bundle.ps1
├── assets/                        # Character refs (included); series frames/clips/music (user-supplied)
├── docs/OPERATIONS.md             # Operator manual
├── episodes/                      # Per-episode working folders (git-ignored)
└── setup_laptop.ps1 / *.bat       # One-click Windows setup & launchers
```

## Roadmap

- Swap the browser-driven Flow stages for official generation APIs where they're available.
- Move the shot manifest into a schema-validated, multi-series format so it isn't tied to one series.
- Port `build_contact_sheets.ps1` to Python (Pillow) to make the pipeline fully cross-platform.
- Add a burned-in subtitle track generated from the validated dialogue.

## License

[MIT](LICENSE) © 2026 Hussam Orabi

## Author

Hussam Orabi — [GitHub](https://github.com/Hussam3471) · [LinkedIn](https://www.linkedin.com/in/hussam-orabi-947a31197/)
