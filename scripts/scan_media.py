"""Inspect a local video and optionally extract timestamped contact sheets."""

import argparse
import ctypes
import json
import math
import os
from pathlib import Path
import re
import shutil
import string
import subprocess
import sys


MAX_FRAMES = 48


def editor_locations():
    if os.name != "nt":
        return []
    roots = []
    for variable in ("LOCALAPPDATA", "ProgramFiles", "ProgramFiles(x86)"):
        value = os.environ.get(variable)
        if value:
            roots.extend((Path(value), Path(value) / "Programs"))
    windows = ctypes.windll.kernel32
    drive_mask = windows.GetLogicalDrives()
    for index, letter in enumerate(string.ascii_uppercase):
        drive = f"{letter}:\\"
        if drive_mask & (1 << index) and windows.GetDriveTypeW(drive) == 3:
            roots.append(Path(drive))
    return [root / editor / "Apps" for root in roots for editor in ("JianyingPro", "CapCut")]


def ffmpeg_path():
    override = os.environ.get("SHORT_DRAMA_FFMPEG") or shutil.which("ffmpeg")
    if override:
        return str(Path(override).expanduser().resolve(strict=True))
    for apps in editor_locations():
        if not apps.is_dir():
            continue
        versions = [
            item for item in apps.iterdir()
            if re.fullmatch(r"\d+(?:\.\d+)+", item.name) and (item / "ffmpeg.exe").is_file()
        ]
        if versions:
            latest = max(versions, key=lambda item: tuple(map(int, item.name.split("."))))
            return str(latest / "ffmpeg.exe")
    raise FileNotFoundError(
        "FFmpeg not found in PATH or standard JianyingPro/CapCut locations. "
        "Set SHORT_DRAMA_FFMPEG to an existing executable or use an available media reader."
    )


def run(ffmpeg, args, timeout):
    return subprocess.run(
        [ffmpeg, "-hide_banner", "-nostdin", *args],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        check=False,
    )


def inspect(ffmpeg, source):
    result = run(ffmpeg, ["-protocol_whitelist", "file,pipe", "-i", str(source)], 12)
    header = result.stderr
    duration = re.search(r"Duration:\s*(\d+):(\d+):([\d.]+)", header)
    video = re.search(r"(?m)^\s*Stream [^\n]*Video: ([^\n]+)", header)
    if not duration or not video:
        raise ValueError("Could not read the source duration or video stream.")
    hours, minutes, seconds = map(float, duration.groups())
    return {
        "source": str(source),
        "ffmpeg": ffmpeg,
        "duration_seconds": round(hours * 3600 + minutes * 60 + seconds, 3),
        "video_stream": video.group(1),
        "has_audio": bool(re.search(r"(?m)^\s*Stream [^\n]*Audio:", header)),
        "has_subtitle_stream": bool(re.search(r"(?m)^\s*Stream [^\n]*Subtitle:", header)),
    }


def contact_sheets(info, directory, start, end, step):
    end = min(info["duration_seconds"], end if end is not None else info["duration_seconds"])
    if start < 0 or end <= start:
        raise ValueError("Scan range must be inside the source duration.")
    length = end - start
    automatic_step = step is None
    step = step if step is not None else max(1.0, length / 24)
    if not math.isfinite(step) or step < 0.1 or math.ceil(length / step) > MAX_FRAMES:
        raise ValueError("Use a shorter scan range or a larger step; maximum 48 sampled frames per scan.")
    directory.mkdir(parents=True, exist_ok=True)
    if any(directory.glob("sheet-*.jpg")):
        raise FileExistsError("Use a fresh output directory for each scan.")
    selection = f"isnan(prev_selected_t)+gte(t-prev_selected_t,{step:.6f})"
    if automatic_step and length > 0.2:
        tail = length - 0.2
        selection += f"+gte(t,{tail:.6f})*lt(prev_selected_t,{tail:.6f})"
    filters = (
        f"select='{selection}',"
        "showinfo,scale=360:480:force_original_aspect_ratio=decrease,"
        "pad=360:480:(ow-iw)/2:(oh-ih)/2,tile=4x3:padding=3:margin=3"
    )
    result = run(info["ffmpeg"], [
        "-loglevel", "info", "-threads", "3", "-filter_threads", "1",
        "-protocol_whitelist", "file,pipe", "-ss", f"{start:.6f}", "-i", info["source"],
        "-map", "0:v:0", "-an", "-sn", "-dn", "-t", f"{length:.6f}",
        "-vf", f"trim=duration={length:.6f},{filters}",
        "-fps_mode", "vfr", "-q:v", "3", "-start_number", "1", "-n",
        str(directory / "sheet-%02d.jpg"),
    ], 50)
    if result.returncode:
        tail = "\n".join(result.stderr.strip().splitlines()[-4:])
        raise RuntimeError(f"Frame extraction failed.\n{tail}")
    times = []
    for ticks, timestamp in re.findall(
        r"\bpts:\s*(-?\d+)\s+pts_time:\s*([\d.eE+-]+|invalid param)", result.stderr
    ):
        # Some editor-bundled builds display the zero timestamp as "invalid param".
        if timestamp == "invalid param" and ticks != "0":
            raise RuntimeError("FFmpeg returned an invalid frame timestamp.")
        times.append(0.0 if ticks == "0" else float(timestamp))
    sheets = sorted(directory.glob("sheet-*.jpg"))
    if not times or len(sheets) != math.ceil(len(times) / 12):
        raise RuntimeError("Contact sheets did not match the extracted timestamps.")
    info["sheets"] = [
        {
            "file": str(sheet),
            "frame_seconds_row_major": [round(start + t, 3) for t in times[i * 12:(i + 1) * 12]],
        }
        for i, sheet in enumerate(sheets)
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Local video path")
    parser.add_argument("--scan-dir", type=Path, help="Fresh folder for JPEG contact sheets")
    parser.add_argument("--start", type=float, default=0, help="Start second")
    parser.add_argument("--end", type=float, help="End second")
    parser.add_argument("--step", type=float, help="Minimum interval between sampled frames")
    args = parser.parse_args()
    try:
        source = args.source.resolve(strict=True)
        if not source.is_file() or source.suffix.lower() not in {".mp4", ".mov", ".m4v", ".mkv", ".webm", ".avi"}:
            raise ValueError("Expected a local MP4, MOV, M4V, MKV, WebM, or AVI video file.")
        if not math.isfinite(args.start) or (args.end is not None and not math.isfinite(args.end)):
            raise ValueError("Scan bounds must be finite seconds.")
        info = inspect(ffmpeg_path(), source)
        if args.scan_dir:
            contact_sheets(info, args.scan_dir.resolve(), args.start, args.end, args.step)
        print(json.dumps(info, ensure_ascii=True, indent=2))
    except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as error:
        print(json.dumps({"error": str(error)}, ensure_ascii=True), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
