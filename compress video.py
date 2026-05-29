#!/usr/bin/env python3
"""
Video Compressor - Browse folders and compress videos.
Uses FFmpeg with H.265 (HEVC) for best compression-to-quality ratio.
"""

import os
import subprocess
import sys
import time
import threading
from pathlib import Path

SUPPORTED_EXTENSIONS = {".mp4", ".mkv", ".mov", ".avi", ".wmv", ".flv", ".webm", ".m4v"}
DEFAULT_CRF    = 26
DEFAULT_PRESET = "medium"
DEFAULT_AUDIO  = "128k"

WINDOWS_FFMPEG_PATHS = [
    r"C:\ffmpeg\bin\ffmpeg.exe",
    r"C:\Program Files\ffmpeg\bin\ffmpeg.exe",
    r"C:\Program Files (x86)\ffmpeg\bin\ffmpeg.exe",
    r"C:\tools\ffmpeg\bin\ffmpeg.exe",
    r"C:\ProgramData\chocolatey\bin\ffmpeg.exe",
    os.path.expanduser(r"~\ffmpeg\bin\ffmpeg.exe"),
    os.path.expanduser(r"~\scoop\shims\ffmpeg.exe"),
]

FFMPEG_CMD  = "ffmpeg"
FFPROBE_CMD = "ffprobe"


def format_size(b: int) -> str:
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if b < 1024:
            return f"{b:.2f} {unit}"
        b /= 1024
    return f"{b:.2f} PB"


def find_ffmpeg():
    global FFMPEG_CMD, FFPROBE_CMD
    try:
        subprocess.run(["ffmpeg", "-version"], capture_output=True, timeout=10)
        return "ffmpeg", "ffprobe"
    except FileNotFoundError:
        pass
    for ffmpeg_path in WINDOWS_FFMPEG_PATHS:
        if os.path.isfile(ffmpeg_path):
            ffprobe_path = ffmpeg_path.replace("ffmpeg.exe", "ffprobe.exe")
            if os.path.isfile(ffprobe_path):
                print(f"  Found FFmpeg at: {ffmpeg_path}")
                return ffmpeg_path, ffprobe_path
    print("\n  FFmpeg not found. Please install it:")
    print("   winget install ffmpeg")
    print("   Or download from: https://ffmpeg.org/download.html")
    input("\nPress Enter to exit...")
    sys.exit(1)


def format_elapsed(seconds: float) -> str:
    s = int(seconds)
    h, rem = divmod(s, 3600)
    m, sec = divmod(rem, 60)
    if h:
        return f"{h:02d}:{m:02d}:{sec:02d}"
    return f"{m:02d}:{sec:02d}"


def browse_folder() -> Path:
    """Interactive folder browser. Returns the chosen folder."""
    current = Path(os.path.dirname(os.path.abspath(__file__)))

    while True:
        subdirs = sorted([d for d in current.iterdir() if d.is_dir()], key=lambda d: d.name.lower())
        videos  = [f for f in current.iterdir() if f.suffix.lower() in SUPPORTED_EXTENSIONS]

        print(f"\n  Current folder: {current}")
        print(f"  {'#':<4} {'Name':<50} {'Type':>10}")
        print("  " + "─" * 66)

        # Option 0: stay here if there are videos
        if videos:
            print(f"  {'0':<4} {'[Select videos in this folder]':<50} {'<here>':>10}")

        # Option to go up
        parent_idx = None
        entries = []
        if current.parent != current:
            parent_idx = len(entries) + 1
            print(f"  {parent_idx:<4} {'..':<50} {'<up>':>10}")
            entries.append(("up", current.parent))

        # Subfolders
        for d in subdirs:
            idx = len(entries) + 1
            print(f"  {idx:<4} {d.name:<50} {'<folder>':>10}")
            entries.append(("dir", d))

        if not videos and not subdirs and current.parent == current:
            print("  (empty folder, no subfolders)")

        print(f"\n  Enter a number to navigate  (0 = use this folder  |  q = quit)")
        raw = input("  Your choice: ").strip().lower()

        if raw == "q":
            print("  Bye!")
            sys.exit(0)

        if raw == "0" and videos:
            return current

        try:
            choice = int(raw)
            if 1 <= choice <= len(entries):
                kind, target = entries[choice - 1]
                current = target
                continue
        except ValueError:
            pass

        print("  Invalid choice, try again.")


def pick_videos(folder: Path) -> list:
    videos = sorted([f for f in folder.iterdir()
                     if f.suffix.lower() in SUPPORTED_EXTENSIONS])

    if not videos:
        print(f"\n  No video files found in: {folder}")
        input("\nPress Enter to exit...")
        sys.exit(0)

    print(f"\n  Folder: {folder}")
    print(f"  {'#':<4} {'Filename':<50} {'Size':>10}")
    print("  " + "─" * 66)
    for i, v in enumerate(videos, 1):
        print(f"  {i:<4} {v.name:<50} {format_size(v.stat().st_size):>10}")

    print("\n  Enter number(s) to compress  (e.g.  1   or   1 3 5   or   all  |  c = cancel)")
    while True:
        raw = input("  Your choice: ").strip().lower()
        if not raw:
            continue
        if raw in ("c", "cancel"):
            return None
        if raw == "all":
            return videos
        try:
            indices  = [int(x) for x in raw.split()]
            selected = [videos[i - 1] for i in indices if 1 <= i <= len(videos)]
            if selected:
                return selected
            print("  No valid selections, try again.")
        except ValueError:
            print("  Please enter numbers or 'all'.")


def ask_settings() -> tuple:
    print("\n  ── Settings (press Enter for defaults) ──")
    print(f"  CRF:  22=high quality  26=balanced(default)  30=smaller file")
    crf_raw = input(f"  CRF [default {DEFAULT_CRF}]: ").strip()
    crf = int(crf_raw) if crf_raw.isdigit() else DEFAULT_CRF

    print(f"  Preset: fast / medium(default) / slow")
    preset_raw = input(f"  Preset [default {DEFAULT_PRESET}]: ").strip().lower()
    preset = preset_raw if preset_raw in ("ultrafast","fast","medium","slow","veryslow") else DEFAULT_PRESET

    return crf, preset


def compress_video(input_path: str, output_path: str, crf: int, preset: str, audio: str):
    input_size = os.path.getsize(input_path)
    print(f"\n  Input  : {Path(input_path).name}")
    print(f"  Size   : {format_size(input_size)}")
    print(f"  Output : {Path(output_path).name}")
    print(f"  Please wait, this may take a while...\n")

    cmd = [
        FFMPEG_CMD,
        "-i", input_path,
        "-c:v", "libx265",
        "-crf", str(crf),
        "-preset", preset,
        "-c:a", "aac",
        "-b:a", audio,
        "-tag:v", "hvc1",
        "-movflags", "+faststart",
        "-y",
        output_path
    ]

    start = time.time()
    stop_timer = threading.Event()

    def live_timer():
        while not stop_timer.is_set():
            elapsed = time.time() - start
            print(f"\r  Elapsed: {format_elapsed(elapsed)}", end="", flush=True)
            time.sleep(1)

    timer_thread = threading.Thread(target=live_timer, daemon=True)
    timer_thread.start()

    result = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    stop_timer.set()
    timer_thread.join()

    elapsed = time.time() - start
    print(f"\r  Elapsed: {format_elapsed(elapsed)}  (done)", flush=True)

    if result.returncode != 0:
        print(f"\n  Compression failed (FFmpeg exit code {result.returncode})")
        return

    if not os.path.exists(output_path):
        print("\n  Output file was not created.")
        return

    out_size  = os.path.getsize(output_path)
    reduction = (1 - out_size / input_size) * 100
    saved     = input_size - out_size

    print(f"\n  Done! Total time: {format_elapsed(elapsed)}")
    print(f"  Original   : {format_size(input_size)}")
    print(f"  Compressed : {format_size(out_size)}")
    print(f"  Saved      : {format_size(saved)} ({reduction:.1f}% smaller)")


def main():
    global FFMPEG_CMD, FFPROBE_CMD

    print("╔══════════════════════════════════════╗")
    print("║        VIDEO COMPRESSOR              ║")
    print("╚══════════════════════════════════════╝")

    FFMPEG_CMD, FFPROBE_CMD = find_ffmpeg()

    while True:
        video_folder = browse_folder()
        selected     = pick_videos(video_folder)
        if selected is not None:
            break

    crf, preset    = ask_settings()
    out_dir        = video_folder / "compressed"
    out_dir.mkdir(exist_ok=True)

    print(f"\n  Output folder : {out_dir}")
    print(f"  CRF={crf}  preset={preset}")
    print(f"\n  Compressing {len(selected)} video(s)...")
    print("═" * 60)

    for i, video in enumerate(selected, 1):
        print(f"\n[{i}/{len(selected)}]")
        out_file = out_dir / (video.stem + "_compressed.mp4")
        compress_video(str(video), str(out_file), crf, preset, DEFAULT_AUDIO)

    print("\n" + "═" * 60)
    print(f"  All done! Files saved to: {out_dir}")
    input("\n  Press Enter to exit...")


if __name__ == "__main__":
    main()
