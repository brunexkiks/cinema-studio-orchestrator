#!/usr/bin/env python3
"""Catalog and installer for companion video/cinema skills + self-installer for Claude Code & Agents."""

from __future__ import annotations

import argparse
import io
import shutil
import tempfile
import urllib.request
import zipfile
from pathlib import Path
from typing import Any, Optional

from _env import PLUGIN_ROOT, emit_json, find_binary, log, run_cmd

COMPANION_CATALOG: dict[str, dict[str, Any]] = {
    "cinematic-skills": {
        "repo": "AustinZ21/cinematic-skills",
        "branch": "main",
        "skills": ["shot-director", "still-to-film"],
        "role": "Agente 02 & 03 — 6-parameter camera direction + deterministic still-to-video plate prep & finishing",
    },
    "remotion-skills": {
        "repo": "remotion-dev/skills",
        "branch": "main",
        "skills": ["remotion-best-practices"],
        "role": "Motor A — Programmatic React/TypeScript motion graphics, kinetic typography, captions, and charts",
    },
    "addy-agent-skills": {
        "repo": "addyosmani/agent-skills",
        "branch": "main",
        "skills": ["spec-driven-development", "Verification-and-quality"],
        "role": "Agente 01 QA — Spec-driven planning, task decomposition, and strict verification gates",
    },
    "anthropic-creative": {
        "repo": "anthropics/skills",
        "branch": "main",
        "skills": ["frontend-design", "canvas-design"],
        "role": "Agente 03 Arte — High-craft typography, posters, layouts, and visual art direction",
    },
}


def target_roots(target: str) -> list[Path]:
    home = Path.home()
    roots: list[Path] = []
    if target in ("claude", "both"):
        roots.append(home / ".claude" / "skills")
    if target in ("agents", "both"):
        roots.append(home / ".agents" / "skills")
    return roots


def is_skill_installed(skill_name: str) -> list[str]:
    home = Path.home()
    found_in: list[str] = []
    search_bases = [
        home / ".claude" / "skills",
        home / ".agents" / "skills",
        home / ".gemini" / "config" / "plugins",
        home / ".hermes" / "skills",
    ]
    for base in search_bases:
        if not base.exists():
            continue
        direct = base / skill_name / "SKILL.md"
        if direct.is_file():
            found_in.append(str(direct.parent))
            continue
        for match in base.glob(f"*/skills/{skill_name}/SKILL.md"):
            found_in.append(str(match.parent))
    return found_in


def list_catalog() -> dict[str, Any]:
    entries = []
    for pack_id, meta in COMPANION_CATALOG.items():
        skill_statuses = {}
        for s in meta["skills"]:
            locs = is_skill_installed(s)
            skill_statuses[s] = {"installed": bool(locs), "locations": locs}
        entries.append(
            {
                "id": pack_id,
                "repo": meta["repo"],
                "role": meta["role"],
                "skills": skill_statuses,
                "install_cmd": f"python scripts/cinema.py skills --install {pack_id}",
                "npx_cmd": f"npx skills add {meta['repo']}",
            }
        )
    return {
        "status": "ok",
        "catalog": entries,
        "self_install_cmd": "python scripts/cinema.py skills --install-self --target both",
    }


def download_repo_zip(repo: str, branch: str, dest_dir: Path) -> Path:
    """Download GitHub zipball via HTTPS (uses system TLS verification) or gh CLI fallback."""
    url = f"https://codeload.github.com/{repo}/zip/refs/heads/{branch}"
    log(f"Downloading {repo} ({branch}) from {url} ...")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "cinema-studio-orchestrator/2.0"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = resp.read()
    except Exception as exc:
        gh = find_binary("gh")
        if not gh:
            raise RuntimeError(f"HTTPS download failed ({exc}) and 'gh' CLI not found.") from exc
        log("Falling back to authenticated 'gh api' zipball download...")
        zip_path = dest_dir / "repo.zip"
        proc = run_cmd([gh, "api", f"repos/{repo}/zipball/{branch}"], timeout=90)
        if proc.returncode != 0:
            raise RuntimeError(f"gh api download failed: {proc.stderr.strip()}") from exc
        data = zip_path.read_bytes() if zip_path.exists() else proc.stdout.encode("latin1")

    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        zf.extractall(dest_dir)
    extracted = [p for p in dest_dir.iterdir() if p.is_dir()]
    if not extracted:
        raise RuntimeError(f"Archive from {repo} extracted no directories.")
    return extracted[0]


def copy_skill_dirs(repo_root: Path, wanted_skills: list[str], dest_roots: list[Path]) -> list[str]:
    copied: list[str] = []
    available: dict[str, Path] = {}
    for skill_md in repo_root.rglob("SKILL.md"):
        available[skill_md.parent.name.lower()] = skill_md.parent

    for wanted in wanted_skills:
        src = available.get(wanted.lower())
        if not src:
            for k, v in available.items():
                if wanted.lower() in k:
                    src = v
                    break
        if not src:
            log(f"Warning: skill '{wanted}' not found inside downloaded archive.")
            continue
        for root in dest_roots:
            root.mkdir(parents=True, exist_ok=True)
            dst = root / src.name
            if dst.exists():
                shutil.rmtree(dst)
            shutil.copytree(src, dst)
            copied.append(str(dst))
            log(f"Installed skill '{src.name}' -> {dst}")
    return copied


def install_pack(pack_id: str, target: str) -> dict[str, Any]:
    if pack_id not in COMPANION_CATALOG:
        raise ValueError(f"Unknown pack '{pack_id}'. Valid IDs: {', '.join(COMPANION_CATALOG)} or 'all'.")
    meta = COMPANION_CATALOG[pack_id]
    roots = target_roots(target)
    with tempfile.TemporaryDirectory(prefix="cinema_skill_") as tmp:
        extracted = download_repo_zip(meta["repo"], meta["branch"], Path(tmp))
        copied = copy_skill_dirs(extracted, meta["skills"], roots)
    return {"pack": pack_id, "repo": meta["repo"], "installed_paths": copied}


def install_self(target: str) -> dict[str, Any]:
    """Install cinema-studio-orchestrator skills, commands, and agents into local Claude Code & Agents folders."""
    home = Path.home()
    installed: list[str] = []
    ignore = shutil.ignore_patterns(".git", "__pycache__", "*.pyc", ".pytest_cache")

    if target in ("claude", "both"):
        claude_root = home / ".claude"
        # 1. Install full plugin pack under ~/.claude/skills/cinema-studio-orchestrator
        dst_main = claude_root / "skills" / "cinema-studio-orchestrator"
        dst_main.parent.mkdir(parents=True, exist_ok=True)
        if dst_main.exists():
            shutil.rmtree(dst_main)
        shutil.copytree(PLUGIN_ROOT, dst_main, ignore=ignore)
        installed.append(str(dst_main))

        # 2. Install modular sub-skills directly into ~/.claude/skills/<sub-skill>
        skills_dir = PLUGIN_ROOT / "skills"
        if skills_dir.is_dir():
            for sub in skills_dir.iterdir():
                if sub.is_dir() and sub.name != "cinema-studio-orchestrator" and (sub / "SKILL.md").is_file():
                    dst_sub = claude_root / "skills" / sub.name
                    if dst_sub.exists():
                        shutil.rmtree(dst_sub)
                    shutil.copytree(sub, dst_sub, ignore=ignore)
                    installed.append(str(dst_sub))

        # 3. Install slash commands into ~/.claude/commands/
        cmd_src = PLUGIN_ROOT / ".claude" / "commands"
        if cmd_src.is_dir():
            cmd_dst = claude_root / "commands"
            cmd_dst.mkdir(parents=True, exist_ok=True)
            for md in cmd_src.glob("*.md"):
                shutil.copy2(md, cmd_dst / md.name)
                installed.append(str(cmd_dst / md.name))

        # 4. Install specialist subagents into ~/.claude/agents/
        ag_src = PLUGIN_ROOT / "agents"
        if ag_src.is_dir():
            ag_dst = claude_root / "agents"
            ag_dst.mkdir(parents=True, exist_ok=True)
            for md in ag_src.glob("*.md"):
                shutil.copy2(md, ag_dst / md.name)
                installed.append(str(ag_dst / md.name))

    if target in ("agents", "both"):
        agents_dst = home / ".agents" / "skills" / "cinema-studio-orchestrator"
        agents_dst.parent.mkdir(parents=True, exist_ok=True)
        if agents_dst.exists():
            shutil.rmtree(agents_dst)
        shutil.copytree(PLUGIN_ROOT, agents_dst, ignore=ignore)
        installed.append(str(agents_dst))

    return {"status": "ok", "self_installed_to": installed}


def main(argv: Optional[list[str]] = None) -> None:
    parser = argparse.ArgumentParser(
        description="List and download companion cinema skills or install cinema-studio-orchestrator locally."
    )
    parser.add_argument("--list", action="store_true", help="List companion skills catalog and install status.")
    parser.add_argument(
        "--install",
        metavar="PACK_OR_ALL",
        help=f"Download and install a companion pack ({', '.join(COMPANION_CATALOG)} or 'all').",
    )
    parser.add_argument(
        "--install-self",
        action="store_true",
        help="Install cinema-studio-orchestrator commands, agents, and skills into ~/.claude and/or ~/.agents.",
    )
    parser.add_argument(
        "--target",
        choices=["claude", "agents", "both"],
        default="both",
        help="Target skill discovery directory (default: both ~/.claude and ~/.agents).",
    )
    args = parser.parse_args(argv)

    if args.install_self:
        emit_json(install_self(args.target))

    if args.install:
        packs = list(COMPANION_CATALOG.keys()) if args.install.lower() == "all" else [args.install]
        results = []
        errors = []
        for p in packs:
            try:
                results.append(install_pack(p, args.target))
            except Exception as exc:
                errors.append({"pack": p, "error": str(exc)})
        emit_json(
            {"status": "ok" if not errors else "partial", "installed": results, "errors": errors},
            exit_code=0 if not errors else 1,
        )

    emit_json(list_catalog())


if __name__ == "__main__":
    main()
