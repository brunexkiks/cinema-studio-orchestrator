#!/usr/bin/env python3
"""YouTube Outlier Thumbnail 3D Typography & A/B Variant Renderer (Passo YT-3)."""

from __future__ import annotations

import argparse
import platform
from pathlib import Path
from typing import Optional

from _env import emit_json, log, maybe_reexec_with_module


def find_bold_font() -> Optional[str]:
    candidates = []
    if platform.system() == "Windows":
        win_fonts = Path(r"C:\Windows\Fonts")
        candidates.extend(
            [
                win_fonts / "impact.ttf",
                win_fonts / "ariblk.ttf",
                win_fonts / "arialbd.ttf",
                win_fonts / "segoeuib.ttf",
            ]
        )
    elif platform.system() == "Darwin":
        candidates.extend(
            [
                Path("/System/Library/Fonts/Supplemental/Impact.ttf"),
                Path("/System/Library/Fonts/Supplemental/Arial Black.ttf"),
                Path("/System/Library/Fonts/Helvetica.ttc"),
            ]
        )
    else:
        candidates.extend(
            [
                Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
                Path("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"),
            ]
        )
    for c in candidates:
        if c.is_file():
            return str(c)
    return None


def parse_hex_color(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.strip().lstrip("#")
    if len(h) == 6:
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)
    return (255, 42, 42, 255)


def render_single_thumbnail(
    base_img_path: Path,
    text: str,
    position: str,
    accent_hex: str,
    tilt_deg: float,
    out_path: Path,
    width: int = 1920,
    height: int = 1080,
) -> dict:
    from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

    base = Image.open(base_img_path).convert("RGBA")
    # Center-crop/resize to true 16:9
    src_ratio = base.width / max(1, base.height)
    dst_ratio = width / float(height)
    if src_ratio > dst_ratio:
        new_w = int(base.height * dst_ratio)
        left = (base.width - new_w) // 2
        base = base.crop((left, 0, left + new_w, base.height))
    elif src_ratio < dst_ratio:
        new_h = int(base.width / dst_ratio)
        top = (base.height - new_h) // 2
        base = base.crop((0, top, base.width, top + new_h))
    base = base.resize((width, height), Image.Resampling.LANCZOS)
    base = ImageEnhance.Contrast(base).enhance(1.06)

    words = text.strip().upper().split()
    if len(words) <= 2:
        lines = words
    else:
        mid = (len(words) + 1) // 2
        lines = [" ".join(words[:mid]), " ".join(words[mid:])]

    zone_w = int(width * 0.42)
    font_path = find_bold_font()
    font_size = int(height * 0.165)

    while font_size > 48:
        font = ImageFont.truetype(font_path, font_size) if font_path else ImageFont.load_default()
        dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
        max_lw = max(dummy.textbbox((0, 0), ln, font=font, stroke_width=6)[2] for ln in lines)
        if max_lw <= zone_w or not font_path:
            break
        font_size -= 8

    txt_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    soft_shadow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw_txt = ImageDraw.Draw(txt_layer)
    draw_sh = ImageDraw.Draw(soft_shadow)

    line_gap = int(font_size * 1.10)
    block_h = line_gap * len(lines)
    if position == "left":
        base_x = int(width * 0.055)
        base_y = int((height - block_h) * 0.44)
    elif position == "right":
        base_x = int(width * 0.54)
        base_y = int((height - block_h) * 0.44)
    else:  # top-left
        base_x = int(width * 0.055)
        base_y = int(height * 0.08)

    accent = parse_hex_color(accent_hex)

    for idx, ln in enumerate(lines):
        y = base_y + idx * line_gap
        # Soft ambient drop shadow
        draw_sh.text((base_x + 14, y + 18), ln, font=font, fill=(0, 0, 0, 150))
        # 8 solid 3D extrusion layers (viral-youtube-thumbnails Step 4 spec)
        for depth in range(10, 0, -1):
            draw_txt.text(
                (base_x + depth, y + depth),
                ln,
                font=font,
                fill=accent,
                stroke_width=5,
                stroke_fill=(20, 20, 24, 255),
            )
        # Main crisp white face with dark stroke
        draw_txt.text(
            (base_x, y),
            ln,
            font=font,
            fill=(255, 255, 255, 255),
            stroke_width=6,
            stroke_fill=(18, 18, 22, 255),
        )

    soft_shadow = soft_shadow.filter(ImageFilter.GaussianBlur(radius=11))
    if abs(tilt_deg) > 0.1:
        center = (base_x + zone_w // 2, base_y + block_h // 2)
        soft_shadow = soft_shadow.rotate(tilt_deg, resample=Image.Resampling.BICUBIC, center=center)
        txt_layer = txt_layer.rotate(tilt_deg, resample=Image.Resampling.BICUBIC, center=center)

    comp = Image.alpha_composite(base, soft_shadow)
    comp = Image.alpha_composite(comp, txt_layer).convert("RGB")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    comp.save(out_path, format="PNG")

    # Also save 160px mobile preview check so Director/Agent 01 can verify <1s mobile legibility
    preview_160 = out_path.with_name(f"{out_path.stem}_160px_check.png")
    comp.resize((160, 90), Image.Resampling.LANCZOS).save(preview_160, format="PNG")

    return {
        "text": text,
        "word_count": len(words),
        "position": position,
        "thumbnail": str(out_path),
        "mobile_160px_check": str(preview_160),
    }


def main(argv: Optional[list[str]] = None) -> None:
    parser = argparse.ArgumentParser(
        description="Render viral YouTube 16:9 thumbnails with 3D extruded 2-4 word typography + 160px mobile legibility check."
    )
    parser.add_argument("--image", required=True, help="Input 16:9 base frame (clean empty 35-45%% title zone).")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--text", help="Single 2-4 word hook text (complements, never repeats the video title).")
    group.add_argument(
        "--ab-texts",
        help="Pipe-separated 2-3 texts for YouTube Test & Compare A/B variants (e.g., 'EM 90 DIAS|0 -> 100K|SEM SORTE').",
    )
    parser.add_argument("--position", choices=["left", "right", "top-left"], default="left", help="Empty 35-45%% zone.")
    parser.add_argument("--accent", default="#FF2A2A", help="3D extrusion hex color (default: #FF2A2A YouTube red).")
    parser.add_argument("--tilt", type=float, default=-2.0, help="Subtle perspective tilt in degrees (default: -2.0).")
    parser.add_argument("--out", required=True, help="Output PNG path (or base path for --ab-texts).")
    args = parser.parse_args(argv)

    maybe_reexec_with_module("PIL")

    img_path = Path(args.image).resolve()
    if not img_path.is_file():
        emit_json({"status": "error", "error": f"Base image not found: {img_path}"}, exit_code=1)

    out_base = Path(args.out).resolve()
    variants = []
    if args.ab_texts:
        texts = [t.strip() for t in args.ab_texts.split("|") if t.strip()]
        for idx, t in enumerate(texts):
            letter = chr(ord("A") + idx)
            v_out = out_base.with_name(f"{out_base.stem}_{letter}.png")
            log(f"Rendering A/B thumbnail variant {letter} ('{t}') -> {v_out.name}")
            variants.append(render_single_thumbnail(img_path, t, args.position, args.accent, args.tilt, v_out))
    else:
        log(f"Rendering thumbnail ('{args.text}') -> {out_base.name}")
        variants.append(render_single_thumbnail(img_path, args.text, args.position, args.accent, args.tilt, out_base))

    warnings = [
        f"Variant '{v['text']}' has {v['word_count']} words (recommended: 2-4 words)."
        for v in variants
        if v["word_count"] > 4
    ]
    emit_json({"status": "ok", "variants": variants, "warnings": warnings})


if __name__ == "__main__":
    main()
