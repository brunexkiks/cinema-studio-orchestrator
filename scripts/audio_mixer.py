#!/usr/bin/env python3
"""StudioBinder 3-Layer Audio Mixer (Voice EQ + Background -1200Hz Vocal Pocket + Ducking + Foley + -1.5 dBFS Limiter)."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any, Optional

from _env import emit_json, find_binary, log, run_cmd


def measure_volume(ffmpeg: str, path: Path) -> dict[str, Optional[float]]:
    res = run_cmd([ffmpeg, "-hide_banner", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"], timeout=60)
    stderr = res.stderr or ""
    mean_m = re.search(r"mean_volume:\s*(-?[0-9.]+)\s*dB", stderr)
    max_m = re.search(r"max_volume:\s*(-?[0-9.]+)\s*dB", stderr)
    return {
        "mean_db": float(mean_m.group(1)) if mean_m else None,
        "max_db": float(max_m.group(1)) if max_m else None,
    }


def main(argv: Optional[list[str]] = None) -> None:
    parser = argparse.ArgumentParser(
        description="Mix Dialogue/Voice + Music + Ambience + timed Foley/SFX with StudioBinder EQ and -1.5 dBFS peak ceiling."
    )
    parser.add_argument("--voice", required=True, help="Primary dialogue/narration WAV/MP3.")
    parser.add_argument("--music", help="Optional music score file.")
    parser.add_argument("--music-gain-db", type=float, default=-16.0, help="Base music level in dB (default: -16).")
    parser.add_argument("--ambience", help="Optional continuous room-tone / ambience audio file.")
    parser.add_argument("--ambience-gain-db", type=float, default=-22.0, help="Ambience level in dB (default: -22).")
    parser.add_argument(
        "--sfx-config",
        help="Optional JSON file listing timed Foley/SFX events: [{'file': 'hit.wav', 'at_sec': 2.4, 'gain_db': -6}].",
    )
    parser.add_argument("--duration", type=float, help="Optional explicit target duration in seconds.")
    parser.add_argument("--out", required=True, help="Output 48kHz WAV path.")
    args = parser.parse_args(argv)

    ffmpeg = find_binary("ffmpeg")
    if not ffmpeg:
        emit_json({"status": "error", "error": "ffmpeg not found on PATH."}, exit_code=1)

    voice_path = Path(args.voice).resolve()
    if not voice_path.is_file():
        emit_json({"status": "error", "error": f"Voice file not found: {voice_path}"}, exit_code=1)

    inputs: list[str] = ["-i", str(voice_path)]
    filters: list[str] = []

    # StudioBinder Voice EQ: HPF 85Hz, +3dB @ 160Hz (weight), +2.6dB @ 5kHz (presence), +1.8dB @ 7.5kHz (clarity)
    voice_chain = (
        "[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,"
        "highpass=f=85,"
        "equalizer=f=160:t=q:w=1.1:g=3.0,"
        "equalizer=f=5000:t=q:w=1.2:g=2.6,"
        "equalizer=f=7500:t=q:w=1.5:g=1.8,"
        "acompressor=threshold=-18dB:ratio=2.5:attack=15:release=180"
    )
    has_bg = bool(args.music or args.ambience)
    if has_bg:
        filters.append(f"{voice_chain},asplit=2[vox_main][vox_sc]")
    else:
        filters.append(f"{voice_chain}[vox_main]")

    bg_nodes: list[str] = []
    next_idx = 1

    if args.music:
        m_path = Path(args.music).resolve()
        if not m_path.is_file():
            emit_json({"status": "error", "error": f"Music file not found: {m_path}"}, exit_code=1)
        inputs.extend(["-stream_loop", "-1", "-i", str(m_path)])
        filters.append(f"[{next_idx}:a]aresample=48000,volume={args.music_gain_db}dB[mus]")
        bg_nodes.append("[mus]")
        next_idx += 1

    if args.ambience:
        a_path = Path(args.ambience).resolve()
        if not a_path.is_file():
            emit_json({"status": "error", "error": f"Ambience file not found: {a_path}"}, exit_code=1)
        inputs.extend(["-stream_loop", "-1", "-i", str(a_path)])
        filters.append(f"[{next_idx}:a]aresample=48000,volume={args.ambience_gain_db}dB[amb]")
        bg_nodes.append("[amb]")
        next_idx += 1

    mix_inputs = ["[vox_main]"]

    if bg_nodes:
        if len(bg_nodes) == 1:
            bg_raw = bg_nodes[0]
        else:
            filters.append(f"{''.join(bg_nodes)}amix=inputs={len(bg_nodes)}:normalize=0[bg_sum]")
            bg_raw = "[bg_sum]"
        # Cut 1200 Hz on background bus to carve vocal pocket + sidechain duck when voice speaks
        filters.append(
            f"{bg_raw}equalizer=f=1200:t=q:w=1.0:g=-6.0[bg_eq];"
            f"[bg_eq][vox_sc]sidechaincompress=threshold=0.03:ratio=4:attack=25:release=350[bg_ducked]"
        )
        mix_inputs.append("[bg_ducked]")

    if args.sfx_config:
        sfx_cfg_path = Path(args.sfx_config).resolve()
        events = json.loads(sfx_cfg_path.read_text(encoding="utf-8"))
        for s_idx, ev in enumerate(events):
            sf_path = Path(ev["file"]).resolve()
            if not sf_path.is_file():
                log(f"Warning: SFX file missing, skipping: {sf_path}")
                continue
            delay_ms = max(0, int(round(float(ev.get("at_sec", 0.0)) * 1000)))
            gain_db = float(ev.get("gain_db", -6.0))
            inputs.extend(["-i", str(sf_path)])
            node = f"[sfx_{s_idx}]"
            filters.append(
                f"[{next_idx}:a]aresample=48000,volume={gain_db}dB,adelay={delay_ms}|{delay_ms}{node}"
            )
            mix_inputs.append(node)
            next_idx += 1

    # Sum tracks without FFmpeg's automatic 1/N attenuation, then enforce -1.5 dBFS true ceiling
    if len(mix_inputs) == 1:
        filters.append(f"{mix_inputs[0]}alimiter=limit=0.841:level=disabled[aout]")
    else:
        filters.append(
            f"{''.join(mix_inputs)}amix=inputs={len(mix_inputs)}:duration=first:dropout_transition=0:normalize=0,"
            f"alimiter=limit=0.841:level=disabled[aout]"
        )

    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    cmd = [
        ffmpeg,
        "-y",
        *inputs,
        "-filter_complex",
        ";".join(filters),
        "-map",
        "[aout]",
        "-ar",
        "48000",
        "-ac",
        "2",
        "-c:a",
        "pcm_s16le",
    ]
    if args.duration:
        cmd.extend(["-t", f"{args.duration:.3f}"])
    cmd.append(str(out_path))

    log(f"Mixing {len(mix_inputs)} audio buses with vocal-pocket EQ (-1200 Hz) and -1.5 dBFS limiter...")
    res = run_cmd(cmd, timeout=180)
    if res.returncode != 0:
        emit_json({"status": "error", "error": res.stderr[-1200:]}, exit_code=1)

    vol = measure_volume(ffmpeg, out_path)
    emit_json(
        {
            "status": "ok",
            "final_mix_wav": str(out_path),
            "buses_mixed": len(mix_inputs),
            "measured_mean_db": vol["mean_db"],
            "measured_max_db": vol["max_db"],
            "eq_applied": {
                "voice": "HPF 85Hz, +3dB@160Hz, +2.6dB@5kHz, +1.8dB@7.5kHz",
                "background": "-6dB@1200Hz vocal pocket + sidechain ducking",
                "ceiling": "-1.5 dBFS peak limiter",
            },
        }
    )


if __name__ == "__main__":
    main()
