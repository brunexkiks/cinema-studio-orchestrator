#!/usr/bin/env python3
"""Analyze raw videos and reference pacing (scene cuts, shot cadence, silence gaps, loudness, Whisper transcript)."""

from __future__ import annotations

import argparse
import json
import re
import statistics
from pathlib import Path
from typing import Any, Optional

from _env import emit_json, find_binary, has_python_module, log, maybe_reexec_with_module, run_cmd
from contact_sheet import build_contact_sheet


def resolve_input_media(spec: str, out_dir: Path) -> Path:
    """Resolve a local path or download a reference URL via yt-dlp."""
    if spec.startswith(("http://", "https://")):
        ytdlp = find_binary("yt-dlp")
        if not ytdlp:
            raise RuntimeError(f"URL provided ({spec}) but 'yt-dlp' is not installed.")
        dl_dir = out_dir / "downloaded_refs"
        dl_dir.mkdir(parents=True, exist_ok=True)
        out_tmpl = str(dl_dir / "%(id)s.%(ext)s")
        log(f"Downloading reference video via yt-dlp: {spec}")
        res = run_cmd(
            [ytdlp, "--no-playlist", "-f", "mp4/best[height<=1080]/best", "-o", out_tmpl, spec],
            timeout=240,
        )
        if res.returncode != 0:
            raise RuntimeError(f"yt-dlp failed: {res.stderr.strip()}")
        files = sorted(dl_dir.glob("*.*"), key=lambda p: p.stat().st_mtime, reverse=True)
        if not files:
            raise RuntimeError("yt-dlp succeeded but no output file was found.")
        return files[0]

    path = Path(spec).resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Media file not found: {path}")
    return path


def probe_specs(ffprobe: str, path: Path) -> dict[str, Any]:
    res = run_cmd(
        [ffprobe, "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)],
        timeout=30,
    )
    if res.returncode != 0:
        raise RuntimeError(f"ffprobe failed on {path}: {res.stderr.strip()}")
    raw = json.loads(res.stdout)
    v_stream = next((s for s in raw.get("streams", []) if s.get("codec_type") == "video"), {})
    a_stream = next((s for s in raw.get("streams", []) if s.get("codec_type") == "audio"), {})

    fps_str = v_stream.get("r_frame_rate", "24/1")
    try:
        num, den = fps_str.split("/")
        fps = round(float(num) / max(1.0, float(den)), 3)
    except Exception:
        fps = 24.0

    duration = float(raw.get("format", {}).get("duration", 0.0) or 0.0)
    width = int(v_stream.get("width", 0) or 0)
    height = int(v_stream.get("height", 0) or 0)
    aspect = "9:16" if height > width else ("1:1" if width == height and width > 0 else "16:9")

    return {
        "duration_sec": round(duration, 3),
        "width": width,
        "height": height,
        "aspect_guess": aspect,
        "fps": fps,
        "video_codec": v_stream.get("codec_name"),
        "has_audio": bool(a_stream),
        "audio_codec": a_stream.get("codec_name"),
        "sample_rate": int(a_stream.get("sample_rate", 0) or 0) if a_stream else 0,
    }


def detect_cuts_and_rhythm(ffmpeg: str, path: Path, duration: float, threshold: float = 0.28) -> dict[str, Any]:
    cmd = [
        ffmpeg,
        "-hide_banner",
        "-i",
        str(path),
        "-vf",
        f"select='gt(scene,{threshold})',showinfo",
        "-an",
        "-f",
        "null",
        "-",
    ]
    res = run_cmd(cmd, timeout=180)
    pts_matches = re.findall(r"pts_time:([0-9]+\.?[0-9]*)", res.stderr or "")
    cut_times = sorted({round(float(t), 3) for t in pts_matches if 0.08 < float(t) < max(0.1, duration - 0.08)})

    boundaries = [0.0, *cut_times, round(duration, 3)] if duration > 0 else [0.0]
    shot_lengths = [
        round(boundaries[i + 1] - boundaries[i], 3)
        for i in range(len(boundaries) - 1)
        if (boundaries[i + 1] - boundaries[i]) > 0.04
    ]
    avg_shot = round(statistics.mean(shot_lengths), 3) if shot_lengths else round(duration, 3)
    med_shot = round(statistics.median(shot_lengths), 3) if shot_lengths else round(duration, 3)
    cuts_per_min = round((len(cut_times) / max(1.0, duration)) * 60.0, 2)

    if avg_shot <= 1.8:
        profile = "hyper-fast-montage"
    elif avg_shot <= 3.2:
        profile = "dynamic-short-form"
    elif avg_shot <= 5.5:
        profile = "cinematic-fluid"
    else:
        profile = "contemplative-long-take"

    return {
        "cut_count": len(cut_times),
        "cut_timestamps_sec": cut_times[:120],
        "shot_count": len(shot_lengths),
        "avg_shot_sec": avg_shot,
        "median_shot_sec": med_shot,
        "min_shot_sec": min(shot_lengths) if shot_lengths else 0.0,
        "max_shot_sec": max(shot_lengths) if shot_lengths else 0.0,
        "cuts_per_min": cuts_per_min,
        "pacing_profile": profile,
    }


def analyze_audio_and_silences(ffmpeg: str, path: Path) -> dict[str, Any]:
    cmd = [
        ffmpeg,
        "-hide_banner",
        "-i",
        str(path),
        "-af",
        "volumedetect,silencedetect=noise=-34dB:d=0.18",
        "-vn",
        "-f",
        "null",
        "-",
    ]
    res = run_cmd(cmd, timeout=120)
    stderr = res.stderr or ""
    mean_m = re.search(r"mean_volume:\s*(-?[0-9.]+)\s*dB", stderr)
    max_m = re.search(r"max_volume:\s*(-?[0-9.]+)\s*dB", stderr)
    silences = [float(x) for x in re.findall(r"silence_duration:\s*([0-9.]+)", stderr)]

    return {
        "mean_volume_db": float(mean_m.group(1)) if mean_m else None,
        "max_volume_db": float(max_m.group(1)) if max_m else None,
        "silence_gaps_count": len(silences),
        "total_silence_sec": round(sum(silences), 3),
        "median_pause_sec": round(statistics.median(silences), 3) if silences else 0.06,
    }


def transcribe_media(path: Path, model_size: str = "base") -> list[dict[str, Any]]:
    ok, _ = has_python_module("faster_whisper")
    if not ok:
        log("faster-whisper not available; skipping transcription.")
        return []
    maybe_reexec_with_module("faster_whisper")
    from faster_whisper import WhisperModel

    log(f"Transcribing {path.name} with faster-whisper ({model_size})...")
    try:
        model = WhisperModel(model_size, device="auto", compute_type="int8")
    except Exception:
        model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, _ = model.transcribe(str(path), vad_filter=True)
    out = []
    for seg in segments:
        out.append(
            {
                "start": round(float(seg.start), 3),
                "end": round(float(seg.end), 3),
                "text": seg.text.strip(),
            }
        )
    return out


def analyze_single(
    media_path: Path,
    ffmpeg: str,
    ffprobe: str,
    out_dir: Path,
    scene_threshold: float,
    do_transcribe: bool,
    do_sheet: bool,
) -> dict[str, Any]:
    log(f"Analyzing media: {media_path.name}")
    specs = probe_specs(ffprobe, media_path)
    rhythm = detect_cuts_and_rhythm(ffmpeg, media_path, specs["duration_sec"], threshold=scene_threshold)
    audio = analyze_audio_and_silences(ffmpeg, media_path) if specs["has_audio"] else {"has_audio": False}
    transcript = transcribe_media(media_path) if (do_transcribe and specs["has_audio"]) else []
    sheet_path = None
    if do_sheet and specs["width"] > 0:
        sheet_file = out_dir / f"{media_path.stem}_contact_sheet.png"
        build_contact_sheet(media_path, sheet_file, cols=4, rows=3)
        sheet_path = str(sheet_file)

    return {
        "file": str(media_path),
        "name": media_path.name,
        "specs": specs,
        "rhythm": rhythm,
        "audio": audio,
        "transcript": transcript,
        "contact_sheet": sheet_path,
    }


def derive_reference_recipe(ref_report: dict[str, Any]) -> dict[str, Any]:
    rhythm = ref_report["rhythm"]
    audio = ref_report.get("audio", {})
    avg_shot = rhythm["avg_shot_sec"]
    raw_pause = float(audio.get("median_pause_sec", 0.08) or 0.08)
    # Clamp breath pauses to fluid range (0.04s - 0.14s) so edits never feel choppy
    rec_pause = round(min(0.14, max(0.04, raw_pause * 0.5)), 3)
    rec_j_cut = round(min(0.30, max(0.12, avg_shot * 0.07)), 3)
    return {
        "reference_name": ref_report["name"],
        "pacing_profile": rhythm["pacing_profile"],
        "target_avg_shot_sec": avg_shot,
        "target_cuts_per_min": rhythm["cuts_per_min"],
        "recommended_voice_pause_sec": rec_pause,
        "recommended_j_cut_overlap_sec": rec_j_cut,
        "editing_guidance": (
            f"Cut visuals every ~{avg_shot:.1f}s ({rhythm['cuts_per_min']:.1f} cuts/min), "
            f"keep voice breath gaps tight ({rec_pause:.2f}s), and overlap voice across visual cuts "
            f"with {rec_j_cut:.2f}s J/L-cuts for continuous narrative momentum."
        ),
    }


def main(argv: Optional[list[str]] = None) -> None:
    parser = argparse.ArgumentParser(
        description="Analyze raw videos and optional reference video for cut rhythm, audio, and transcript."
    )
    parser.add_argument("inputs", nargs="*", help="One or more raw video files.")
    parser.add_argument("--reference", help="Reference video path or URL (auto-fetched via yt-dlp if URL).")
    parser.add_argument("--scene-threshold", type=float, default=0.28, help="FFmpeg scene cut sensitivity (0.15-0.45).")
    parser.add_argument("--transcribe", action="store_true", help="Transcribe audio with faster-whisper.")
    parser.add_argument("--contact-sheet", action="store_true", help="Generate 4x3 PNG contact sheets.")
    parser.add_argument("--out-dir", default="./cinema_analysis", help="Directory to store analysis JSON and sheets.")
    args = parser.parse_args(argv)

    if not args.inputs and not args.reference:
        parser.error("Provide at least one input video or --reference.")

    if args.transcribe:
        maybe_reexec_with_module("faster_whisper")
    if args.contact_sheet:
        maybe_reexec_with_module("PIL")

    ffmpeg = find_binary("ffmpeg")
    ffprobe = find_binary("ffprobe")
    if not ffmpeg or not ffprobe:
        emit_json({"status": "error", "error": "ffmpeg and ffprobe are required."}, exit_code=1)

    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    try:
        ref_report = None
        ref_recipe = None
        if args.reference:
            ref_path = resolve_input_media(args.reference, out_dir)
            ref_report = analyze_single(
                ref_path, ffmpeg, ffprobe, out_dir, args.scene_threshold, args.transcribe, args.contact_sheet
            )
            ref_recipe = derive_reference_recipe(ref_report)

        raw_reports = []
        for item in args.inputs:
            p = resolve_input_media(item, out_dir)
            raw_reports.append(
                analyze_single(p, ffmpeg, ffprobe, out_dir, args.scene_threshold, args.transcribe, args.contact_sheet)
            )
    except Exception as exc:
        emit_json({"status": "error", "error": str(exc)}, exit_code=1)

    payload = {
        "status": "ok",
        "out_dir": str(out_dir),
        "reference": ref_report,
        "reference_rhythm_recipe": ref_recipe,
        "raw_clips": raw_reports,
    }
    report_file = out_dir / "analysis_report.json"
    report_file.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    payload["report_json"] = str(report_file)
    emit_json(payload)


if __name__ == "__main__":
    main()
