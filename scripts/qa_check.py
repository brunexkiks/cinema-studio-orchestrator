#!/usr/bin/env python3
"""Deterministic Phase 4 QA Gate (Agente 01 Supervisor de Pos & QA)."""

from __future__ import annotations

import argparse
import json
import re
import tempfile
from pathlib import Path
from typing import Any, Optional

from _env import emit_json, find_binary, log, maybe_reexec_with_module, run_cmd


def parse_srt_time(tc: str) -> float:
    h, m, rest = tc.strip().split(":")
    s, ms = rest.replace(".", ",").split(",")
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000.0


def audit_subtitles(srt_path: Path) -> list[dict[str, Any]]:
    issues = []
    raw = srt_path.read_text(encoding="utf-8", errors="replace").strip()
    if not raw:
        return issues
    blocks = re.split(r"\n\s*\n", raw)
    for b in blocks:
        lines = [ln.strip() for ln in b.strip().splitlines() if ln.strip()]
        if len(lines) < 3:
            continue
        tc_line = lines[1] if "-->" in lines[1] else lines[0]
        if "-->" not in tc_line:
            continue
        start_s, end_s = [parse_srt_time(p) for p in tc_line.split("-->")]
        text_lines = lines[2:] if tc_line == lines[1] else lines[1:]
        dur = max(0.1, end_s - start_s)
        total_chars = sum(len(x) for x in text_lines)
        cps = total_chars / dur

        if len(text_lines) > 2:
            issues.append(
                {
                    "check": "subtitle_max_lines",
                    "owner": "Agente 03 (Montador)",
                    "detail": f"Cue at {start_s:.2f}s has {len(text_lines)} lines (max allowed: 2).",
                }
            )
        for tl in text_lines:
            if len(tl) > 50:
                issues.append(
                    {
                        "check": "subtitle_line_length",
                        "owner": "Agente 03 (Montador)",
                        "detail": f"Cue at {start_s:.2f}s exceeds 50 chars ({len(tl)} chars): '{tl[:40]}...'",
                    }
                )
        if cps > 17.5:
            issues.append(
                {
                    "check": "subtitle_reading_speed_cps",
                    "owner": "Agente 03 (Montador)",
                    "detail": f"Cue at {start_s:.2f}s has {cps:.1f} CPS (max allowed: 17 CPS).",
                }
            )
    return issues


def check_visuals(ffmpeg: str, video_path: Path, duration: float) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    maybe_reexec_with_module("PIL")
    from PIL import Image, ImageStat

    issues = []
    with tempfile.TemporaryDirectory(prefix="cinema_qa_") as tmp_str:
        tmp = Path(tmp_str)
        # Extract Frame 0 + 16 sampled frames for luminance / strobe check
        f0 = tmp / "frame0.png"
        run_cmd([ffmpeg, "-y", "-ss", "0.0", "-i", str(video_path), "-frames:v", "1", "-vf", "scale=320:-2", str(f0)], timeout=30)

        frame0_luma = 0.0
        if f0.is_file():
            im0 = Image.open(f0).convert("L")
            frame0_luma = round(ImageStat.Stat(im0).mean[0] / 255.0, 4)
            if frame0_luma < 0.015:
                issues.append(
                    {
                        "check": "frame_0_poster",
                        "owner": "Agente 03 (Montador) / Agente 02 (Colorista)",
                        "detail": f"Frame 0 is nearly solid black (luma={frame0_luma}). First frame must be visually composed.",
                    }
                )

        sample_fps = max(1.0, min(6.0, 24.0 / max(1.0, duration)))
        run_cmd(
            [
                ffmpeg,
                "-y",
                "-i",
                str(video_path),
                "-vf",
                f"fps={sample_fps:.2f},scale=160:-2",
                str(tmp / "s_%04d.png"),
            ],
            timeout=60,
        )
        sampled = sorted(tmp.glob("s_*.png"))
        lumas = [ImageStat.Stat(Image.open(p).convert("L")).mean[0] / 255.0 for p in sampled]
        max_jump = 0.0
        for i in range(1, len(lumas)):
            jump = abs(lumas[i] - lumas[i - 1])
            if jump > max_jump:
                max_jump = jump
        if max_jump > 0.52:
            issues.append(
                {
                    "check": "flash_strobe_spike",
                    "owner": "Agente 02 (Colorista & VFX)",
                    "detail": f"Extreme frame-to-frame luminance flash detected (delta={max_jump:.3f} > 0.52).",
                }
            )

    return {"frame_0_luma": frame0_luma, "max_luma_jump": round(max_jump, 4)}, issues


def main(argv: Optional[list[str]] = None) -> None:
    parser = argparse.ArgumentParser(
        description="Run deterministic Phase 4 QA checks (Frame 0, strobe flash, audio clipping, specs, subtitle CPS)."
    )
    parser.add_argument("video", help="Rendered MP4/MOV video file to audit.")
    parser.add_argument("--subtitles", help="Optional .srt file to verify <=17 CPS and <=2 lines.")
    parser.add_argument("--allow-silent", action="store_true", help="Allow videos without an audio track (e.g., silent B-roll take).")
    args = parser.parse_args(argv)

    maybe_reexec_with_module("PIL")

    ffmpeg = find_binary("ffmpeg")
    ffprobe = find_binary("ffprobe")
    if not ffmpeg or not ffprobe:
        emit_json({"status": "error", "error": "ffmpeg/ffprobe required for QA."}, exit_code=1)

    vpath = Path(args.video).resolve()
    if not vpath.is_file():
        emit_json({"status": "error", "error": f"Video not found: {vpath}"}, exit_code=1)

    log(f"Running Agente 01 QA Gate on {vpath.name} ...")
    probe = run_cmd([ffprobe, "-v", "error", "-show_format", "-show_streams", "-of", "json", str(vpath)], timeout=30)
    if probe.returncode != 0:
        emit_json({"status": "error", "error": probe.stderr.strip()}, exit_code=1)

    pdata = json.loads(probe.stdout)
    vstream = next((s for s in pdata.get("streams", []) if s.get("codec_type") == "video"), None)
    astream = next((s for s in pdata.get("streams", []) if s.get("codec_type") == "audio"), None)
    duration = float(pdata.get("format", {}).get("duration", 0.0) or 0.0)

    issues: list[dict[str, Any]] = []
    if not vstream:
        issues.append({"check": "video_stream", "owner": "Agente 03 (Montador)", "detail": "No video stream found."})
        emit_json({"status": "failed", "passed": False, "issues": issues}, exit_code=2)

    width = int(vstream.get("width", 0))
    height = int(vstream.get("height", 0))
    if min(width, height) < 480:
        issues.append(
            {
                "check": "minimum_resolution",
                "owner": "Agente 02 (Colorista & VFX)",
                "detail": f"Resolution {width}x{height} is below 480p minimum threshold.",
            }
        )

    vis_metrics, vis_issues = check_visuals(ffmpeg, vpath, duration)
    issues.extend(vis_issues)

    audio_metrics: dict[str, Any] = {"has_audio": bool(astream)}
    if not astream:
        if not args.allow_silent:
            issues.append(
                {
                    "check": "audio_track_present",
                    "owner": "Agente 04 (Sound Designer)",
                    "detail": "No audio stream present (pass --allow-silent for raw B-roll takes).",
                }
            )
    else:
        vres = run_cmd([ffmpeg, "-hide_banner", "-i", str(vpath), "-af", "volumedetect", "-vn", "-f", "null", "-"], timeout=90)
        stderr = vres.stderr or ""
        mean_m = re.search(r"mean_volume:\s*(-?[0-9.]+)\s*dB", stderr)
        max_m = re.search(r"max_volume:\s*(-?[0-9.]+)\s*dB", stderr)
        mean_db = float(mean_m.group(1)) if mean_m else None
        max_db = float(max_m.group(1)) if max_m else None
        audio_metrics.update({"mean_volume_db": mean_db, "max_volume_db": max_db})

        if max_db is not None and max_db > -0.2:
            issues.append(
                {
                    "check": "zero_clipping",
                    "owner": "Agente 04 (Sound Designer)",
                    "detail": f"Audio peak hits {max_db} dBFS (>= -0.2 dBFS clipping risk). Re-run cinema.py mix with -1.5 dBFS limiter.",
                }
            )
        if mean_db is not None and mean_db < -42.0 and not args.allow_silent:
            issues.append(
                {
                    "check": "audible_loudness",
                    "owner": "Agente 04 (Sound Designer)",
                    "detail": f"Audio track is nearly silent (mean_volume={mean_db} dB < -42 dB).",
                }
            )

    if args.subtitles:
        srt_p = Path(args.subtitles).resolve()
        if srt_p.is_file():
            issues.extend(audit_subtitles(srt_p))

    passed = len(issues) == 0
    emit_json(
        {
            "status": "ok" if passed else "qa_failed",
            "passed": passed,
            "video": str(vpath),
            "specs": {"duration_sec": round(duration, 3), "width": width, "height": height},
            "visual_metrics": vis_metrics,
            "audio_metrics": audio_metrics,
            "issues_count": len(issues),
            "issues": issues,
        },
        exit_code=0 if passed else 2,
    )


if __name__ == "__main__":
    main()
