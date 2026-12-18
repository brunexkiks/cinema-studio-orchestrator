# CLAUDE.md — Cinema Studio Orchestrator

This repository is an **executable multi-agent cinema production plugin** for Claude Code, Antigravity, Gemini CLI, Codex, and Cursor. It turns an AI coding agent into a 4-phase film studio led by **1 Director/Screenwriter** and **4 context-switching specialist agents**, backed by **deterministic Python CLI pipelines** in `scripts/`.

## Golden Rule: Execute, Don't Just Narrate

Never treat this plugin as prose-only advice. Every phase has a deterministic CLI command in `scripts/cinema.py` that inspects media, measures rhythm, renders 3D/plates, synthesizes/aligns voice without robotic gaps, mixes 3-layer Foley audio with vocal-pocket EQ, finishes video, and runs automated QA gates.

Locate the plugin root dynamically (where `scripts/cinema.py` lives — typically `./scripts/cinema.py`, `~/.claude/skills/cinema-studio-orchestrator/scripts/cinema.py`, or `~/.agents/skills/cinema-studio-orchestrator/scripts/cinema.py`) and run commands with `python "<PLUGIN_ROOT>/scripts/cinema.py" <subcommand> --help`.

## Slash Commands (User Entrypoints)

| Command | Phase / Scenario | What It Does |
| :--- | :--- | :--- |
| `/cinema-setup` | Phase 0 | Runs `cinema.py doctor` + `cinema.py skills` to check FFmpeg, GPU, Blender, TTS, Whisper, and download companion skills (`shot-director`, `still-to-film`, `remotion`, etc.). |
| `/cinema-bruto` | Scenario 1 | Analyzes raw user footage + `--reference` video (`cinema.py analyze` + `contact-sheet`), extracts exact cut cadence & J/L-cut flow, and scaffolds the edit + B-roll plan. |
| `/cinema-personagem` | Phase 1 | Builds magnetic characters (`character_bible.md`: 3 Sliders, Ghost/Lie, Want vs. Need, Mirror Antagonist, Somatic Tic, Totem Prop) + causal `[MAS]/[PORTANTO]` outline, validated via `cinema.py audit-script`. |
| `/cinema-roteiro` | Phase 1 & 2 | Builds 5-Line core, Character Bible, Single Emotional Question, causal Escaleta/Shot List (`cinema.py init` + `cinema.py audit-script`), and triggers Agent 01 tier selection (`amador` / `semi-pro` / `pro`). |
| `/cinema-filmar` | Phase 3 | Runs Agent 04 (Character/Set/Clay Mode) -> Agent 03 (HSB Palette & Continuity Lock) -> Agent 02 (6-parameter optics, movement, `cinema.py blender` / keyframes / takes) -> Director's Gate (`"Cortou! Fim da filmagem"`). |
| `/cinema-pos` | Phase 4 | Executes Context Switching: Agent 03 assembly (`cinema.py finish` with fluid J/L-cuts & `<=17 CPS` subtitles), Agent 02 color/upscale, Agent 04 TTS/Whisper + Foley/EQ mix (`cinema.py tts` + `cinema.py mix`), Agent 01 QA (`cinema.py qa`). |
| `/cinema-auditar` | Scenario 3 | Surgical retention & technical audit on an existing draft script or video (`cinema.py analyze` + `cinema.py qa` + Walter Murch Rule of 6 + 21 Fatal Errors). |
| `/cinema-cortes` | Scenario 4 | Extracts top high-retention hooks from a `16:9` long video into `9:16` (`1080x1920`) vertical Shorts/Reels/TikToks (`cinema.py shorts`). |
| `/cinema-youtube` | Module YT | Applies `@kaye_creatives` 100K framework (Channel Bubble, 15s hook, Search-First Title) + 14 Outlier Thumbnail archetypes + 3D typography A/B variants (`cinema.py thumbnail`). |

## Repository Map

- `scripts/cinema.py` — Unified CLI router (`doctor`, `skills`, `init`, `audit-script`, `analyze`, `contact-sheet`, `tts`, `mix`, `blender`, `finish`, `shorts`, `thumbnail`, `qa`, `validate`).
- `skills/` — Focused operational skills (`cinema-studio-orchestrator`, `magnetic-screenwriting-and-characters`, `video-intake-and-rhythm`, `blender-3d-studio`, `post-production-finishing`, `youtube-packaging-and-shorts`).
- `agents/` — The 4 mutable specialist subagents (`agente-01-produtor-qa`, `agente-02-fotografia-vfx`, `agente-03-arte-edicao`, `agente-04-figurino-som`).
- `references/` — Deep domain manuals (cinematography optics/lighting, storytelling & retention, sound engineering, YouTube outlier thumbnails).
- `templates/` — Ready-to-copy JSON schemas (`project.template.json`, `script_lines.template.json`, `mix_config.template.json`) and `blender_scene_template.py`.

## Boundaries

- **Always** run `cinema.py doctor` in Phase 0 before promising an engine (Motor A/B/C/D) that might not be installed.
- **Always** ask the user for the production tier (**Amador**, **Semi-Profissional**, or **Profissional**) in Phase 2 if not already specified.
- **Never** leave rigid `0.5s+` dead air between narrative shots unless dramatic silence is explicitly scripted; default to fluid pacing (`--pause 0.08`, `--j-cut 0.18`) or match the user's `--reference` video cadence.
- **Never** deliver a rendered video without running `cinema.py qa <video.mp4>` and passing all checks (Frame 0 non-black, zero audio clipping `< -0.2 dBFS`, resolution/FPS match, subtitle `<= 17 CPS`).
