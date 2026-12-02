# Video Downloader — Didactic Guide

This guide teaches you to use **Video Downloader** step by step. It is written
for beginners: you do not need to know Python or .NET to use the tool, only how
to open a terminal and type commands.

> **Use it responsibly.** Download only content you own or have permission to
> download. Respect copyright and the terms of service of each site. See the
> “Legal and ethical use” section below.

---

## What you will learn

1. How to install the tool and its dependencies.
2. How to check that everything works with `doctor`.
3. How to search for videos and read the result table.
4. How to download one video, several videos or a playlist.
5. How to choose quality, extract audio and embed metadata.
6. How to avoid downloading the same video twice.
7. How to diagnose and fix the most common errors.

---

## Before you start

You need:

- A computer with Windows, Linux or macOS.
- A terminal (PowerShell on Windows, Terminal on Linux/macOS).
- An internet connection.
- Permission to download the content you are going to use.

### Legal and ethical use

This tool is a wrapper around `yt-dlp`. It does not grant you rights over any
video. Before downloading, ask yourself:

- Is the video mine, or did the author give me permission?
- Is it public domain or under a license that allows downloading?
- Do the site's terms of service allow downloading?
- Am I going to redistribute it? If so, do I have the necessary rights?

If the answer to any of these questions is “no” or “I don't know”, do not
download the video. The authors of this tool do not support copyright
infringement or the circumvention of technical protection measures.

---

## Lesson 1 — Install

### Option A: Python (Windows, Linux, macOS)

1. Install Python 3.10 or newer from <https://www.python.org/downloads/>.
   On Windows, tick **“Add Python to PATH”** during installation.
2. Open a terminal and check the version:

   ```bash
   python3 --version
   ```

   On Windows the command may be `python --version`.

3. Clone the repository and install the dependency:

   ```bash
   git clone https://github.com/BENDER35/video-downloader.git
   cd video-downloader
   python3 -m pip install -r src/python/requirements.txt
   ```

4. (Recommended) Install `ffmpeg`:
   - Windows: `winget install Gyan.FFmpeg`
   - macOS: `brew install ffmpeg`
   - Debian/Ubuntu: `sudo apt install ffmpeg`

`ffmpeg` is optional, but it is needed to merge high-quality video and audio
streams and to extract MP3 audio.

### Option B: Windows .NET (no Python needed)

1. Download `video-downloader-1.0.0-win-x64.zip` from the releases page.
2. Right-click the ZIP → **Extract All**.
3. Open PowerShell in the extracted `win-x64` folder.
4. Run:

   ```powershell
   .\VideoDownloader.exe doctor
   ```

The package already includes `yt-dlp.exe`. If it is missing, run:

```powershell
.\VideoDownloader.exe doctor --install-ytdlp
```

---

## Lesson 2 — Check your setup with `doctor`

`doctor` tells you whether the tool can find `yt-dlp`, whether `ffmpeg` is
available and whether the output folder is writable.

```bash
python3 src/python/video_downloader.py doctor
```

Example output:

```
video-downloader 1.0.0
Python:  3.12.4 (/usr/bin/python3)
yt-dlp:  2025.06.09
ffmpeg:  /usr/bin/ffmpeg
Output:  /home/you/video-downloader/downloads
Output directory: writable
```

What to look for:

- **yt-dlp: not found** → install it with `python3 -m pip install -U yt-dlp`
  or use `doctor --install-ytdlp` in the .NET version.
- **ffmpeg: not found** → install `ffmpeg` if you need merging or MP3.
- **Output directory: NOT writable** → choose another folder with `-o`.

---

## Lesson 3 — Search for videos

The `search` command uses yt-dlp's search integration. Start with a small
number of results:

```bash
python3 src/python/video_downloader.py search "creative commons nature" -n 5
```

You will see a table like this:

```
Results for: creative commons nature

  #  Title                                                      Duration  Uploader
----------------------------------------------------------------------------------------------------
  1  A calm river in the forest                                    3:12  Example Channel
  2  Creative Commons explained                                    8:45  Example Teacher
  3  Public domain nature footage                                12:03  Archive
```

Read the columns:

- **#** — the index you use to download that result.
- **Title** — the video title (long titles are shortened with `…`).
- **Duration** — `m:ss` or `h:mm:ss`.
- **Uploader** — the channel or author.

Search only lists results by default; it does not download anything.

---

## Lesson 4 — Download

### Download a URL

```bash
python3 src/python/video_downloader.py download "https://example.com/video"
```

By default, files go to `./downloads`.

### Download a search result

Use the index from the table:

```bash
python3 src/python/video_downloader.py search "creative commons nature" --download 1
```

Download several results at once:

```bash
python3 src/python/video_downloader.py search "creative commons nature" --download 1,3-4
```

Download all results (use with care):

```bash
python3 src/python/video_downloader.py search "creative commons nature" -n 3 --all
```

### Choose the output folder

```bash
python3 src/python/video_downloader.py download "https://example.com/video" -o videos
```

The folder is created if it does not exist.

---

## Lesson 5 — Quality, audio and metadata

### Limit the quality

```bash
python3 src/python/video_downloader.py download "URL" -q 720
python3 src/python/video_downloader.py download "URL" -q 1080
python3 src/python/video_downloader.py download "URL" -q best
```

`-q` is a **maximum** height. If the video has no 1080p version, the tool picks
the best available option below that limit.

### Extract audio only

```bash
python3 src/python/video_downloader.py download "URL" --audio-only
```

This produces an MP3 file. `ffmpeg` is required.

### Metadata

By default, metadata is embedded in the output file when `ffmpeg` is available.
To disable it:

```bash
python3 src/python/video_downloader.py download "URL" --no-embed
```

### See the exact yt-dlp command

```bash
python3 src/python/video_downloader.py download "URL" -v
```

This is useful for learning and for troubleshooting.

---

## Lesson 6 — Playlists and download archives

### Playlists

Some URLs point to a playlist. By default, the tool downloads only the video
from the URL. To download the whole playlist:

```bash
python3 src/python/video_downloader.py download "https://example.com/playlist" --playlist
```

### Avoid downloading the same video twice

Use an archive file:

```bash
python3 src/python/video_downloader.py download \
  "https://example.com/playlist" --playlist \
  --archive archive.txt -o videos
```

The archive stores the IDs of downloaded videos. The next time you run the same
command, those videos are skipped.

---

## Lesson 7 — Metadata and automation

### Show metadata

```bash
python3 src/python/video_downloader.py info "URL"
```

You will see the title, ID, uploader, duration, extractor, webpage and a short
description.

### Machine-readable output

```bash
python3 src/python/video_downloader.py info "URL" --json > video.json
```

The JSON output is useful for scripts. The `search --json` option works the same
way.

### Simulate a download

```bash
python3 src/python/video_downloader.py download "URL" --dry-run -v
```

`--dry-run` asks yt-dlp to resolve the formats without writing media files. It
is a safe way to check that a URL works.

### Scripting example

```bash
#!/usr/bin/env bash
set -euo pipefail

QUERY="creative commons nature"
OUT="videos"

python3 src/python/video_downloader.py search "$QUERY" -n 5
python3 src/python/video_downloader.py search "$QUERY" --download 1,2 -o "$OUT"
```

---

## Lesson 8 — Troubleshooting

| Problem | Likely cause | Solution |
|---------|--------------|----------|
| `yt-dlp was not found` | Not installed or not on `PATH` | `python3 -m pip install -U yt-dlp` or set `YTDLP_PATH` |
| `ffmpeg: not found` | ffmpeg missing | Install ffmpeg; merging and MP3 need it |
| `HTTP Error 403` | Site rejected the request | Check the URL, update yt-dlp, or use cookies you are allowed to use |
| `Sign in to confirm you're not a bot` | Site requires a session | Use `--cookies cookies.txt` with your own exported cookies, if the site's terms allow it |
| Download is very slow | Network or throttling | Try `--limit-rate` or a different network |
| `Output directory: NOT writable` | Permissions | Choose a folder you own with `-o` |
| Search returns no results | Query too specific or network issue | Try a shorter query; check your connection |
| Playlist downloads only one video | Missing `--playlist` | Add `--playlist` |
| File has no audio | Separate streams not merged | Install ffmpeg; update yt-dlp |

### Updating yt-dlp

Sites change frequently. Keep yt-dlp up to date:

```bash
python3 -m pip install -U yt-dlp
```

For the .NET version:

```powershell
.\VideoDownloader.exe doctor --install-ytdlp
```

---

## Exercises

1. Run `doctor` and write down the yt-dlp and ffmpeg versions.
2. Search for “public domain animation” with 5 results.
3. Download the first result at 720p into a folder called `practice`.
4. Extract the audio of the same video.
5. Run the same download twice using `--archive` and confirm that the second
   run skips the video.
6. Use `info --json` and find the `duration` field.
7. Explain in your own words why downloading a video you do not own may be
   illegal.

---

## Glossary

- **yt-dlp**: open-source program that resolves and downloads media from many
  sites. This project wraps it.
- **ffmpeg**: multimedia tool used to merge video and audio, convert formats and
  embed metadata.
- **Format selector**: yt-dlp expression that chooses which video/audio streams
  to download.
- **Playlist**: a group of videos published together.
- **Download archive**: a text file that records downloaded IDs.
- **Metadata**: title, author, duration and other information embedded in the
  file.
- **Dry run**: a simulation that does not write media files.
- **Mirror**: a copy of a repository hosted on another service.

---

## Where to go next

- Read the [README](../README.md) for the full option reference.
- Read the [mirror documentation](MIRROR.md) if you maintain the repository.
- Run the tests in `tests/` and `scripts/` to verify your installation.
