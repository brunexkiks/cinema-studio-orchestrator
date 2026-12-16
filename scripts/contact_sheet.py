#!/usr/bin/env python3
"""Generate labeled timecoded PNG contact sheets from a video file or frame folder."""

from __future__ import annotations

import argparse
import json
import math
import tempfile
from pathlib import Path
from typing import Optional

from _env import emit_json, find_binary, log, maybe_reexec_with_module, run_cmd


def probe_duration(ffprobe: str, video_path: Path) -> float:
    res = run_cmd(
        [
            ffprobe,
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "json",
            str(video_path),
        ],
        timeout=20,
    )
    if res.returncode == 0 and res.stdout.strip():
        data = json.loads(res.stdout)
        return float(data.get("format", {}).get("duration", 0.0) or 0.0)
    return 0.0


def fmt_tc(sec: float) -> str:
    mins = int(sec // 60)
    rem = sec - mins * 60
    return f"{mins:02d}:{rem:05.2f}"


def build_contact_sheet(
    source: Path,
    out_path: Path,
    cols: int = 4,
    rows: int = 3,
    thumb_width: int = 420,
) -> dict:
    maybe_reexec_with_module("PIL")
    from PIL import Image, ImageDraw, ImageFont

    total_cells = max(1, cols * rows)
    frames: list[tuple[Path, str]] = []

    with tempfile.TemporaryDirectory(prefix="cinema_cs_") as tmp_str:
        tmp = Path(tmp_str)
        if source.is_dir():
            imgs = sorted(
                [p for p in source.iterdir() if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}]
            )
            if not imgs:
                raise RuntimeError(f"No images found in directory: {source}")
            step = max(1, len(imgs) / total_cells)
            for idx in range(min(total_cells, len(imgs))):
                pick = imgs[min(len(imgs) - 1, int(idx * step))]
                frames.append((pick, f"#{idx + 1:02d} {pick.name}"))
        else:
            ffmpeg = find_binary("ffmpeg")
            ffprobe = find_binary("ffprobe")
            if not ffmpeg or not ffprobe:
                raise RuntimeError("ffmpeg/ffprobe not found on PATH.")
            dur = probe_duration(ffprobe, source)
            if dur <= 0.05:
                timestamps = [0.0]
            else:
                # Always include Frame 0 (t=0.0) so Agent 01 QA sees the poster frame!
                timestamps = [
                    round((dur * 0.98) * (i / max(1, total_cells - 1)), 3)
                    for i in range(total_cells)
                ]
            for i, ts in enumerate(timestamps):
                img_p = tmp / f"cell_{i:03d}.png"
                cmd = [
                    ffmpeg,
                    "-y",
                    "-ss",
                    f"{ts:.3f}",
                    "-i",
                    str(source),
                    "-frames:v",
                    "1",
                    "-vf",
                    f"scale={thumb_width}:-2",
                    str(img_p),
                ]
                run_cmd(cmd, timeout=30)
                if img_p.is_file():
                    frames.append((img_p, f"#{i + 1:02d} | {fmt_tc(ts)}"))

        if not frames:
            raise RuntimeError(f"Could not extract any frames from {source}")

        sample = Image.open(frames[0][0]).convert("RGB")
        cell_w = thumb_width
        cell_h = int(sample.height * (thumb_width / max(1, sample.width)))
        pad = 10
        header_h = 40
        actual_rows = math.ceil(len(frames) / cols)
        sheet_w = pad + cols * (cell_w + pad)
        sheet_h = header_h + pad + actual_rows * (cell_h + pad)

        canvas = Image.new("RGB", (sheet_w, sheet_h), (18, 18, 22))
        draw = ImageDraw.Draw(canvas)
        font = ImageFont.load_default()
        draw.text((pad, 12), f"CINEMA STUDIO CONTACT SHEET — {source.name}", fill=(235, 235, 240), font=font)

        for idx, (fp, label) in enumerate(frames):
            r = idx // cols
            c = idx % cols
            x = pad + c * (cell_w + pad)
            y = header_h + pad + r * (cell_h + pad)
            im = Image.open(fp).convert("RGB").resize((cell_w, cell_h), Image.Resampling.LANCZOS)
            canvas.paste(im, (x, y))
            draw.rectangle([x, y + cell_h - 22, x + min(cell_w, 165), y + cell_h], fill=(0, 0, 0))
            draw.text((x + 6, y + cell_h - 17), label, fill=(255, 220, 90), font=font)

        out_path.parent.mkdir(parents=True, exist_ok=True)
        canvas.save(out_path, format="PNG")

    return {
        "status": "ok",
        "source": str(source),
        "contact_sheet": str(out_path),
        "frames_sampled": len(frames),
        "grid": f"{cols}x{rows}",
    }


def main(argv: Optional[list[str]] = None) -> None:
    parser = argparse.ArgumentParser(description="Build a labeled timecoded PNG contact sheet from video or images.")
    parser.add_argument("source", help="Input video file or directory of frame images.")
    parser.add_argument("--cols", type=int, default=4, help="Columns in contact sheet (default: 4).")
    parser.add_argument("--rows", type=int, default=3, help="Rows in contact sheet (default: 3).")
    parser.add_argument("--thumb-width", type=int, default=420, help="Cell width in pixels (default: 420).")
    parser.add_argument("--out", help="Output PNG file path (default: <source>_contact_sheet.png).")
    args = parser.parse_args(argv)

    src = Path(args.source).resolve()
    if not src.exists():
        emit_json({"status": "error", "error": f"Source not found: {src}"}, exit_code=1)

    out = Path(args.out).resolve() if args.out else src.parent / f"{src.stem}_contact_sheet.png"
    log(f"Building {args.cols}x{args.rows} contact sheet for {src.name} ...")
    result = build_contact_sheet(src, out, cols=args.cols, rows=args.rows, thumb_width=args.thumb_width)
    emit_json(result)


if __name__ == "__main__":
    main()
