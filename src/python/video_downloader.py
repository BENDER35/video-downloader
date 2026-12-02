#!/usr/bin/env python3
"""
Video Downloader
================

A friendly, cross-platform command line wrapper around `yt-dlp` that can
search for videos and download them.

IMPORTANT / AVISO IMPORTANTE
----------------------------
This tool is meant for content you own or are otherwise allowed to download
(for example your own uploads, public-domain material, Creative Commons
content, or content whose license/terms permit downloading). You are
responsible for complying with copyright law and with the terms of service of
each site you use. The authors do not encourage or support copyright
infringement or the bypassing of technical protection measures.

Este programa está pensado para contenido propio o que tengas permiso para
descargar. Eres responsable de cumplir con los derechos de autor y los
términos de servicio de cada sitio. No se fomenta ni apoya la infracción de
derechos de autor.

License: MIT
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import textwrap
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, Sequence

APP_NAME = "video-downloader"
VERSION = "1.0.0"
DEFAULT_FORMAT = "bv*+ba/b"
DEFAULT_OUTPUT = "downloads"
OUTPUT_TEMPLATE = "%(title).200B [%(id)s].%(ext)s"

LEGAL_NOTE = (
    "Use this tool only for content you own or have permission to download. "
    "Respect copyright and each site's terms of service."
)


# ---------------------------------------------------------------------------
# yt-dlp discovery / execution
# ---------------------------------------------------------------------------
def find_ytdlp() -> list[str] | None:
    """Return the command used to invoke yt-dlp, or None if unavailable.

    Resolution order:
      1. ``YTDLP_PATH`` environment variable (path to an executable).
      2. The ``yt_dlp`` Python module (``python -m yt_dlp``).
      3. A ``yt-dlp`` executable on ``PATH``.
    """
    env_path = os.environ.get("YTDLP_PATH", "").strip()
    if env_path and os.path.isfile(env_path):
        return [env_path]

    try:  # pragma: no cover - depends on the host environment
        import yt_dlp  # noqa: F401

        return [sys.executable, "-m", "yt_dlp"]
    except Exception:
        pass

    exe = shutil.which("yt-dlp")
    if exe:
        return [exe]
    return None


def run_ytdlp(base: Sequence[str], args: Sequence[str], *, capture: bool = False) -> subprocess.CompletedProcess:
    cmd = [*base, *args]
    return subprocess.run(
        cmd,
        text=True,
        capture_output=capture,
        check=False,
    )


def get_ytdlp_version(base: Sequence[str]) -> str:
    try:
        cp = run_ytdlp(base, ["--version"], capture=True)
        return (cp.stdout or "").strip() or "unknown"
    except Exception:
        return "unknown"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def parse_quality(value: str | None) -> int | None:
    """Parse a quality such as ``1080`` or ``720p`` into a height."""
    if value is None:
        return None
    raw = str(value).strip().lower()
    if raw in ("", "best", "max", "source"):
        return None
    raw = raw.removesuffix("p")
    if not raw.isdigit():
        raise argparse.ArgumentTypeError(
            f"invalid quality {value!r}: use a number such as 720, 1080 or 'best'"
        )
    height = int(raw)
    if not 144 <= height <= 4320:
        raise argparse.ArgumentTypeError(
            f"invalid quality {value!r}: height must be between 144 and 4320"
        )
    return height


def parse_indices(value: str) -> list[int]:
    """Parse ``1,3-5`` into ``[1, 3, 4, 5]`` (1-based)."""
    result: list[int] = []
    for chunk in value.split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        if "-" in chunk:
            start_s, end_s = chunk.split("-", 1)
            start, end = int(start_s), int(end_s)
            if start < 1 or end < start:
                raise ValueError(f"invalid range {chunk!r}")
            result.extend(range(start, end + 1))
        else:
            number = int(chunk)
            if number < 1:
                raise ValueError(f"invalid index {chunk!r}")
            result.append(number)
    if not result:
        raise ValueError("no indices given")
    # Preserve order while removing duplicates.
    return list(dict.fromkeys(result))


def human_duration(seconds: object) -> str:
    try:
        total = int(float(seconds))  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return "?"
    if total <= 0:
        return "?"
    hours, rem = divmod(total, 3600)
    minutes, secs = divmod(rem, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes}:{secs:02d}"


def shorten(text: str, width: int) -> str:
    text = " ".join(str(text).split())
    if len(text) <= width:
        return text
    return text[: max(0, width - 1)] + "…"


def build_download_args(
    urls: Sequence[str],
    *,
    output_dir: Path,
    fmt: str = DEFAULT_FORMAT,
    quality: int | None = None,
    audio_only: bool = False,
    playlist: bool = False,
    archive: Path | None = None,
    cookies: Path | None = None,
    proxy: str | None = None,
    limit_rate: str | None = None,
    dry_run: bool = False,
    embed: bool = True,
    extra_args: Iterable[str] = (),
) -> list[str]:
    """Build the yt-dlp argument list for a download."""
    args: list[str] = ["--newline", "--continue", "--no-overwrites"]
    args += ["-P", str(output_dir)]
    args += ["-o", OUTPUT_TEMPLATE]

    if audio_only:
        args += ["-x", "--audio-format", "mp3", "--audio-quality", "0"]
    else:
        args += ["-f", fmt]
        if quality is not None:
            args += ["-S", f"res:{quality}"]
        if embed:
            args += ["--embed-metadata"]

    args.append("--yes-playlist" if playlist else "--no-playlist")

    if archive is not None:
        args += ["--download-archive", str(archive)]
    if cookies is not None:
        args += ["--cookies", str(cookies)]
    if proxy:
        args += ["--proxy", proxy]
    if limit_rate:
        args += ["--limit-rate", limit_rate]
    if dry_run:
        args += ["--simulate"]

    args += list(extra_args)
    args += list(urls)
    return args


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------
@dataclass
class CommonOptions:
    output_dir: Path = field(default_factory=lambda: Path(DEFAULT_OUTPUT))
    fmt: str = DEFAULT_FORMAT
    quality: int | None = None
    audio_only: bool = False
    playlist: bool = False
    archive: Path | None = None
    cookies: Path | None = None
    proxy: str | None = None
    limit_rate: str | None = None
    dry_run: bool = False
    embed: bool = True
    verbose: bool = False


def cmd_doctor(base: Sequence[str], opts: CommonOptions) -> int:
    print(f"{APP_NAME} {VERSION}")
    print(f"Python:  {sys.version.split()[0]} ({sys.executable})")
    print(f"yt-dlp:  {get_ytdlp_version(base)}")
    ffmpeg = shutil.which("ffmpeg")
    print(f"ffmpeg:  {ffmpeg or 'not found (optional, needed for merging/audio)'}")
    print(f"Output:  {opts.output_dir.resolve()}")
    try:
        opts.output_dir.mkdir(parents=True, exist_ok=True)
        probe = opts.output_dir / ".write-test"
        probe.write_text("ok", encoding="utf-8")
        probe.unlink()
        print("Output directory: writable")
    except OSError as exc:
        print(f"Output directory: NOT writable ({exc})")
        return 2
    return 0


def cmd_download(base: Sequence[str], opts: CommonOptions, urls: Sequence[str]) -> int:
    if not urls:
        print("error: at least one URL is required", file=sys.stderr)
        return 2
    opts.output_dir.mkdir(parents=True, exist_ok=True)
    args = build_download_args(
        urls,
        output_dir=opts.output_dir,
        fmt=opts.fmt,
        quality=opts.quality,
        audio_only=opts.audio_only,
        playlist=opts.playlist,
        archive=opts.archive,
        cookies=opts.cookies,
        proxy=opts.proxy,
        limit_rate=opts.limit_rate,
        dry_run=opts.dry_run,
        embed=opts.embed,
    )
    if opts.verbose:
        print("+", " ".join([*base, *args]), file=sys.stderr)
    cp = run_ytdlp(base, args)
    return cp.returncode


def _search_entries(base: Sequence[str], query: str, limit: int) -> list[dict]:
    search_url = f"ytsearch{limit}:{query}"
    args = ["--flat-playlist", "--no-warnings", "-J", search_url]
    cp = run_ytdlp(base, args, capture=True)
    if cp.returncode != 0:
        message = (cp.stderr or cp.stdout or "").strip()
        raise RuntimeError(message or f"yt-dlp exited with {cp.returncode}")
    data = json.loads(cp.stdout)
    entries = data.get("entries") or []
    return [
        entry
        for entry in entries
        if entry and (entry.get("webpage_url") or entry.get("url"))
    ]


def cmd_search(base: Sequence[str], opts: CommonOptions, query: str, limit: int,
               download: str | None, download_all: bool, as_json: bool) -> int:
    try:
        entries = _search_entries(base, query, limit)
    except Exception as exc:
        print(f"error: search failed: {exc}", file=sys.stderr)
        return 1

    if not entries:
        print("No results found.", file=sys.stderr)
        return 3

    if as_json:
        print(json.dumps(entries, ensure_ascii=False, indent=2))
    else:
        print(f"Results for: {query}\n")
        print(f"{'#':>3}  {'Title':<58} {'Duration':>8}  Uploader")
        print("-" * 100)
        for index, entry in enumerate(entries, start=1):
            title = shorten(entry.get("title") or "(untitled)", 58)
            duration = human_duration(entry.get("duration"))
            uploader = shorten(entry.get("uploader") or entry.get("channel") or "", 28)
            print(f"{index:>3}  {title:<58} {duration:>8}  {uploader}")
        print()

    selected: list[dict] = []
    if download_all:
        selected = entries
    elif download:
        try:
            indices = parse_indices(download)
        except ValueError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        for index in indices:
            if not 1 <= index <= len(entries):
                print(f"error: index {index} is out of range 1..{len(entries)}", file=sys.stderr)
                return 2
            selected.append(entries[index - 1])

    if not selected:
        if not as_json:
            print("Nothing selected. Use --download 1,3 or --all to download results.")
        return 0

    urls = []
    for entry in selected:
        url = entry.get("webpage_url") or entry.get("url")
        if not url:
            continue
        if not str(url).startswith("http"):
            url = f"https://www.youtube.com/watch?v={url}"
        urls.append(str(url))

    if not urls:
        print("error: selected results have no downloadable URL", file=sys.stderr)
        return 1
    return cmd_download(base, opts, urls)


def cmd_info(base: Sequence[str], opts: CommonOptions, url: str, as_json: bool) -> int:
    args = ["--no-playlist", "--no-warnings", "-J", url]
    cp = run_ytdlp(base, args, capture=True)
    if cp.returncode != 0:
        print((cp.stderr or cp.stdout or "info failed").strip(), file=sys.stderr)
        return cp.returncode or 1
    data = json.loads(cp.stdout)
    if as_json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return 0
    fields = [
        ("Title", data.get("title")),
        ("ID", data.get("id")),
        ("Uploader", data.get("uploader") or data.get("channel")),
        ("Duration", human_duration(data.get("duration"))),
        ("Extractor", data.get("extractor")),
        ("Webpage", data.get("webpage_url")),
        ("Description", shorten(data.get("description") or "", 300)),
    ]
    for label, value in fields:
        if value:
            print(f"{label:>10}: {value}")
    return 0


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def build_parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("-o", "--output", dest="output_dir", default=DEFAULT_OUTPUT,
                        help=f"output directory (default: {DEFAULT_OUTPUT})")
    common.add_argument("-f", "--format", dest="fmt", default=DEFAULT_FORMAT,
                        help=f"yt-dlp format selector (default: {DEFAULT_FORMAT})")
    common.add_argument("-q", "--quality", type=parse_quality, default=None,
                        help="maximum height, e.g. 720, 1080 or 'best'")
    common.add_argument("--audio-only", action="store_true",
                        help="extract audio as MP3 instead of downloading video")
    common.add_argument("--playlist", action="store_true",
                        help="download the full playlist when a URL points to one")
    common.add_argument("--archive", type=Path, default=None,
                        help="download archive file to avoid re-downloading videos")
    common.add_argument("--cookies", type=Path, default=None,
                        help="Netscape cookies file for sites that require login")
    common.add_argument("--proxy", default=None, help="proxy URL, e.g. socks5://127.0.0.1:1080")
    common.add_argument("--limit-rate", default=None, help="download speed limit, e.g. 2M")
    common.add_argument("--dry-run", action="store_true",
                        help="simulate the download without writing media files")
    common.add_argument("--no-embed", action="store_true",
                        help="do not embed metadata in the output file")
    common.add_argument("-v", "--verbose", action="store_true", help="show the yt-dlp command")

    parser = argparse.ArgumentParser(
        prog=APP_NAME,
        description="Search and download videos with a friendly yt-dlp wrapper.",
        epilog=LEGAL_NOTE,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--version", action="version", version=f"{APP_NAME} {VERSION}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_dl = sub.add_parser("download", parents=[common],
                          help="download one or more video URLs")
    p_dl.add_argument("urls", nargs="+", help="video or playlist URLs")

    p_search = sub.add_parser("search", parents=[common],
                              help="search for videos and optionally download them")
    p_search.add_argument("query", help="search query")
    p_search.add_argument("-n", "--limit", type=int, default=10,
                          help="number of results to fetch (default: 10, max: 50)")
    p_search.add_argument("--download", metavar="INDICES", default=None,
                          help="download selected results, e.g. 1,3-5")
    p_search.add_argument("--all", action="store_true",
                          help="download all results")
    p_search.add_argument("--json", action="store_true",
                          help="print raw JSON instead of a table")

    p_info = sub.add_parser("info", parents=[common],
                            help="show metadata for a URL without downloading")
    p_info.add_argument("url", help="video URL")
    p_info.add_argument("--json", action="store_true", help="print raw JSON")

    sub.add_parser("doctor", parents=[common],
                   help="check dependencies and the output directory")

    return parser


def options_from_args(args: argparse.Namespace) -> CommonOptions:
    return CommonOptions(
        output_dir=Path(args.output_dir).expanduser(),
        fmt=args.fmt,
        quality=args.quality,
        audio_only=args.audio_only,
        playlist=args.playlist,
        archive=Path(args.archive).expanduser() if args.archive else None,
        cookies=Path(args.cookies).expanduser() if args.cookies else None,
        proxy=args.proxy,
        limit_rate=args.limit_rate,
        dry_run=args.dry_run,
        embed=not args.no_embed,
        verbose=args.verbose,
    )


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    opts = options_from_args(args)

    base = find_ytdlp()
    if base is None:
        print(
            textwrap.dedent(
                """\
                error: yt-dlp was not found.

                Install it with one of:
                  pip install -U yt-dlp
                  python3 -m pip install -U yt-dlp
                  brew install yt-dlp        # macOS / Linuxbrew
                  winget install yt-dlp      # Windows

                You can also set YTDLP_PATH to the yt-dlp executable.
                """
            ),
            file=sys.stderr,
        )
        return 2

    if args.command == "download":
        return cmd_download(base, opts, args.urls)
    if args.command == "search":
        limit = max(1, min(int(args.limit), 50))
        return cmd_search(base, opts, args.query, limit, args.download, args.all, args.json)
    if args.command == "info":
        return cmd_info(base, opts, args.url, args.json)
    if args.command == "doctor":
        return cmd_doctor(base, opts)
    parser.error(f"unknown command {args.command!r}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
