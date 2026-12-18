#!/usr/bin/env python3
"""Unified CLI entrypoint for Cinema Studio Orchestrator."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent

SUBCOMMANDS: dict[str, tuple[str, str]] = {
    "doctor": ("doctor.py", "Phase 0 — Audit GPU, FFmpeg, Blender, TTS, Whisper, and active production engines"),
    "skills": ("install_companion_skills.py", "List or download companion cinema skills + local self-install"),
    "init": ("init_project.py", "Scaffold a standardized 4-phase cinema project directory & project.json"),
    "audit-script": ("audit_script.py", "Phase 1 — Audit Character Bible (3 Sliders, Want/Need, MAS/PORTANTO) & script hook"),
    "analyze": ("analyze_video.py", "Scenario 1 & 3 — Inspect raw clips & reference video cut cadence/loudness/Whisper"),
    "contact-sheet": ("contact_sheet.py", "Generate timecoded NxM PNG contact sheets for visual inspection"),
    "tts": ("tts_sync.py", "Phase 4 (Agente 04) — Fluid voiceover synthesis (Kokoro/Edge-TTS) or Whisper alignment + SRT"),
    "mix": ("audio_mixer.py", "Phase 4 (Agente 04) — 3-layer Foley/Music/Voice mixer with -1200Hz EQ & -1.5 dBFS ceiling"),
    "blender": ("blender_runner.py", "Phase 3 (Agente 04/02) — Headless Blender Clay Mode, 4-frame GPU benchmark & render"),
    "finish": ("finish_video.py", "Phase 4 (Agente 03/02) — Assemble cuts, apply HSB grade, mux continuous audio & subtitles"),
    "shorts": ("extract_shorts.py", "Scenario 4 — Extract 9:16 (1080x1920) vertical Shorts/Reels/TikToks from 16:9 video"),
    "thumbnail": ("render_thumbnail.py", "Module YT — Render 16:9 outlier thumbnails with 3D typography & A/B variants"),
    "qa": ("qa_check.py", "Phase 4 (Agente 01) — Deterministic QA gate (Frame 0, flash, zero clipping, <=17 CPS)"),
    "validate": ("validate_plugin.py", "Lint all plugin manifests, slash commands, skills, agents, and CLI scripts"),
}


def print_help() -> None:
    lines = [
        "Cinema Studio Orchestrator CLI (v2.0.0)",
        "",
        "Usage:",
        "  python scripts/cinema.py <subcommand> [options]",
        "",
        "Subcommands:",
    ]
    for cmd, (_, desc) in SUBCOMMANDS.items():
        lines.append(f"  {cmd:<15} {desc}")
    lines.extend(
        [
            "",
            "Examples:",
            "  python scripts/cinema.py doctor",
            "  python scripts/cinema.py skills --list",
            "  python scripts/cinema.py skills --install cinematic-skills --target both",
            "  python scripts/cinema.py analyze raw1.mp4 --reference ref.mp4 --transcribe --contact-sheet",
            "  python scripts/cinema.py qa renders/final_cut.mp4 --subtitles voice/captions.srt",
        ]
    )
    sys.stdout.write("\n".join(lines) + "\n")


def main() -> None:
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help", "help"):
        print_help()
        sys.exit(0)

    sub = sys.argv[1].lower()
    if sub not in SUBCOMMANDS:
        sys.stderr.write(f"[cinema] Unknown subcommand '{sub}'. Run 'python scripts/cinema.py --help'.\n")
        sys.exit(1)

    target_script = SCRIPTS_DIR / SUBCOMMANDS[sub][0]
    proc = subprocess.run([sys.executable, str(target_script), *sys.argv[2:]])
    sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
