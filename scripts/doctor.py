#!/usr/bin/env python3
"""Phase 0 Environment & Production Engine Doctor for Cinema Studio Orchestrator."""

from __future__ import annotations

import argparse
import platform
from pathlib import Path
from typing import Any

from _env import emit_json, find_binary, has_python_module, kokoro_cache_paths, log, run_cmd


def probe_version(binary: Optional[str], flag: str = "--version") -> Optional[str]:
    if not binary:
        return None
    try:
        res = run_cmd([binary, flag], timeout=10)
        out = (res.stdout or res.stderr or "").strip().splitlines()
        return out[0][:120] if out else "available"
    except Exception:
        return "available"


def probe_gpu() -> dict[str, Any]:
    smi = find_binary("nvidia-smi")
    if not smi:
        return {"detected": False, "vendor": None, "name": None, "vram_mb": None}
    try:
        res = run_cmd(
            [smi, "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader,nounits"],
            timeout=8,
        )
        if res.returncode == 0 and res.stdout.strip():
            parts = [p.strip() for p in res.stdout.strip().splitlines()[0].split(",")]
            return {
                "detected": True,
                "vendor": "NVIDIA",
                "name": parts[0] if len(parts) > 0 else "NVIDIA GPU",
                "vram_mb": int(float(parts[1])) if len(parts) > 1 else None,
                "driver": parts[2] if len(parts) > 2 else None,
            }
    except Exception:
        pass
    return {"detected": False, "vendor": None, "name": None, "vram_mb": None}


def discover_installed_skills() -> list[str]:
    home = Path.home()
    roots = [
        home / ".claude" / "skills",
        home / ".agents" / "skills",
        home / ".gemini" / "config" / "plugins",
        home / ".hermes" / "skills",
    ]
    names: set[str] = set()
    for root in roots:
        if not root.exists():
            continue
        for skill_md in root.rglob("SKILL.md"):
            names.add(skill_md.parent.name)
    return sorted(names)


def build_report() -> dict[str, Any]:
    log("Auditing local cinema production engines, binaries, GPU, and companion skills...")
    ffmpeg = find_binary("ffmpeg")
    ffprobe = find_binary("ffprobe")
    blender = find_binary("blender")
    node = find_binary("node")
    npx = find_binary("npx")
    ytdlp = find_binary("yt-dlp")
    watch_cli = find_binary("watch-skill") or find_binary("watch")
    comfy_cli = find_binary("comfy")
    edge_tts = find_binary("edge-tts")
    gh_cli = find_binary("gh")

    py_mods = {}
    for mod in ("PIL", "numpy", "scipy", "cv2", "faster_whisper", "kokoro_onnx", "soundfile"):
        ok, interp = has_python_module(mod)
        py_mods[mod] = {"available": ok, "python": interp}

    kokoro_model, kokoro_voices = kokoro_cache_paths()
    kokoro_ready = py_mods["kokoro_onnx"]["available"] and kokoro_model.is_file() and kokoro_voices.is_file()

    comfy_dir = Path.home() / "ComfyUI"
    gpu = probe_gpu()

    motors = {
        "motor_a_code_video": {
            "active": bool(ffmpeg and ffprobe and (py_mods["PIL"]["available"] or node)),
            "components": {
                "ffmpeg": bool(ffmpeg),
                "ffprobe": bool(ffprobe),
                "node": bool(node),
                "pillow": py_mods["PIL"]["available"],
            },
            "capabilities": "FFmpeg editing/grading/EQ, Python overlays/thumbnails, Remotion/HTML video",
        },
        "motor_b_2d_to_film": {
            "active": bool(ffmpeg and py_mods["PIL"]["available"]),
            "components": {
                "pillow": py_mods["PIL"]["available"],
                "opencv": py_mods["cv2"]["available"],
                "comfyui_local": comfy_dir.exists() or bool(comfy_cli),
            },
            "capabilities": "Keyframes, still-to-film parallax/ken-burns, image-to-video prep & finishing",
        },
        "motor_c_blender_3d": {
            "active": bool(blender),
            "components": {
                "blender": blender,
                "gpu_cycles_ready": gpu["detected"],
            },
            "capabilities": "Headless Blender 3D scenes, Clay Mode validation, GPU Cycles/EEVEE rendering",
        },
        "motor_d_ai_video_audio": {
            "active": bool(kokoro_ready or edge_tts or py_mods["faster_whisper"]["available"] or comfy_dir.exists()),
            "components": {
                "kokoro_tts_offline": kokoro_ready,
                "edge_tts": bool(edge_tts),
                "faster_whisper": py_mods["faster_whisper"]["available"],
                "comfyui": comfy_dir.exists() or bool(comfy_cli),
                "watch_skill": bool(watch_cli),
            },
            "capabilities": "Neural TTS sync, Whisper transcription, ComfyUI workflows, Watch-Skill video perception",
        },
    }

    remediations: list[str] = []
    if not ffmpeg or not ffprobe:
        remediations.append("Install FFmpeg: winget install Gyan.FFmpeg (Windows) | brew install ffmpeg (macOS)")
    if not blender:
        remediations.append("Install Blender LTS: winget install BlenderFoundation.Blender | brew install --cask blender")
    if not py_mods["PIL"]["available"] or not py_mods["numpy"]["available"]:
        remediations.append("Install core Python media libs: pip install pillow numpy scipy soundfile")
    if not py_mods["faster_whisper"]["available"]:
        remediations.append("Install local transcription: pip install faster-whisper")
    if not kokoro_ready and not edge_tts:
        remediations.append("Install neural TTS: pip install kokoro-onnx edge-tts")

    installed_skills = discover_installed_skills()
    recommended = ["shot-director", "still-to-film", "remotion-best-practices", "watch"]
    missing_skills = [s for s in recommended if s not in installed_skills]
    if missing_skills:
        remediations.append(
            f"Install companion cinema skills ({', '.join(missing_skills)}): python scripts/cinema.py skills --install all"
        )

    active_count = sum(1 for m in motors.values() if m["active"])
    max_tier = "pro" if (motors["motor_a_code_video"]["active"] and active_count >= 3) else (
        "semi-pro" if motors["motor_a_code_video"]["active"] else "amador"
    )

    return {
        "status": "ok" if motors["motor_a_code_video"]["active"] else "degraded",
        "system": {
            "os": platform.system(),
            "release": platform.release(),
            "python": platform.python_version(),
            "gpu": gpu,
        },
        "binaries": {
            "ffmpeg": {"path": ffmpeg, "version": probe_version(ffmpeg, "-version")},
            "ffprobe": {"path": ffprobe, "version": probe_version(ffprobe, "-version")},
            "blender": {"path": blender, "version": probe_version(blender, "--version")},
            "node": {"path": node, "version": probe_version(node, "--version")},
            "npx": {"path": npx},
            "yt_dlp": {"path": ytdlp, "version": probe_version(ytdlp, "--version")},
            "watch_skill": {"path": watch_cli},
            "comfy_cli": {"path": comfy_cli},
            "edge_tts": {"path": edge_tts},
            "gh": {"path": gh_cli},
        },
        "python_modules": py_mods,
        "kokoro_tts": {
            "ready": kokoro_ready,
            "model_path": str(kokoro_model),
            "voices_path": str(kokoro_voices),
        },
        "motors": motors,
        "recommended_max_tier": max_tier,
        "companion_skills_detected": [
            s for s in installed_skills
            if s in {
                "shot-director",
                "still-to-film",
                "remotion-best-practices",
                "remotion-create",
                "hyperframes",
                "watch",
                "watching-videos",
                "the-loop",
                "comfyui",
                "frontend-design",
            }
        ],
        "remediations": remediations,
    }


def main(argv: Optional[list[str]] = None) -> None:
    parser = argparse.ArgumentParser(
        description="Audit local cinema production engines (FFmpeg, GPU, Blender, TTS, Whisper, companion skills)."
    )
    parser.parse_args(argv)
    report = build_report()
    emit_json(report, exit_code=0)


if __name__ == "__main__":
    main()
