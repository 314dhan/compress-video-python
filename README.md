# Video Compressor

A terminal-based video compressor with an interactive folder browser. Uses **FFmpeg + H.265 (HEVC)** for high-quality compression at significantly reduced file sizes.

## Features

- Browse any folder on your machine to find videos
- Select one, several, or all videos at once
- H.265 (HEVC) encoding for great quality-to-size ratio
- Live elapsed timer during compression
- Compression summary (original size, compressed size, % saved)
- Output saved to a `compressed/` subfolder alongside your source videos

## Requirements

- Python 3.7+
- FFmpeg (with `libx265` support)

### Install FFmpeg

**Windows**
```
winget install ffmpeg
```
Or download from https://ffmpeg.org/download.html and add it to your PATH.

**macOS**
```
brew install ffmpeg
```

**Linux (Debian/Ubuntu)**
```
sudo apt install ffmpeg
```

## Usage

```
python "compress video.py"
```

### Step 1 — Browse to your videos

The script starts in its own folder. Navigate using the numbered menu:

```
  Current folder: E:\Videos
  #    Name                                               Type
  ──────────────────────────────────────────────────────────────────
  0    [Select videos in this folder]                    <here>
  1    ..                                                <up>
  2    Lectures                                          <folder>
  3    Recordings                                        <folder>
```

- Enter a number to enter a subfolder or go up (`..`)
- Enter `0` to use the current folder
- Enter `q` to quit

### Step 2 — Pick videos

```
  #    Filename                                           Size
  ──────────────────────────────────────────────────────────────────
  1    lecture_01.mp4                                  1.20 GB
  2    lecture_02.mp4                                890.00 MB
  3    demo.mkv                                      450.00 MB

  Enter number(s) to compress  (e.g.  1   or   1 3 5   or   all  |  c = cancel)
```

- Single: `1`
- Multiple: `1 3 5`
- All: `all`
- Back to folder browser: `c`

### Step 3 — Choose settings

```
  CRF:  22=high quality  26=balanced(default)  30=smaller file
  CRF [default 26]:

  Preset: fast / medium(default) / slow
  Preset [default medium]:
```

Press Enter to use the defaults. Higher CRF = smaller file but lower quality. Slower preset = better compression but takes longer.

### Output

Compressed files are saved to a `compressed/` folder inside your chosen directory, named `<original>_compressed.mp4`.

```
  Done! Total time: 04:32
  Original   : 1.20 GB
  Compressed : 320.45 MB
  Saved      : 899.55 MB (74.9% smaller)
```

## Supported Formats

Input: `.mp4` `.mkv` `.mov` `.avi` `.wmv` `.flv` `.webm` `.m4v`

Output: always `.mp4` (H.265/HEVC, AAC audio)

## CRF Guide

| CRF | Quality | Typical use |
|-----|---------|-------------|
| 18–22 | High | Archiving, minimal quality loss |
| 23–26 | Balanced | General use (default: 26) |
| 27–30 | Smaller | Sharing, storage-limited |

## Preset Guide

| Preset | Speed | Compression |
|--------|-------|-------------|
| `fast` | Faster | Slightly larger output |
| `medium` | Balanced | Default |
| `slow` | Slower | Better compression |
| `veryslow` | Much slower | Best compression |

## License

MIT
