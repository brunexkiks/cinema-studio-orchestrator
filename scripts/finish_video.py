#!/usr/bin/env python3
"""Phase 4 Video Assembler, Color Grader & Safe-Zone Subtitle Finisher (Agente 03 + Agente 02)."""

from __future__ import annotations

import argparse
import json
import shutil
import tempfile
from pathlib import Path
from typing import Any, Optional

from _env import emit_json, find_binary, log, run_cmd

GRADE_FILTERS = {
    "neutral": "eq=contrast=1.02:saturation=1.02",
    "warm-cinema": "eq=contrast=1.06:brightness=0.01:saturation=1.08,colorbalance=rs=0.03:gs=0.01:bs=-0.03:rh=0.04:bh=-0.03",
    "teal-orange": "eq=contrast=1.09:saturation=1.12,colorbalance=rs=-0.04:gs=0.01:bs=0.06:rh=0.07:gh=0.02:bh=-0.06",
    "bleach-bypass": "eq=contrast=1.18:saturation=0.58:brightness=-0.01",
    "high-contrast": "eq=contrast=1.14:saturation=1.05:gamma=0.96",
}


def ffmpeg_escape_sub_path(path: Path) -> str:
    """Escape a filesystem path for FFmpeg's libass subtitles filter across Windows and POSIX."""
    fwd = str(path.resolve()).replace("\\", "/")
    return fwd.replace(":", r"\:").replace("'", r"\'")


def normalize_shot(
    ffmpeg: str,
    shot: dict[str, Any],
    idx: int,
    tmp_dir: Path,
    width: int,
    height: int,
    fps: int,
) -> Path:
    src = Path(shot["path"]).resolve()
    if not src.is_file():
        raise FileNotFoundError(f"Shot media not found: {src}")

    out_seg = tmp_dir / f"norm_{idx:03d}.mp4"
    is_image = src.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}
    scale_pad = (
        f"scale={width}:{height}:flags=lanczos:force_original_aspect_ratio=decrease,"
        f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:black,setsar=1,fps={fps}"
    )

    if is_image:
        dur = float(shot.get("duration_sec", 3.0))
        zoom = shot.get("motion", "push-in")
        total_frames = max(2, int(round(dur * fps)))
        if zoom == "push-in":
            vf = (
                f"scale={width * 2}:{height * 2}:flags=lanczos,"
                f"zoompan=z='min(zoom+0.0009,1.12)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
                f":d={total_frames}:s={width}x{height}:fps={fps},setsar=1"
            )
        else:
            vf = scale_pad
        cmd = [
            ffmpeg,
            "-y",
            "-loop",
            "1",
            "-i",
            str(src),
            "-t",
            f"{dur:.3f}",
            "-vf",
            vf,
            "-an",
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-crf",
            "16",
            "-pix_fmt",
            "yuv420p",
            str(out_seg),
        ]
    else:
        cmd = [ffmpeg, "-y"]
        if "in_sec" in shot and shot["in_sec"] is not None:
            cmd.extend(["-ss", f"{float(shot['in_sec']):.3f}"])
        cmd.extend(["-i", str(src)])
        if "duration_sec" in shot and shot["duration_sec"] is not None:
            cmd.extend(["-t", f"{float(shot['duration_sec']):.3f}"])
        elif "out_sec" in shot and shot["out_sec"] is not None:
            in_s = float(shot.get("in_sec", 0.0) or 0.0)
            cmd.extend(["-t", f"{max(0.1, float(shot['out_sec']) - in_s):.3f}"])

        speed = float(shot.get("speed", 1.0) or 1.0)
        vf = f"setpts={1.0 / speed:.4f}*PTS,{scale_pad}" if abs(speed - 1.0) > 0.01 else scale_pad
        cmd.extend(
            [
                "-vf",
                vf,
                "-c:v",
                "libx264",
                "-preset",
                "fast",
                "-crf",
                "16",
                "-pix_fmt",
                "yuv420p",
                "-ar",
                "48000",
                "-ac",
                "2",
                "-c:a",
                "aac",
                str(out_seg),
            ]
        )

    res = run_cmd(cmd, timeout=300)
    if res.returncode != 0:
        raise RuntimeError(f"Failed normalizing shot #{idx + 1} ({src.name}): {res.stderr[-800:]}")
    return out_seg


def main(argv: Optional[list[str]] = None) -> None:
    parser = argparse.ArgumentParser(
        description="Assemble normalized shots, apply color grading, mux master audio (continuous J/L-cut flow), and burn safe-zone subtitles."
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--manifest", help="Path to edit_manifest.json.")
    group.add_argument("--clips", nargs="+", help="Direct list of video clips or images to assemble.")
    parser.add_argument("--audio", help="Master mixed audio WAV/MP3 (replaces scratch clip audio for fluid J/L-cut continuity).")
    parser.add_argument("--subtitles", help="Optional .srt file to burn into safe zones.")
    parser.add_argument("--grade", choices=list(GRADE_FILTERS.keys()), help="Color grade preset.")
    parser.add_argument("--width", type=int, help="Target output width (default: 1920 or manifest).")
    parser.add_argument("--height", type=int, help="Target output height (default: 1080 or manifest).")
    parser.add_argument("--fps", type=int, help="Target FPS (default: 24 or manifest).")
    parser.add_argument("--vignette", action="store_true", help="Add subtle optical vignette.")
    parser.add_argument("--out", required=True, help="Final H.264 MP4 output path.")
    args = parser.parse_args(argv)

    ffmpeg = find_binary("ffmpeg")
    if not ffmpeg:
        emit_json({"status": "error", "error": "ffmpeg not found on PATH."}, exit_code=1)

    if args.manifest:
        m_data = json.loads(Path(args.manifest).resolve().read_text(encoding="utf-8"))
        width = int(args.width or m_data.get("width", 1920))
        height = int(args.height or m_data.get("height", 1080))
        fps = int(args.fps or m_data.get("fps", 24))
        grade = args.grade or m_data.get("grade", "warm-cinema")
        shots = m_data.get("shots", [])
    else:
        width = int(args.width or 1920)
        height = int(args.height or 1080)
        fps = int(args.fps or 24)
        grade = args.grade or "warm-cinema"
        shots = [{"path": c} for c in args.clips]

    if not shots:
        emit_json({"status": "error", "error": "No shots provided in manifest or --clips."}, exit_code=1)

    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="cinema_fin_") as tmp_str:
        tmp = Path(tmp_str)
        log(f"Normalizing {len(shots)} shot(s) to {width}x{height} @ {fps}fps...")
        norm_segments = [normalize_shot(ffmpeg, s, i, tmp, width, height, fps) for i, s in enumerate(shots)]

        concat_txt = tmp / "concat.txt"
        concat_lines = [f"file '{str(p).replace(chr(92), '/')}'" for p in norm_segments]
        concat_txt.write_text("\n".join(concat_lines) + "\n", encoding="utf-8")

        assembled = tmp / "assembled.mp4"
        res_cat = run_cmd(
            [ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(assembled)],
            timeout=300,
        )
        if res_cat.returncode != 0:
            emit_json({"status": "error", "error": res_cat.stderr[-1000:]}, exit_code=1)

        vf_parts = [GRADE_FILTERS.get(grade, GRADE_FILTERS["neutral"])]
        if args.vignette:
            vf_parts.append("vignette=PI/6")

        if args.subtitles:
            srt_src = Path(args.subtitles).resolve()
            if srt_src.is_file():
                # Copy SRT into temp dir with clean ASCII filename to avoid path-quoting edge cases
                local_srt = tmp / "subs.srt"
                shutil.copy2(srt_src, local_srt)
                esc_srt = ffmpeg_escape_sub_path(local_srt)
                margin_v = 110 if height > width else 48
                font_size = 15 if height > width else 18
                style = (
                    f"FontName=Arial,FontSize={font_size},Bold=1,"
                    f"PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,"
                    f"Outline=2,Shadow=1,Alignment=2,MarginV={margin_v}"
                )
                vf_parts.append(f"subtitles='{esc_srt}':force_style='{style}'")

        cmd_fin = [ffmpeg, "-y", "-i", str(assembled)]
        if args.audio:
            aud_path = Path(args.audio).resolve()
            if not aud_path.is_file():
                emit_json({"status": "error", "error": f"Audio file not found: {aud_path}"}, exit_code=1)
            cmd_fin.extend(["-i", str(aud_path), "-map", "0:v:0", "-map", "1:a:0", "-shortest"])

        cmd_fin.extend(
            [
                "-vf",
                ",".join(vf_parts),
                "-c:v",
                "libx264",
                "-profile:v",
                "high",
                "-preset",
                "medium",
                "-crf",
                "18",
                "-pix_fmt",
                "yuv420p",
                "-movflags",
                "+faststart",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-ar",
                "48000",
                str(out_path),
            ]
        )
        log(f"Applying grade '{grade}' and mastering final cut -> {out_path.name}")
        res_fin = run_cmd(cmd_fin, timeout=600)
        if res_fin.returncode != 0:
            emit_json({"status": "error", "error": res_fin.stderr[-1200:]}, exit_code=1)

    emit_json(
        {
            "status": "ok",
            "final_video": str(out_path),
            "shots_assembled": len(shots),
            "resolution": [width, height],
            "fps": fps,
            "grade": grade,
            "master_audio_muxed": bool(args.audio),
            "subtitles_burned": bool(args.subtitles),
        }
    )


if __name__ == "__main__":
    main()
