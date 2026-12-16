#!/usr/bin/env python3
"""Fluid Voiceover Synthesizer & Subtitle Aligner (Kokoro ONNX / Edge-TTS / Whisper alignment)."""

from __future__ import annotations

import argparse
import json
import textwrap
import wave
from pathlib import Path
from typing import Any, Optional

from _env import (
    emit_json,
    find_binary,
    has_python_module,
    kokoro_cache_paths,
    log,
    maybe_reexec_with_module,
    run_cmd,
)


def fmt_srt_time(seconds: float) -> str:
    ms_total = max(0, int(round(seconds * 1000)))
    hrs = ms_total // 3_600_000
    ms_total %= 3_600_000
    mins = ms_total // 60_000
    ms_total %= 60_000
    secs = ms_total // 1000
    ms = ms_total % 1000
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{ms:03d}"


def split_caption_chunks(text: str, start: float, end: float, fps: int = 24) -> list[dict[str, Any]]:
    """Split line into broadcast-safe subtitle blocks: <=2 lines, <=42 chars/line, <=17 CPS, 3-frame gap."""
    clean = " ".join(text.strip().split())
    if not clean:
        return []
    duration = max(0.35, end - start)
    gap = round(3.0 / max(24, fps), 3)

    # Max chars per cue so CPS stays <= 17 and max 2 lines of ~40 chars
    words = clean.split(" ")
    max_words_per_cue = 10
    word_groups: list[str] = []
    buf: list[str] = []
    for w in words:
        candidate = " ".join([*buf, w])
        if len(candidate) > 76 or len(buf) >= max_words_per_cue:
            if buf:
                word_groups.append(" ".join(buf))
            buf = [w]
        else:
            buf.append(w)
    if buf:
        word_groups.append(" ".join(buf))

    total_chars = max(1, sum(len(g) for g in word_groups))
    cues: list[dict[str, Any]] = []
    cursor = start
    for idx, grp in enumerate(word_groups):
        share = duration * (len(grp) / total_chars)
        cue_end = end if idx == len(word_groups) - 1 else (cursor + share)
        effective_end = max(cursor + 0.25, cue_end - (gap if idx < len(word_groups) - 1 else 0.0))
        wrapped = textwrap.wrap(grp, width=40)[:2]
        cue_text = "\n".join(wrapped)
        cps = round(len(grp) / max(0.25, effective_end - cursor), 2)
        cues.append(
            {
                "start": round(cursor, 3),
                "end": round(effective_end, 3),
                "text": cue_text,
                "cps": cps,
            }
        )
        cursor = cue_end
    return cues


def write_srt(cues: list[dict[str, Any]], srt_path: Path) -> None:
    blocks = []
    for idx, c in enumerate(cues, start=1):
        blocks.append(f"{idx}\n{fmt_srt_time(c['start'])} --> {fmt_srt_time(c['end'])}\n{c['text']}\n")
    srt_path.write_text("\n".join(blocks), encoding="utf-8")


def trim_silence_edges(samples, sr: int, threshold: float = 0.006):
    """Trim leading/trailing dead air from TTS output so cuts stay fluid and tight."""
    import numpy as np

    arr = np.asarray(samples, dtype=np.float32)
    if arr.ndim > 1:
        arr = arr.mean(axis=1)
    mask = np.abs(arr) > threshold
    if not np.any(mask):
        return arr
    idx = np.where(mask)[0]
    pad = int(0.02 * sr)
    lo = max(0, int(idx[0]) - pad)
    hi = min(len(arr), int(idx[-1]) + pad)
    return arr[lo:hi]


def synthesize_from_script(
    script_path: Path,
    out_dir: Path,
    default_pause: Optional[float],
    fps: int,
) -> dict[str, Any]:
    data = json.loads(script_path.read_text(encoding="utf-8"))
    lang = data.get("language", "pt-br")
    voice = data.get("voice", "pm_alex")
    speed = float(data.get("speed", 1.03))
    pause_default = float(default_pause if default_pause is not None else data.get("default_pause_sec", 0.08))
    lines = data.get("lines", [])
    if not lines:
        raise ValueError(f"No 'lines' found in {script_path}")

    kokoro_model, kokoro_voices = kokoro_cache_paths()
    kokoro_ok, _ = has_python_module("kokoro_onnx")
    use_kokoro = kokoro_ok and kokoro_model.is_file() and kokoro_voices.is_file()

    if use_kokoro:
        maybe_reexec_with_module("kokoro_onnx")
        import numpy as np
        import soundfile as sf
        from kokoro_onnx import Kokoro

        log(f"Synthesizing {len(lines)} lines via Kokoro ONNX (voice={voice}, lang={lang}, speed={speed})...")
        kokoro = Kokoro(str(kokoro_model), str(kokoro_voices))
        sr = 24000
        pieces = []
        timings = []
        cues = []
        cursor = 0.0

        for idx, item in enumerate(lines):
            line_id = item.get("id", f"line_{idx + 1:02d}")
            text = str(item["text"]).strip()
            pause_after = float(item.get("pause_after", pause_default))
            j_cut = float(item.get("j_cut", 0.15))

            samples, sr = kokoro.create(text, voice=voice, speed=speed, lang=lang)
            trimmed = trim_silence_edges(samples, sr)
            seg_path = out_dir / f"{line_id}.wav"
            sf.write(str(seg_path), trimmed, sr)

            dur = len(trimmed) / float(sr)
            start = cursor
            end = start + dur
            pieces.append(trimmed)
            if pause_after > 0:
                pieces.append(np.zeros(int(round(pause_after * sr)), dtype=np.float32))
            cursor = end + max(0.0, pause_after)

            timings.append(
                {
                    "id": line_id,
                    "text": text,
                    "voice_start_sec": round(start, 3),
                    "voice_end_sec": round(end, 3),
                    "duration_sec": round(dur, 3),
                    "pause_after_sec": round(pause_after, 3),
                    "recommended_visual_cut_sec": round(max(0.0, end + pause_after - j_cut), 3),
                    "wav": str(seg_path),
                }
            )
            cues.extend(split_caption_chunks(text, start, end, fps=fps))

        master_24k = out_dir / "_voice_24k.wav"
        full_arr = np.concatenate(pieces) if pieces else np.zeros(sr, dtype=np.float32)
        sf.write(str(master_24k), full_arr, sr)
        engine_used = "kokoro-onnx"
    else:
        edge_bin = find_binary("edge-tts")
        ffmpeg = find_binary("ffmpeg")
        if not edge_bin or not ffmpeg:
            raise RuntimeError("Neither Kokoro ONNX cache nor edge-tts+ffmpeg is available.")
        maybe_reexec_with_module("numpy")
        import numpy as np

        edge_voice = voice if "-" in voice else ("pt-BR-AntonioNeural" if "pt" in lang.lower() else "en-US-GuyNeural")
        log(f"Synthesizing {len(lines)} lines via edge-tts ({edge_voice})...")
        sr = 48000
        pieces = []
        timings = []
        cues = []
        cursor = 0.0

        for idx, item in enumerate(lines):
            line_id = item.get("id", f"line_{idx + 1:02d}")
            text = str(item["text"]).strip()
            pause_after = float(item.get("pause_after", pause_default))
            j_cut = float(item.get("j_cut", 0.15))
            mp3_p = out_dir / f"{line_id}.mp3"
            wav_p = out_dir / f"{line_id}.wav"
            res = run_cmd([edge_bin, "--voice", edge_voice, "--text", text, "--write-media", str(mp3_p)], timeout=60)
            if res.returncode != 0:
                raise RuntimeError(f"edge-tts failed: {res.stderr.strip()}")
            run_cmd([ffmpeg, "-y", "-i", str(mp3_p), "-ac", "1", "-ar", str(sr), str(wav_p)], timeout=30, check=True)
            with wave.open(str(wav_p), "rb") as wf:
                raw_bytes = wf.readframes(wf.getnframes())
            arr = np.frombuffer(raw_bytes, dtype=np.int16).astype(np.float32) / 32768.0
            trimmed = trim_silence_edges(arr, sr)
            dur = len(trimmed) / float(sr)
            start = cursor
            end = start + dur
            pieces.append(trimmed)
            if pause_after > 0:
                pieces.append(np.zeros(int(round(pause_after * sr)), dtype=np.float32))
            cursor = end + max(0.0, pause_after)
            timings.append(
                {
                    "id": line_id,
                    "text": text,
                    "voice_start_sec": round(start, 3),
                    "voice_end_sec": round(end, 3),
                    "duration_sec": round(dur, 3),
                    "pause_after_sec": round(pause_after, 3),
                    "recommended_visual_cut_sec": round(max(0.0, end + pause_after - j_cut), 3),
                    "wav": str(wav_p),
                }
            )
            cues.extend(split_caption_chunks(text, start, end, fps=fps))

        master_24k = out_dir / "_voice_24k.wav"
        full_pcm = (np.clip(np.concatenate(pieces), -1.0, 1.0) * 32767.0).astype(np.int16)
        with wave.open(str(master_24k), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(full_pcm.tobytes())
        engine_used = "edge-tts"

    # Resample master voice to 48kHz broadcast standard
    ffmpeg = find_binary("ffmpeg")
    master_wav = out_dir / "voice_master.wav"
    if ffmpeg:
        run_cmd([ffmpeg, "-y", "-i", str(master_24k), "-ar", "48000", "-ac", "1", str(master_wav)], timeout=30, check=True)
        master_24k.unlink(missing_ok=True)
    else:
        master_24k.rename(master_wav)

    srt_path = out_dir / "captions.srt"
    write_srt(cues, srt_path)
    timing_path = out_dir / "timing.json"
    payload = {
        "status": "ok",
        "engine": engine_used,
        "voice_master_wav": str(master_wav),
        "captions_srt": str(srt_path),
        "timing_json": str(timing_path),
        "total_duration_sec": round(cursor, 3),
        "max_cps": max((c["cps"] for c in cues), default=0.0),
        "lines": timings,
    }
    timing_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return payload


def align_existing_audio(audio_path: Path, out_dir: Path, fps: int) -> dict[str, Any]:
    maybe_reexec_with_module("faster_whisper")
    from faster_whisper import WhisperModel

    log(f"Aligning existing voice recording {audio_path.name} with faster-whisper...")
    try:
        model = WhisperModel("base", device="auto", compute_type="int8")
    except Exception:
        model = WhisperModel("base", device="cpu", compute_type="int8")
    segments, _ = model.transcribe(str(audio_path), vad_filter=True)

    cues = []
    timings = []
    end_max = 0.0
    for idx, seg in enumerate(segments):
        s = float(seg.start)
        e = float(seg.end)
        txt = seg.text.strip()
        end_max = max(end_max, e)
        timings.append({"id": f"seg_{idx + 1:02d}", "text": txt, "voice_start_sec": round(s, 3), "voice_end_sec": round(e, 3)})
        cues.extend(split_caption_chunks(txt, s, e, fps=fps))

    srt_path = out_dir / "captions.srt"
    write_srt(cues, srt_path)
    timing_path = out_dir / "timing.json"
    payload = {
        "status": "ok",
        "engine": "faster-whisper-align",
        "voice_master_wav": str(audio_path),
        "captions_srt": str(srt_path),
        "timing_json": str(timing_path),
        "total_duration_sec": round(end_max, 3),
        "max_cps": max((c["cps"] for c in cues), default=0.0),
        "lines": timings,
    }
    timing_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return payload


def main(argv: Optional[list[str]] = None) -> None:
    parser = argparse.ArgumentParser(
        description="Synthesize fluid voiceover (Kokoro/Edge-TTS) or align existing voice recording into timing.json + captions.srt."
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--script", help="Path to script_lines.json for TTS synthesis.")
    group.add_argument("--align-audio", help="Path to an existing voice audio/video file to transcribe & align.")
    parser.add_argument("--pause", type=float, help="Override default breath pause between lines (recommended: 0.06-0.12s).")
    parser.add_argument("--fps", type=int, default=24, help="Frame rate for 3-frame subtitle gap calculation.")
    parser.add_argument("--out-dir", default="./voice_out", help="Output directory for WAV, SRT, and timing.json.")
    args = parser.parse_args(argv)

    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.script:
        res = synthesize_from_script(Path(args.script).resolve(), out_dir, args.pause, args.fps)
    else:
        res = align_existing_audio(Path(args.align_audio).resolve(), out_dir, args.fps)
    emit_json(res)


if __name__ == "__main__":
    main()
