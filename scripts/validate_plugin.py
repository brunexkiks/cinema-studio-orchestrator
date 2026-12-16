#!/usr/bin/env python3
"""Validate manifests, slash commands, agents, skills, and CLI scripts in cinema-studio-orchestrator."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Optional

from _env import PLUGIN_ROOT, emit_json, log, run_cmd


def extract_frontmatter(text: str) -> tuple[Optional[dict[str, str]], str]:
    if not text.startswith("---\n") and not text.startswith("---\r\n"):
        return None, text
    parts = re.split(r"^---\s*$", text, maxsplit=2, flags=re.MULTILINE)
    if len(parts) < 3:
        return None, text
    raw_fm = parts[1]
    body = parts[2]
    meta: dict[str, str] = {}
    current_key = None
    for line in raw_fm.splitlines():
        if not line.strip() or line.strip().startswith("#"):
            continue
        m = re.match(r"^([a-zA-Z0-9_-]+):\s*(.*)$", line)
        if m:
            current_key = m.group(1)
            meta[current_key] = m.group(2).strip().strip('"').strip("'")
        elif current_key and line.startswith("  "):
            meta[current_key] = (meta[current_key] + " " + line.strip()).strip()
    return meta, body


def main(argv: Optional[list[str]] = None) -> None:
    parser = argparse.ArgumentParser(description="Validate plugin manifests, skills, agents, commands, and scripts.")
    parser.parse_args(argv)

    errors: list[str] = []
    checked = {"manifests": 0, "claude_commands": 0, "toml_commands": 0, "agents": 0, "skills": 0, "scripts": 0}

    # 1. JSON manifests
    for rel in (
        ".claude-plugin/plugin.json",
        ".claude-plugin/marketplace.json",
        "plugin.json",
        ".codex-plugin/plugin.json",
    ):
        p = PLUGIN_ROOT / rel
        if not p.is_file():
            errors.append(f"Missing manifest: {rel}")
            continue
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            if "name" not in data:
                errors.append(f"Manifest {rel} missing 'name'.")
            checked["manifests"] += 1
        except Exception as exc:
            errors.append(f"Invalid JSON in {rel}: {exc}")

    # 2. Claude Markdown commands
    claude_cmds = sorted((PLUGIN_ROOT / ".claude" / "commands").glob("*.md"))
    if not claude_cmds:
        errors.append("No Claude commands found in .claude/commands/*.md")
    for cmd_md in claude_cmds:
        fm, body = extract_frontmatter(cmd_md.read_text(encoding="utf-8"))
        if not fm or not fm.get("description"):
            errors.append(f"Claude command {cmd_md.name} missing YAML frontmatter 'description'.")
        if len(body.strip()) < 40:
            errors.append(f"Claude command {cmd_md.name} body is too short.")
        checked["claude_commands"] += 1

    # 3. Gemini / Antigravity TOML commands
    for folder in ("commands", ".gemini/commands"):
        t_files = sorted((PLUGIN_ROOT / folder).glob("*.toml"))
        if not t_files:
            errors.append(f"No TOML commands found in {folder}/*.toml")
        for tf in t_files:
            txt = tf.read_text(encoding="utf-8")
            if "description" not in txt or "prompt" not in txt:
                errors.append(f"TOML command {folder}/{tf.name} missing 'description' or 'prompt'.")
            checked["toml_commands"] += 1

    # 4. Specialist Agents
    agent_files = sorted((PLUGIN_ROOT / "agents").glob("*.md"))
    if len(agent_files) < 4:
        errors.append(f"Expected 4 mutable specialist agents in agents/, found {len(agent_files)}.")
    for ag in agent_files:
        txt = ag.read_text(encoding="utf-8")
        fm, _ = extract_frontmatter(txt)
        if not fm or not fm.get("name") or not fm.get("description"):
            errors.append(f"Agent {ag.name} missing YAML frontmatter 'name' or 'description'.")
        if "CHAPÉU A" not in txt or "CHAPÉU B" not in txt:
            errors.append(f"Agent {ag.name} missing dual context-switching sections (CHAPÉU A / CHAPÉU B).")
        checked["agents"] += 1

    # 5. Modular Skills + Root SKILL.md
    skill_paths = [PLUGIN_ROOT / "SKILL.md", *sorted((PLUGIN_ROOT / "skills").glob("*/SKILL.md"))]
    if len(skill_paths) < 5:
        errors.append("Expected root SKILL.md plus at least 4 modular skills in skills/*/SKILL.md.")
    for sp in skill_paths:
        if not sp.is_file():
            errors.append(f"Missing skill file: {sp}")
            continue
        txt = sp.read_text(encoding="utf-8")
        lines = txt.splitlines()
        if len(lines) > 500:
            errors.append(f"Skill {sp.relative_to(PLUGIN_ROOT)} exceeds 500-line budget ({len(lines)} lines).")
        fm, _ = extract_frontmatter(txt)
        if not fm or not fm.get("name") or not fm.get("description"):
            errors.append(f"Skill {sp.relative_to(PLUGIN_ROOT)} missing YAML frontmatter 'name' or 'description'.")
        checked["skills"] += 1

    # 6. CLI Scripts --help smoke check
    for py in sorted((PLUGIN_ROOT / "scripts").glob("*.py")):
        if py.name.startswith("_"):
            continue
        res = run_cmd([sys.executable, str(py), "--help"], timeout=15)
        if res.returncode != 0:
            errors.append(f"Script {py.name} --help failed: {res.stderr.strip()}")
        checked["scripts"] += 1

    log(f"Validated plugin: {checked} | errors={len(errors)}")
    emit_json(
        {
            "status": "ok" if not errors else "validation_failed",
            "checked": checked,
            "errors": errors,
        },
        exit_code=0 if not errors else 1,
    )


if __name__ == "__main__":
    main()
