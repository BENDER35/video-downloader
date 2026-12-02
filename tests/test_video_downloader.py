#!/usr/bin/env python3
"""Unit tests for the Python video downloader."""
from __future__ import annotations

import argparse
import contextlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "src" / "python" / "video_downloader.py"

spec = importlib.util.spec_from_file_location("video_downloader", SCRIPT)
assert spec and spec.loader
vd = importlib.util.module_from_spec(spec)
# Required on Python < 3.13 so dataclasses can resolve the module namespace.
sys.modules[spec.name] = vd
spec.loader.exec_module(vd)


class TestParsing(unittest.TestCase):
    def test_quality(self) -> None:
        self.assertIsNone(vd.parse_quality(None))
        self.assertIsNone(vd.parse_quality("best"))
        self.assertIsNone(vd.parse_quality("MAX"))
        self.assertEqual(vd.parse_quality("720"), 720)
        self.assertEqual(vd.parse_quality("1080p"), 1080)
        self.assertEqual(vd.parse_quality("144"), 144)

    def test_quality_invalid(self) -> None:
        for value in ("abc", "100", "5000", "-1"):
            with self.subTest(value=value), self.assertRaises(argparse.ArgumentTypeError):
                vd.parse_quality(value)

    def test_indices(self) -> None:
        self.assertEqual(vd.parse_indices("1,3-5"), [1, 3, 4, 5])
        self.assertEqual(vd.parse_indices("2,2,1"), [2, 1])

    def test_indices_invalid(self) -> None:
        for value in ("0", "5-3", "x", ""):
            with self.subTest(value=value), self.assertRaises((ValueError, argparse.ArgumentTypeError)):
                vd.parse_indices(value)

    def test_duration(self) -> None:
        self.assertEqual(vd.human_duration(65), "1:05")
        self.assertEqual(vd.human_duration(3661), "1:01:01")
        self.assertEqual(vd.human_duration(None), "?")
        self.assertEqual(vd.human_duration("bad"), "?")

    def test_shorten(self) -> None:
        self.assertEqual(vd.shorten("hello   world", 20), "hello world")
        self.assertEqual(vd.shorten("abcdef", 4), "abc…")


class TestDownloadArgs(unittest.TestCase):
    def test_video_args(self) -> None:
        args = vd.build_download_args(
            ["https://example.com/v"],
            output_dir=Path("/tmp/out"),
            quality=720,
        )
        self.assertIn("-P", args)
        self.assertIn("/tmp/out", args)
        self.assertIn("res:720", args)
        self.assertIn("--no-playlist", args)
        self.assertIn("--embed-metadata", args)
        self.assertEqual(args[-1], "https://example.com/v")

    def test_audio_args(self) -> None:
        args = vd.build_download_args(
            ["https://example.com/v"],
            output_dir=Path("/tmp/out"),
            audio_only=True,
        )
        self.assertIn("-x", args)
        self.assertIn("--audio-format", args)
        self.assertNotIn("--embed-metadata", args)

    def test_optional_args(self) -> None:
        args = vd.build_download_args(
            ["https://example.com/v"],
            output_dir=Path("/tmp/out"),
            playlist=True,
            archive=Path("/tmp/archive.txt"),
            cookies=Path("/tmp/cookies.txt"),
            proxy="socks5://127.0.0.1:1080",
            limit_rate="2M",
            dry_run=True,
            embed=False,
        )
        self.assertIn("--yes-playlist", args)
        self.assertIn("--download-archive", args)
        self.assertIn("--cookies", args)
        self.assertIn("--proxy", args)
        self.assertIn("--limit-rate", args)
        self.assertIn("--simulate", args)
        self.assertNotIn("--embed-metadata", args)


class TestSearch(unittest.TestCase):
    def test_search_entries(self) -> None:
        payload = {
            "entries": [
                {
                    "title": "Example",
                    "url": "https://www.youtube.com/watch?v=abc",
                    "duration": 61,
                    "uploader": "Uploader",
                },
                {"title": "No URL"},
            ]
        }
        completed = subprocess.CompletedProcess(
            args=["yt-dlp"], returncode=0, stdout=json.dumps(payload), stderr=""
        )
        with mock.patch.object(vd, "run_ytdlp", return_value=completed) as runner:
            entries = vd._search_entries(["yt-dlp"], "query", 5)
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["title"], "Example")
        self.assertIn("ytsearch5:query", runner.call_args.args[1])

    def test_search_downloads_selection(self) -> None:
        entries = [
            {"title": "A", "url": "https://youtu.be/a", "duration": 1},
            {"title": "B", "url": "https://youtu.be/b", "duration": 2},
        ]
        opts = vd.CommonOptions(output_dir=Path("/tmp/out"))
        with mock.patch.object(vd, "find_ytdlp", return_value=["yt-dlp"]), \
             mock.patch.object(vd, "_search_entries", return_value=entries), \
             mock.patch.object(vd, "cmd_download", return_value=0) as download, \
             contextlib.redirect_stdout(io.StringIO()):
            code = vd.cmd_search(["yt-dlp"], opts, "query", 5, "2", False, False)
        self.assertEqual(code, 0)
        download.assert_called_once()
        self.assertEqual(download.call_args.args[2], ["https://youtu.be/b"])

    def test_search_out_of_range(self) -> None:
        entries = [{"title": "A", "url": "https://youtu.be/a"}]
        opts = vd.CommonOptions(output_dir=Path("/tmp/out"))
        with mock.patch.object(vd, "_search_entries", return_value=entries), \
             contextlib.redirect_stdout(io.StringIO()):
            code = vd.cmd_search(["yt-dlp"], opts, "query", 5, "3", False, False)
        self.assertEqual(code, 2)


class TestCli(unittest.TestCase):
    def test_help(self) -> None:
        completed = subprocess.run(
            [sys.executable, str(SCRIPT), "--help"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(completed.returncode, 0)
        self.assertIn("download", completed.stdout)
        self.assertIn("search", completed.stdout)

    def test_version(self) -> None:
        completed = subprocess.run(
            [sys.executable, str(SCRIPT), "--version"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(completed.returncode, 0)
        self.assertIn(vd.VERSION, completed.stdout)

    def test_doctor(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, \
             mock.patch.object(vd, "find_ytdlp", return_value=["yt-dlp"]), \
             mock.patch.object(vd, "get_ytdlp_version", return_value="test"), \
             contextlib.redirect_stdout(io.StringIO()) as output:
            code = vd.main(["doctor", "-o", tmp])
            self.assertEqual(code, 0)
            self.assertIn("writable", output.getvalue())
            self.assertFalse((Path(tmp) / ".write-test").exists())

    def test_missing_ytdlp(self) -> None:
        with mock.patch.object(vd, "find_ytdlp", return_value=None):
            code = vd.main(["download", "https://example.com/v"])
        self.assertEqual(code, 2)


@unittest.skipUnless(
    os.environ.get("RUN_INTEGRATION") == "1",
    "set RUN_INTEGRATION=1 to run network tests",
)
class TestIntegration(unittest.TestCase):
    """Real network test using a small public test video."""

    URL = (
        "https://test-videos.co.uk/vids/bigbuckbunny/mp4/h264/360/"
        "Big_Buck_Bunny_360_10s_1MB.mp4"
    )

    def test_download(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            code = vd.main(["download", self.URL, "-o", tmp])
            self.assertEqual(code, 0)
            files = [p for p in Path(tmp).iterdir() if p.stat().st_size > 0]
            self.assertTrue(files)


if __name__ == "__main__":
    unittest.main(verbosity=2)
