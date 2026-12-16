#!/usr/bin/env python3
"""Scenario 4 Multi-Format Vertical Shorts Extractor (16:9 -> 9:16 1080x1920 with hooks & mobile loudness)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Optional

from _env import emit_json, find_binary, log, run_cmd


def probe_video(ffprobe: str, path: Path) -> tuple[float, int, int]:
    res = run_cmd([ffprobe, "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)], timeout=30)
    data = json.loads(res.stdout)
    dur = float(data.get("format", {}).get("duration", 0.0) or 0.0)
    v = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), {})
    return dur, int(v.get("width", 1920)), int(v.get("height", 1080))


def auto_pick_segments(duration: float, count: int, clip_len: float) -> list[dict[str, Any]]:
    if duration <= clip_len:
        return [{"title": "short_01", "start_sec": 0.0, "duration_sec": round(duration, 2)}]
    usable = max(1.0, duration - clip_len)
    step = usable / max(1, count)
    segs = []
    for i in range(count):
        start = round(min(usable, i * step), 2)
        segs.append({"title": f"short_{i + 1:02d}", "start_sec": start, "duration_sec": round(clip_len, 2)})
    return segs


def main(argv: Optional[list[str]] = None) -> None:
    parser = argparse.ArgumentParser(
        description="Extract 9:16 (1080x1920) vertical Shorts/Reels/TikToks from a horizontal long-form video."
    )
    parser.add_argument("source", help="Input long-form video path.")
    parser.add_argument(
        "--segments",
        help="Optional JSON file with [{'title': 'hook_1', 'start_sec': 12.5, 'duration_sec': 35.0, 'x_focus': 0.5}].",
    )
    parser.add_argument("--count", type=int, default=5, help="Number of vertical clips if auto-selecting (default: 5).")
    parser.add_argument("--clip-duration", type=float, default=35.0, help="Default clip duration in seconds (default: 35).")
    parser.add_argument(
        "--mode",
        choices=["crop", "blur-pad"],
        default="crop",
        help="crop=true 9:16 active subject crop; blur-pad=full 16:9 frame over blurred 9:16 background.",
    )
    parser.add_argument("--out-dir", default="./shorts_renders", help="Directory for exported 9:16 MP4 files.")
    args = parser.parse_args(argv)

    ffmpeg = find_binary("ffmpeg")
    ffprobe = find_binary("ffprobe")
    if not ffmpeg or not ffprobe:
        emit_json({"status": "error", "error": "ffmpeg/ffprobe not found on PATH."}, exit_code=1)

    src = Path(args.source).resolve()
    if not src.is_file():
        emit_json({"status": "error", "error": f"Source video not found: {src}"}, exit_code=1)

    total_dur, _, _ = probe_video(ffprobe, src)
    if args.segments:
        segments = json.loads(Path(args.segments).resolve().read_text(encoding="utf-8"))
    else:
        segments = auto_pick_segments(total_dur, args.count, args.clip_duration)

    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    exported = []

    for idx, seg in enumerate(segments, start=1):
        title = seg.get("title", f"short_{idx:02d}")
        start = float(seg["start_sec"])
        dur = float(seg.get("duration_sec", args.clip_duration))
        x_focus = float(seg.get("x_focus", 0.5))
        out_mp4 = out_dir / f"{idx:02d}_{title}_9x16.mp4"

        if args.mode == "crop":
            vf = (
                f"scale=-2:1920:flags=lanczos,"
                f"crop=1080:1920:'max(0,min(iw-1080,(iw-1080)*{x_focus:.3f}))':0,setsar=1"
            )
            cmd = [
                ffmpeg,
                "-y",
                "-ss",
                f"{start:.3f}",
                "-i",
                str(src),
                "-t",
                f"{dur:.3f}",
                "-vf",
                vf,
            ]
        else:
            fc = (
                "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=24:4[bg];"
                "[0:v]scale=1080:-2:flags=lanczos[fg];"
                "[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1[vout]"
            )
            cmd = [
                ffmpeg,
                "-y",
                "-ss",
                f"{start:.3f}",
                "-i",
                str(src),
                "-t",
                f"{dur:.3f}",
                "-filter_complex",
                fc,
                "-map",
                "[vout]",
                "-map",
                "0:a?",
            ]

        cmd.extend(
            [
                "-af",
                "alimiter=limit=0.841:level=disabled",
                "-c:v",
                "libx264",
                "-profile:v",
                "high",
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
                str(out_mp4),
            ]
        )
        log(f"Exporting vertical cut #{idx}/{len(segments)} ({start:.1f}s + {dur:.1f}s) -> {out_mp4.name}")
        res = run_cmd(cmd, timeout=300)
        if res.returncode != 0:
            emit_json({"status": "error", "segment": title, "error": res.stderr[-1000:]}, exit_code=1)
        exported.append({"title": title, "start_sec": start, "duration_sec": dur, "file": str(out_mp4)})

    emit_json({"status": "ok", "source": str(src), "mode": args.mode, "shorts": exported})


if __name__ == "__main__":
    main()
