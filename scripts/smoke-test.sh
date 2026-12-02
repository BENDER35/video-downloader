#!/usr/bin/env bash
# Functional smoke test: runs both implementations against a tiny public test video.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

URL="https://test-videos.co.uk/vids/bigbuckbunny/mp4/h264/360/Big_Buck_Bunny_360_10s_1MB.mp4"

echo "== Python: help =="
python3 "$ROOT/src/python/video_downloader.py" --help >/dev/null

echo "== Python: doctor =="
python3 "$ROOT/src/python/video_downloader.py" doctor -o "$TMP/python-out"

echo "== Python: download =="
python3 "$ROOT/src/python/video_downloader.py" download "$URL" -o "$TMP/python-out"
test -n "$(find "$TMP/python-out" -type f -size +100k -print -quit)"

echo "== .NET: build =="
dotnet build "$ROOT/dotnet/VideoDownloader/VideoDownloader.csproj" -c Release >/dev/null
NET_BIN="$ROOT/dotnet/VideoDownloader/bin/Release/net10.0/VideoDownloader"

echo "== .NET: doctor =="
"$NET_BIN" doctor -o "$TMP/net-out"

echo "== .NET: download =="
"$NET_BIN" download "$URL" -o "$TMP/net-out"
test -n "$(find "$TMP/net-out" -type f -size +100k -print -quit)"

echo
echo "Smoke test passed."
