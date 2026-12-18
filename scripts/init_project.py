#!/usr/bin/env python3
"""Scaffold a standardized Cinema Studio project folder with state tracking and templates."""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from _env import PLUGIN_ROOT, emit_json, log


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", value.strip().lower()).strip("-")
    return slug or "cinema-project"


def main(argv: Optional[list[str]] = None) -> None:
    parser = argparse.ArgumentParser(description="Initialize a standardized 4-phase cinema studio project folder.")
    parser.add_argument("--name", required=True, help="Project title or slug.")
    parser.add_argument(
        "--scenario",
        type=int,
        choices=[1, 2, 3, 4],
        default=2,
        help="1=Raw+Reference, 2=From Scratch, 3=Draft Audit, 4=Multi-Format Shorts.",
    )
    parser.add_argument("--aspect", default="16:9", choices=["16:9", "9:16", "1:1", "2.39:1"], help="Aspect ratio.")
    parser.add_argument(
        "--tier",
        default="pending",
        choices=["pending", "amador", "semi-pro", "pro"],
        help="Production tier (default: pending user approval in Phase 2).",
    )
    parser.add_argument("--fps", type=int, default=24, help="Target frame rate (default: 24).")
    parser.add_argument("--out-dir", help="Destination directory (default: ./<slug>).")
    args = parser.parse_args(argv)

    slug = slugify(args.name)
    root = Path(args.out_dir).resolve() if args.out_dir else (Path.cwd() / slug).resolve()

    res_map = {
        "16:9": [1920, 1080],
        "9:16": [1080, 1920],
        "1:1": [1080, 1080],
        "2.39:1": [1920, 804],
    }
    width, height = res_map[args.aspect]

    subdirs = ["assets", "analysis", "raw", "voice", "sfx", "previews", "graded", "renders", "thumbnails"]
    for sub in subdirs:
        (root / sub).mkdir(parents=True, exist_ok=True)

    project_state = {
        "name": args.name,
        "slug": slug,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "scenario": args.scenario,
        "tier": args.tier,
        "current_phase": "phase_1_script",
        "specs": {
            "aspect_ratio": args.aspect,
            "width": width,
            "height": height,
            "fps": args.fps,
        },
        "five_lines": {
            "1_situation": "",
            "2_desire": "",
            "3_conflict": "",
            "4_change": "",
            "5_result": "",
        },
        "single_emotional_question": "",
        "reference_rhythm": {
            "source": None,
            "target_avg_shot_sec": 2.8 if args.aspect == "9:16" else 4.2,
            "recommended_pause_sec": 0.08,
            "recommended_j_cut_sec": 0.18,
        },
        "continuity_locked": False,
        "director_gate_passed": False,
        "qa_passed": False,
    }

    proj_file = root / "project.json"
    proj_file.write_text(json.dumps(project_state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    script_lines = {
        "language": "pt-br",
        "voice": "pm_alex",
        "speed": 1.04,
        "default_pause_sec": 0.08,
        "lines": [
            {
                "id": "shot_01",
                "text": "Substitua pela primeira frase de gancho imediato nos 3 primeiros segundos.",
                "pause_after": 0.08,
                "j_cut": 0.15,
            }
        ],
    }
    script_path = root / "voice" / "script_lines.json"
    if not script_path.exists():
        script_path.write_text(json.dumps(script_lines, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    edit_manifest = {
        "width": width,
        "height": height,
        "fps": args.fps,
        "grade": "warm-cinema",
        "transition": "cut",
        "transition_sec": 0.18,
        "shots": [],
    }
    manifest_path = root / "edit_manifest.json"
    if not manifest_path.exists():
        manifest_path.write_text(json.dumps(edit_manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    continuity_path = root / "assets" / "continuity_lock.md"
    if not continuity_path.exists():
        continuity_path.write_text(
            "# Trava de Continuidade Visual (Agente 03)\n\n"
            "| Elemento | Paleta HSB / Cor | Textura / Desgaste (Agente 04) | Regra Fixa Entre Cenas |\n"
            "| :--- | :--- | :--- | :--- |\n"
            "| Protagonista | - | - | - |\n"
            "| Cenário Principal | - | - | - |\n",
            encoding="utf-8",
        )

    bible_path = root / "assets" / "character_bible.md"
    bible_tmpl = PLUGIN_ROOT / "templates" / "character_bible.template.md"
    if not bible_path.exists() and bible_tmpl.is_file():
        bible_path.write_text(bible_tmpl.read_text(encoding="utf-8"), encoding="utf-8")

    log(f"Initialized project '{slug}' at {root}")
    emit_json(
        {
            "status": "ok",
            "project_dir": str(root),
            "project_json": str(proj_file),
            "character_bible_md": str(bible_path),
            "script_lines_json": str(script_path),
            "edit_manifest_json": str(manifest_path),
            "continuity_lock_md": str(continuity_path),
            "subdirs": [str(root / s) for s in subdirs],
        }
    )


if __name__ == "__main__":
    main()
