#!/usr/bin/env python3
"""Shared environment discovery and JSON/logging utilities for Cinema Studio Orchestrator."""

from __future__ import annotations

import importlib.util
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Optional

PLUGIN_ROOT = Path(__file__).resolve().parent.parent


def log(msg: str) -> None:
    """Emit human-readable progress logs to stderr (stdout is reserved for JSON)."""
    sys.stderr.write(f"[cinema] {msg}\n")
    sys.stderr.flush()


def emit_json(payload: dict[str, Any], exit_code: int = 0) -> None:
    """Print deterministic UTF-8 JSON to stdout and exit."""
    sys.stdout.write(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
    sys.stdout.flush()
    sys.exit(exit_code)


def candidate_bin_dirs() -> list[Path]:
    """Return common binary directories across Windows, macOS, and Linux."""
    home = Path.home()
    dirs = [
        home / ".local" / "bin",
        home / "AppData" / "Local" / "hermes" / "hermes-agent" / "venv" / "Scripts",
        home / ".venv" / "Scripts",
        home / ".venv" / "bin",
    ]
    if platform.system() == "Windows":
        prog = Path(os.environ.get("ProgramFiles", r"C:\Program Files"))
        for ver in ("5.3", "5.2", "5.1", "5.0", "4.5", "4.4", "4.3", "4.2"):
            dirs.append(prog / "Blender Foundation" / f"Blender {ver}")
    elif platform.system() == "Darwin":
        dirs.append(Path("/Applications/Blender.app/Contents/MacOS"))
        dirs.append(Path("/opt/homebrew/bin"))
        dirs.append(Path("/usr/local/bin"))
    return [d for d in dirs if d.exists()]


def find_binary(name: str) -> Optional[str]:
    """Find an executable on PATH or in known local install directories."""
    found = shutil.which(name)
    if found:
        return found
    exts = [".exe", ".cmd", ".bat", ""] if platform.system() == "Windows" else [""]
    for folder in candidate_bin_dirs():
        for ext in exts:
            cand = folder / f"{name}{ext}"
            if cand.is_file():
                return str(cand)
    return None


def find_rich_python(required_module: Optional[str] = None) -> str:
    """Return the current Python or a richer local venv Python if required_module is missing."""
    if required_module is None or importlib.util.find_spec(required_module) is not None:
        return sys.executable

    home = Path.home()
    candidates = [
        home / "AppData" / "Local" / "hermes" / "hermes-agent" / "venv" / "Scripts" / "python.exe",
        PLUGIN_ROOT / ".venv" / "Scripts" / "python.exe",
        PLUGIN_ROOT / ".venv" / "bin" / "python",
        home / ".venv" / "Scripts" / "python.exe",
        home / ".venv" / "bin" / "python",
    ]
    for cand in candidates:
        if cand.is_file() and str(cand) != sys.executable:
            try:
                proc = subprocess.run(
                    [str(cand), "-c", f"import {required_module}"],
                    capture_output=True,
                    text=True,
                    timeout=8,
                )
                if proc.returncode == 0:
                    return str(cand)
            except Exception:
                continue
    return sys.executable


def maybe_reexec_with_module(module_name: str) -> None:
    """Re-execute the current script under a local venv Python if module_name is only installed there."""
    if os.environ.get("CINEMA_REEXEC_GUARD") == "1":
        return
    if importlib.util.find_spec(module_name) is not None:
        return
    alt_py = find_rich_python(module_name)
    if alt_py != sys.executable:
        log(f"Switching interpreter to {alt_py} for '{module_name}' support...")
        env = dict(os.environ)
        env["CINEMA_REEXEC_GUARD"] = "1"
        proc = subprocess.run([alt_py, *sys.argv], env=env)
        sys.exit(proc.returncode)


def has_python_module(module_name: str) -> tuple[bool, Optional[str]]:
    """Check if module exists in current Python or discoverable rich venv."""
    if importlib.util.find_spec(module_name) is not None:
        return True, sys.executable
    alt = find_rich_python(module_name)
    if alt != sys.executable:
        return True, alt
    return False, None


def kokoro_cache_paths() -> tuple[Path, Path]:
    """Return default Kokoro ONNX model and voices paths."""
    cache = Path.home() / ".cache" / "kokoro"
    model = Path(os.environ.get("KOKORO_MODEL_PATH", cache / "kokoro-v1.0.int8.onnx"))
    voices = Path(os.environ.get("KOKORO_VOICES_PATH", cache / "voices-v1.0.bin"))
    return model, voices


def run_cmd(
    cmd: list[str],
    timeout: int = 300,
    check: bool = False,
    cwd: Optional[Path] = None,
) -> subprocess.CompletedProcess[str]:
    """Run a subprocess with UTF-8 output decoding."""
    return subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        check=check,
        cwd=str(cwd) if cwd else None,
    )
