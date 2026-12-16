#!/usr/bin/env python3
"""Headless Blender 4.x/5.x Studio Runner (Clay Mode validation, 4-frame GPU benchmark, Persistent Data render)."""

from __future__ import annotations

import argparse
import json
import tempfile
import time
from pathlib import Path
from typing import Optional

from _env import emit_json, find_binary, log, run_cmd

BLENDER_HARNESS = r'''
import bpy
import json
import os
import runpy
import sys
import time

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
cfg = json.loads(open(argv[0], "r", encoding="utf-8").read())

if cfg.get("scene_py"):
    runpy.run_path(cfg["scene_py"], run_name="__main__")

scene = bpy.context.scene
if cfg.get("engine"):
    scene.render.engine = cfg["engine"]

# Auto-enable GPU compute (OPTIX -> CUDA -> HIP -> METAL) for Cycles
gpu_backend = "CPU"
if scene.render.engine == "CYCLES":
    prefs = bpy.context.preferences.addons.get("cycles")
    if prefs:
        cprefs = prefs.preferences
        for backend in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
            try:
                cprefs.compute_device_type = backend
                cprefs.get_devices()
                devices = [d for d in cprefs.devices if d.type != "CPU"]
                if devices:
                    for d in cprefs.devices:
                        d.use = (d.type != "CPU")
                    scene.cycles.device = "GPU"
                    gpu_backend = f"{backend}:{devices[0].name}"
                    break
            except Exception:
                continue
    scene.render.use_persistent_data = True
    if cfg.get("samples"):
        scene.cycles.samples = int(cfg["samples"])

if cfg.get("width") and cfg.get("height"):
    scene.render.resolution_x = int(cfg["width"])
    scene.render.resolution_y = int(cfg["height"])
    scene.render.resolution_percentage = 100

if cfg.get("fps"):
    scene.render.fps = int(cfg["fps"])

start_f = int(cfg.get("start_frame") or scene.frame_start)
end_f = int(cfg.get("end_frame") or scene.frame_end)
out_dir = cfg["out_dir"]
os.makedirs(out_dir, exist_ok=True)
scene.render.image_settings.file_format = "PNG"

mode = cfg["mode"]
hidden_shells = []

if mode == "clay":
    # Hide outer atmosphere/cloud/glass shells so underlying geometry silhouette is legible
    shell_tokens = ("atmo", "cloud", "fog", "haze", "volume", "glass_shell")
    meshes = [o for o in scene.objects if o.type == "MESH" and not o.hide_render]
    for idx, obj in enumerate(meshes):
        low = obj.name.lower()
        if any(tok in low for tok in shell_tokens):
            obj.hide_render = True
            hidden_shells.append(obj.name)
            continue
        shade = 0.22 + (0.52 * ((idx * 37) % 100) / 100.0)
        mat = bpy.data.materials.new(name=f"Clay_{idx}")
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Base Color"].default_value = (shade, shade, shade, 1.0)
            bsdf.inputs["Roughness"].default_value = 0.78
        obj.data.materials.clear()
        obj.data.materials.append(mat)

t0 = time.time()
rendered_files = []

if mode in ("clay", "preview"):
    # Sample up to 4 evenly spaced benchmark frames
    total_target = max(1, end_f - start_f + 1)
    count = min(4, total_target)
    sample_frames = sorted({start_f + int(round(i * (total_target - 1) / max(1, count - 1))) for i in range(count)})
    for f in sample_frames:
        scene.frame_set(f)
        fp = os.path.join(out_dir, f"{mode}_frame_{f:04d}.png")
        scene.render.filepath = fp
        bpy.ops.render.render(write_still=True)
        rendered_files.append(fp)
    elapsed = max(0.01, time.time() - t0)
    sec_per_frame = elapsed / max(1, len(sample_frames))
    projected_total_sec = sec_per_frame * total_target
else:
    scene.frame_start = start_f
    scene.frame_end = end_f
    scene.render.filepath = os.path.join(out_dir, "frame_")
    bpy.ops.render.render(animation=True)
    elapsed = max(0.01, time.time() - t0)
    rendered_files = sorted([os.path.join(out_dir, x) for x in os.listdir(out_dir) if x.endswith(".png")])
    sec_per_frame = elapsed / max(1, (end_f - start_f + 1))
    projected_total_sec = elapsed

result = {
    "mode": mode,
    "engine": scene.render.engine,
    "gpu_backend": gpu_backend,
    "persistent_data": getattr(scene.render, "use_persistent_data", False),
    "resolution": [scene.render.resolution_x, scene.render.resolution_y],
    "fps": scene.render.fps,
    "frame_range": [start_f, end_f],
    "hidden_atmosphere_shells": hidden_shells,
    "elapsed_sec": round(elapsed, 2),
    "sec_per_frame": round(sec_per_frame, 3),
    "projected_full_render_sec": round(projected_total_sec, 2),
    "rendered_count": len(rendered_files),
    "sample_outputs": rendered_files[:8],
}
with open(cfg["result_json"], "w", encoding="utf-8") as fh:
    json.dump(result, fh, indent=2)
'''


def main(argv: Optional[list[str]] = None) -> None:
    parser = argparse.ArgumentParser(
        description="Run headless Blender 3D studio in clay, preview (4-frame GPU benchmark), or full animation render mode."
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--scene", help="Python bpy scene script to build & render.")
    group.add_argument("--blend", help="Existing .blend file to render.")
    parser.add_argument(
        "--mode",
        choices=["clay", "preview", "render"],
        default="preview",
        help="clay=geometry validation, preview=4-frame GPU benchmark, render=full Persistent Data animation.",
    )
    parser.add_argument("--engine", choices=["CYCLES", "BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"], default="CYCLES")
    parser.add_argument("--samples", type=int, help="Override render sample count (e.g., 32 preview, 64-128 final).")
    parser.add_argument("--width", type=int, help="Override width.")
    parser.add_argument("--height", type=int, help="Override height.")
    parser.add_argument("--fps", type=int, help="Override FPS.")
    parser.add_argument("--start-frame", type=int, help="Override start frame.")
    parser.add_argument("--end-frame", type=int, help="Override end frame.")
    parser.add_argument("--mp4", help="Optional MP4 path to assemble rendered PNG sequence automatically.")
    parser.add_argument("--out-dir", required=True, help="Output directory for rendered PNG frames.")
    parser.add_argument("--timeout", type=int, default=1800, help="Subprocess timeout in seconds (default: 1800).")
    args = parser.parse_args(argv)

    blender = find_binary("blender")
    if not blender:
        emit_json({"status": "error", "error": "Blender executable not found on PATH."}, exit_code=1)

    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="cinema_bpy_") as tmp_str:
        tmp = Path(tmp_str)
        harness_py = tmp / "harness.py"
        cfg_json = tmp / "cfg.json"
        res_json = tmp / "res.json"
        harness_py.write_text(BLENDER_HARNESS, encoding="utf-8")

        cfg = {
            "scene_py": str(Path(args.scene).resolve()) if args.scene else None,
            "mode": args.mode,
            "engine": args.engine,
            "samples": args.samples,
            "width": args.width,
            "height": args.height,
            "fps": args.fps,
            "start_frame": args.start_frame,
            "end_frame": args.end_frame,
            "out_dir": str(out_dir),
            "result_json": str(res_json),
        }
        cfg_json.write_text(json.dumps(cfg), encoding="utf-8")

        cmd = [blender, "-b"]
        if args.blend:
            cmd.append(str(Path(args.blend).resolve()))
        cmd.extend(["-P", str(harness_py), "--", str(cfg_json)])

        log(f"Launching headless Blender ({args.mode} mode) -> {out_dir}")
        t0 = time.time()
        proc = run_cmd(cmd, timeout=args.timeout)
        if proc.returncode != 0 or not res_json.is_file():
            emit_json(
                {
                    "status": "error",
                    "returncode": proc.returncode,
                    "stderr_tail": (proc.stderr or "")[-1500:],
                    "stdout_tail": (proc.stdout or "")[-1500:],
                },
                exit_code=1,
            )
        payload = json.loads(res_json.read_text(encoding="utf-8"))
        payload["wall_time_sec"] = round(time.time() - t0, 2)

    if args.mode == "render" and args.mp4:
        ffmpeg = find_binary("ffmpeg")
        if ffmpeg:
            mp4_path = Path(args.mp4).resolve()
            mp4_path.parent.mkdir(parents=True, exist_ok=True)
            fps_val = payload.get("fps", 24)
            start_val = payload["frame_range"][0]
            ff_cmd = [
                ffmpeg,
                "-y",
                "-framerate",
                str(fps_val),
                "-start_number",
                str(start_val),
                "-i",
                str(out_dir / "frame_%04d.png"),
                "-c:v",
                "libx264",
                "-crf",
                "18",
                "-pix_fmt",
                "yuv420p",
                str(mp4_path),
            ]
            ff_res = run_cmd(ff_cmd, timeout=300)
            if ff_res.returncode == 0:
                payload["assembled_mp4"] = str(mp4_path)

    payload["status"] = "ok"
    payload["out_dir"] = str(out_dir)
    emit_json(payload)


if __name__ == "__main__":
    main()
