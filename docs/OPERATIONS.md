# Operations Manual — Flow Science Studio (v4)

> English translation of the original Arabic operations & quick-start manual.
> Parallel multi-machine production · Omni 1.1 Flash · Full HD 1080p · zero-defect QA gate.

> [!IMPORTANT]
> **Where does the script go?** Paste the episode script directly into the **chat box of the
> Antigravity agent** on each machine. The only requirement is that the studio folder
> (`ai-video-production-pipeline` / `flow-science-studio`) is open in Antigravity via
> **File → Open Folder**, so the agent picks up the workspace rules in `AGENTS.md`.

---

## 1. One-time setup on a new machine (≈ 2 minutes)

1. **Get the studio folder.** Clone this repository (or unzip the portable bundle produced by
   `scripts/export_portable_bundle.ps1`) into a fixed location such as `C:\flow-science-studio`.
2. **Run the installer once (`SETUP_LAPTOP.bat`).** It checks/installs Python, Node.js, FFmpeg and
   Google Chrome (via `winget`), configures the Chrome DevTools MCP server on port `9333`, writes
   `config/local_env.json`, runs the health check, and opens a clean, isolated, extension-free
   Chrome window.
3. **Sign in to Google Flow once.** In that clean Chrome window, sign in at
   <https://flow.google.com> with the Flow account you want to use. The login is stored in the
   dedicated Studio profile, so it persists on this machine without enabling remote debugging in,
   or otherwise touching, your personal browser.
4. **Open the studio folder in Antigravity.** *File → Open Folder…* → select the studio folder →
   *Select Folder*, then reload the Antigravity window once so the settings take effect.

## 2. Daily operation — producing a new episode (one step)

Open a new chat (**+ New Chat**) in the Antigravity window that has the studio folder open, type
`/goal` followed by the full episode script, and press **Enter**:

```text
/goal
Episode: [episode title]
Shot 1a: ...
... [paste the full script from shot 1a through shot 12c] ...
```

> [!TIP]
> **Why `/goal` on the first line?** The pipeline starts even without it, thanks to the rules in
> `AGENTS.md`. Adding `/goal` switches Antigravity into strict long-running task mode so the agent
> never stops during the ~45-minute run until it delivers the final video.

## 3. Stages the system runs automatically after you press Enter

| Stage | What happens (no human intervention) | Expected time |
| --- | --- | --- |
| 1. Clean browser | Opens an isolated Chrome window with no extensions (`--disable-extensions`) on port `9333`, without touching your personal browser. | ~2 s |
| 2. Prompt engineering | Converts the script into 26 shot prompts and validates Arabic diacritics, safety locks and per-shot word ceilings with `validate_episode_prompts.py` (0 errors required). | 2–3 min |
| 3. Image generation (4x) | Creates a dedicated Flow project named after the machine, generates 20 image batches (Nano Banana 2.1, 16:9, 4 outputs each) and selects the best frames from labeled contact sheets. | 12–18 min |
| 4. Video generation (x1) | Generates all 26 clips with Omni 1.1 Flash (16:9, strictly one output per request), with a preventive page reload every 4 submissions. | 18–25 min |
| 5. 1080p download | Downloads all 26 clips as *Upscaled (1080p)* from each video's menu, automatically handling the upscale dialog quirk. | 6–9 min |
| 6. QA & assembly | Automatic audio/video QA (`qa_episode_videos.py`), then a Full HD 1080p edit: CAS upscaling of reusable clips, broadcast loudness (−16 LUFS), silence trimming and music ducking. | 1.5–3 min |

**Total production time per episode on one machine: roughly 40–55 minutes.**

## 4. Where to find the finished video

| Output | Path |
| --- | --- |
| Final master with music (Full HD 1080p) | `episodes/<episode-slug>/export/episode_final_master.mp4` |
| Voice + SFX only (no background music) | `episodes/<episode-slug>/export/episode_voice_only.mp4` |
| The 30 individual clips, silence-trimmed and normalized (ready for CapCut or any NLE) | `episodes/<episode-slug>/export/trimmed_clips/` |
| QA and trim reports | `episodes/<episode-slug>/export/qa_report.json`, `trim_report.json` |

## 5. Running several machines in parallel

- **Distributing episodes:** open Antigravity on machine 1 and paste the first episode's script,
  wait about two minutes, then paste the second episode's script on machine 2, and so on.
- **No collisions on a shared account:** each machine automatically creates its own Flow project
  named `<subject> - <episode title> [<COMPUTERNAME>]`, so images and downloads never mix between
  machines. Progress is checkpointed in `episodes/<slug>/run_state.json`, so a crashed run resumes
  in the same project without re-spending credits.
- **Minimize the browser or move it to a second desktop:** you can minimize the clean Studio
  Chrome window or move it to a second Windows virtual desktop (*Win + Tab → New desktop*) and keep
  using the machine normally — background throttling is disabled for that window.
- **Collecting all episodes in one shared folder (optional):** add
  `"shared_export_dir": "D:\\Path\\To\\SharedFolder"` to `config/local_env.json` on each machine;
  the assembler copies every finished master there as soon as the edit is done
  (or pass `--copy-to <folder>` to `assemble_episode.py`).

## 6. Troubleshooting

| Symptom | Fix |
| --- | --- |
| `verify_studio_health.py` warns about missing series assets | Add your own start/end frames and reusable clips (see `assets/pre-images/README.md`, `assets/pre-videos/README.md`), then run it with `--strict`. |
| Flow shows a sign-in or verification screen | Sign in manually in the Studio Chrome window. The agent never bypasses sign-in or verification gates; it pauses and asks you. |
| Temporary rate-limit toast while several machines run | The agent waits 30 s, reloads once and retries automatically. |
| QA reports `CLIPPED_SPEECH_TAIL` / `MUTED_OR_SILENT_SPEECH` / `BLACK_GLITCH_DETECTED` / `DURATION_MISMATCH` | Only the flagged shots are regenerated (x1), re-downloaded at 1080p and re-checked until `overall_status` is `PASS`. |
| Re-render one fixed shot quickly | `python scripts/assemble_episode.py episodes/<slug> --only-shot 8a` re-processes that shot and re-muxes the master in seconds. |
