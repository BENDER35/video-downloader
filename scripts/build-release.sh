#!/usr/bin/env bash
# Build the release artifacts under dist/.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VERSION="${VERSION:-1.0.0}"
DIST="$ROOT/dist"

rm -rf "$DIST"
mkdir -p "$DIST"

echo "== Source archive =="
git -C "$ROOT" archive --format=zip \
  --prefix="video-downloader-${VERSION}/" \
  -o "$DIST/video-downloader-${VERSION}-source.zip" HEAD

echo "== Python package =="
PY_DIR="$DIST/video-downloader-${VERSION}-python"
mkdir -p "$PY_DIR"
cp "$ROOT/src/python/video_downloader.py" "$ROOT/src/python/requirements.txt" "$PY_DIR/"
cp "$ROOT/README.md" "$ROOT/README.es.md" "$ROOT/README.ast.md" "$ROOT/LICENSE" "$PY_DIR/"
(cd "$DIST" && zip -qr "video-downloader-${VERSION}-python.zip" "video-downloader-${VERSION}-python")

echo "== Windows self-contained build =="
dotnet publish "$ROOT/dotnet/VideoDownloader/VideoDownloader.csproj" \
  -c Release \
  -r win-x64 \
  --self-contained true \
  -p:PublishSingleFile=true \
  -p:IncludeNativeLibrariesForSelfExtract=true \
  -o "$DIST/win-x64"

echo "== Bundling yt-dlp.exe =="
curl -fL --retry 3 --retry-delay 2 \
  -o "$DIST/win-x64/yt-dlp.exe" \
  https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp.exe

cp "$ROOT/docs/WINDOWS.txt" "$DIST/win-x64/README-WINDOWS.txt"
(cd "$DIST" && zip -qr "video-downloader-${VERSION}-win-x64.zip" win-x64)

echo "== Checksums =="
(cd "$DIST" && sha256sum ./*.zip > SHA256SUMS.txt)

echo
ls -lh "$DIST"
