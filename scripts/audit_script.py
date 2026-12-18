#!/usr/bin/env python3
"""Deterministic Dramaturgy & Retention Script Auditor (checks Character Bible sliders, Want/Need/Lie, But/Therefore causality, and filler openings)."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any, Optional

from _env import emit_json, log

WEAK_CONNECTORS = [
    r"\be então\b",
    r"\be ai\b",
    r"\be aí\b",
    r"\bdepois disso\b",
    r"\blogo depois\b",
    r"\band then\b",
]

WEAK_OPENERS = [
    r"fala galera",
    r"olá pessoal",
    r"ola pessoal",
    r"bem[- ]vindos ao canal",
    r"no vídeo de hoje",
    r"no video de hoje",
    r"hey guys welcome back",
]


def audit_character_bible(md_path: Path) -> tuple[dict[str, Any], list[dict[str, str]]]:
    txt = md_path.read_text(encoding="utf-8", errors="replace")
    issues: list[dict[str, str]] = []

    # 1. Check 3 Sliders numeric scores (e.g. 9/10)
    slider_scores = [int(m) for m in re.findall(r"\b([0-9]|10)\s*/\s*10\b", txt)]
    high_sliders = [s for s in slider_scores if s >= 8]
    if len(slider_scores) < 3:
        issues.append(
            {
                "check": "sanderson_3_sliders",
                "fix": "Fill numeric scores (0-10) for Empatia, Proatividade, and Competencia (e.g., `9/10`).",
            }
        )
    elif len(high_sliders) < 2:
        issues.append(
            {
                "check": "magnetic_slider_threshold",
                "fix": f"Only {len(high_sliders)} slider(s) >= 8/10 ({slider_scores}). At least 2 sliders must be >= 8/10 for magnetic pull.",
            }
        )

    pro_match = re.search(r"Proatividade[^\n]*?\b([0-9]|10)\s*/\s*10", txt, flags=re.IGNORECASE)
    if pro_match and int(pro_match.group(1)) <= 5:
        issues.append(
            {
                "check": "active_protagonist",
                "fix": f"Proatividade is {pro_match.group(1)}/10 (passive protagonist). Raise agency > 5/10.",
            }
        )

    # 2. Check Ghost / Lie / Want / Need / Antagonist presence (non-empty lines)
    required_markers = [
        ("ghost_wound", r"Ferida Fantasma.*?:\s*\S+"),
        ("internal_lie", r"Mentira Interna.*?:\s*\S+"),
        ("external_want", r"Desejo Externo.*?:\s*\S+"),
        ("internal_need", r"Necessidade Interna.*?:\s*\S+"),
        ("somatic_tic", r"Tique Som[áa]tico.*?:\s*\S+"),
        ("totem_prop", r"Objeto-Totem.*?:\s*\S+"),
        ("mirror_antagonist", r"Argumento Moral Sedutor.*?:\s*\S+"),
    ]
    missing_fields = []
    for key, pat in required_markers:
        # Match label followed by content on same line after ** or :
        m = re.search(pat, txt, flags=re.IGNORECASE)
        if not m or m.group(0).strip().endswith(":"):
            missing_fields.append(key)
    if missing_fields:
        issues.append(
            {
                "check": "psychological_engine_complete",
                "fix": f"Complete empty fields in character bible: {', '.join(missing_fields)}.",
            }
        )

    # 3. Check Causal Escaleta ([MAS] / [PORTANTO]) vs weak "e então"
    causal_tags = len(re.findall(r"\[(MAS|PORTANTO|BUT|THEREFORE)\]", txt, flags=re.IGNORECASE))
    if causal_tags < 2:
        issues.append(
            {
                "check": "but_therefore_causality",
                "fix": "Escaleta has fewer than 2 explicit `[MAS]` or `[PORTANTO]` causal connectors.",
            }
        )

    weak_hits = []
    for pat in WEAK_CONNECTORS:
        if re.search(pat, txt, flags=re.IGNORECASE):
            weak_hits.append(pat.strip(r"\b"))
    if weak_hits:
        issues.append(
            {
                "check": "no_episodic_and_then",
                "fix": f"Episodic connectors detected ({', '.join(weak_hits)}). Replace every 'e então' with `[MAS]` or `[PORTANTO]`.",
            }
        )

    metrics = {
        "slider_scores": slider_scores[:3],
        "causal_connectors_count": causal_tags,
        "weak_connectors_found": weak_hits,
    }
    return metrics, issues


def audit_script_json(json_path: Path) -> tuple[dict[str, Any], list[dict[str, str]]]:
    data = json.loads(json_path.read_text(encoding="utf-8"))
    lines = data.get("lines", [])
    issues: list[dict[str, str]] = []
    if not lines:
        issues.append({"check": "script_lines_non_empty", "fix": "Add spoken/action lines to script_lines.json."})
        return {"line_count": 0}, issues

    first_text = str(lines[0].get("text", "")).strip()
    if "Substitua pela primeira frase" in first_text:
        issues.append({"check": "placeholder_hook", "fix": "Replace template placeholder in shot_01 with real hook."})

    for pat in WEAK_OPENERS:
        if re.search(pat, first_text, flags=re.IGNORECASE):
            issues.append(
                {
                    "check": "hook_no_throat_clearing",
                    "fix": f"Opening line uses banned slow intro ('{first_text[:50]}...'). Open In Media Res or with a contradiction/outcome.",
                }
            )
            break

    long_pauses = [ln.get("id", "?") for ln in lines[:-1] if float(ln.get("pause_after", 0.08)) >= 0.45]
    if len(long_pauses) > max(1, len(lines) // 2):
        issues.append(
            {
                "check": "fluid_pacing_pauses",
                "fix": f"Too many lines have robotic >=0.45s pauses ({long_pauses}). Use 0.06-0.12s fluid breath gaps.",
            }
        )

    overlong_lines = [ln.get("id", "?") for ln in lines if len(str(ln.get("text", "")).split()) > 38]
    if overlong_lines:
        issues.append(
            {
                "check": "concise_spoken_beats",
                "fix": f"Lines {overlong_lines} exceed 38 words in a single breath. Split across visual beats with J/L-cuts.",
            }
        )

    return {"line_count": len(lines), "opening_hook": first_text[:90]}, issues


def main(argv: Optional[list[str]] = None) -> None:
    parser = argparse.ArgumentParser(
        description="Audit Character Bible (3 Sliders, Ghost/Lie/Want/Need, But/Therefore causality) and script_lines.json."
    )
    parser.add_argument("bible", nargs="?", help="Path to character_bible.md or narrative outline .md.")
    parser.add_argument("--script-json", help="Optional path to voice/script_lines.json.")
    args = parser.parse_args(argv)

    if not args.bible and not args.script_json:
        parser.error("Provide character_bible.md and/or --script-json.")

    issues: list[dict[str, str]] = []
    bible_metrics = None
    script_metrics = None

    if args.bible:
        bp = Path(args.bible).resolve()
        if not bp.is_file():
            emit_json({"status": "error", "error": f"Character bible not found: {bp}"}, exit_code=1)
        log(f"Auditing character bible & causal outline: {bp.name}")
        bible_metrics, b_issues = audit_character_bible(bp)
        issues.extend(b_issues)

    if args.script_json:
        sp = Path(args.script_json).resolve()
        if not sp.is_file():
            emit_json({"status": "error", "error": f"Script JSON not found: {sp}"}, exit_code=1)
        log(f"Auditing spoken script pacing & hook: {sp.name}")
        script_metrics, s_issues = audit_script_json(sp)
        issues.extend(s_issues)

    passed = len(issues) == 0
    emit_json(
        {
            "status": "ok" if passed else "audit_failed",
            "passed": passed,
            "bible_metrics": bible_metrics,
            "script_metrics": script_metrics,
            "issues_count": len(issues),
            "issues": issues,
        },
        exit_code=0 if passed else 2,
    )


if __name__ == "__main__":
    main()
