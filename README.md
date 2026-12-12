# Mirror Status
- GitHub: https://github.com/BENDER35/sc_busqpor_3000
- GitLab: https://gitlab.com/BENDER_5000/sc_busqpor_3000

This project is mirrored between GitHub and GitLab for backup and accessibility.


[Español](README.es.md) · [Bable/Asturianu](README.ast.md) · [English](README.md)

A friendly command line tool to **search and download videos you own or are
allowed to download**. It is a small, well-documented wrapper around
[yt-dlp](https://github.com/yt-dlp/yt-dlp) with two implementations:

- **Python** — cross-platform script (`src/python/video_downloader.py`).
- **.NET** — self-contained Windows console app (`dotnet/VideoDownloader`).

> **Legal notice**
>
> Use this tool only for content you own or have permission to download, for
> example your own uploads, public-domain works, Creative Commons material, or
> content whose license and terms allow downloading. You are responsible for
> complying with copyright law and with the terms of service of every site you
> use. The authors do not support copyright infringement or the circumvention
> of technical protection measures.

---

## Features

- Search videos and pick results interactively (`search ... --download 1,3-5`)
- Download single videos or full playlists
- Choose a maximum quality (`-q 720`, `-q 1080`, or `best`)
- Extract audio as MP3 (`--audio-only`)
- Embed metadata and use `ffmpeg` for merging when available
- Resume interrupted downloads and skip already-downloaded items (`--archive`)
- Cookies, proxy and rate-limit support for legitimate access
- `info` command with human-readable or raw JSON output
- `doctor` command that checks dependencies and can install `yt-dlp`
- Dry-run mode (`--dry-run`) to test a command without writing media
- Python unit tests, a functional smoke test and a mirror test

## Requirements

| Component | Needed for | Notes |
|-----------|------------|-------|
| Python 3.10+ | Python script | `yt-dlp` is installed with `pip` |
| yt-dlp | Both versions | The Windows release bundles `yt-dlp.exe` |
| ffmpeg | Merging formats, MP3, thumbnails | Optional but recommended |
| .NET 10 SDK | Building the .NET version | Only needed to compile from source |

## Quick start (Python)

```bash
git clone https://github.com/BENDER35/video-downloader.git
cd video-downloader

python3 -m pip install -r src/python/requirements.txt
python3 src/python/video_downloader.py doctor

# Search and list results
python3 src/python/video_downloader.py search "creative commons nature" -n 5

# Search and download the first result
python3 src/python/video_downloader.py search "creative commons nature" --download 1

# Download a URL at 1080p into ./downloads
python3 src/python/video_downloader.py download "https://example.com/video" -q 1080 -o downloads

# Download only the audio
python3 src/python/video_downloader.py download "https://example.com/video" --audio-only
```

If `yt-dlp` is not on your `PATH`, set `YTDLP_PATH`:

```bash
export YTDLP_PATH="$HOME/.local/bin/yt-dlp"      # Linux/macOS
setx YTDLP_PATH "C:\tools\yt-dlp.exe"            # Windows (new terminal)
```

## Quick start (Windows .NET)

Download `video-downloader-1.0.0-win-x64.zip` from the
[releases page](https://github.com/BENDER35/video-downloader/releases), then:

```powershell
Expand-Archive .\video-downloader-1.0.0-win-x64.zip -DestinationPath .
cd .\win-x64
.\VideoDownloader.exe doctor
.\VideoDownloader.exe search "creative commons nature" -n 5
.\VideoDownloader.exe search "creative commons nature" --download 1
.\VideoDownloader.exe download "https://example.com/video" -q 1080
```

The release package includes `yt-dlp.exe` next to `VideoDownloader.exe`. If you
build from source and it is missing, run:

```powershell
.\VideoDownloader.exe doctor --install-ytdlp
```

## Usage

```
VideoDownloader <command> [options]

Commands:
  download <url> [url...]   Download one or more videos or playlists
  search <query>            Search and optionally download results
  info <url>                Show metadata without downloading
  doctor                    Check dependencies and the output directory
```

### Common options

| Option | Description |
|--------|-------------|
| `-o, --output <dir>` | Output directory (default: `downloads`) |
| `-f, --format <selector>` | yt-dlp format selector (default: `bv*+ba/b`) |
| `-q, --quality <height>` | Maximum height: `720`, `1080`, `best`… |
| `--audio-only` | Extract audio as MP3 |
| `--playlist` | Download the whole playlist |
| `--archive <file>` | Record downloaded IDs and skip them later |
| `--cookies <file>` | Netscape cookies file for sites that need login |
| `--proxy <url>` | Use a proxy, e.g. `socks5://127.0.0.1:1080` |
| `--limit-rate <rate>` | Limit speed, e.g. `2M` |
| `--dry-run` | Simulate without writing media files |
| `--no-embed` | Do not embed metadata |
| `-v, --verbose` | Print the yt-dlp command |
| `-h, --help` | Show help |

### Search options

| Option | Description |
|--------|-------------|
| `-n, --limit <n>` | Number of results (1–50, default 10) |
| `--download <indices>` | Download selected results, e.g. `1,3-5` |
| `--all` | Download every result |
| `--json` | Print the raw JSON from yt-dlp |

### Examples

```bash
# Show metadata
python3 src/python/video_downloader.py info "https://example.com/video"

# Save the metadata as JSON
python3 src/python/video_downloader.py info "https://example.com/video" --json > video.json

# Use a download archive to avoid duplicates
python3 src/python/video_downloader.py download \
  "https://example.com/playlist" --playlist \
  --archive archive.txt -o videos

# Check the exact yt-dlp command without downloading
python3 src/python/video_downloader.py download "https://example.com/video" --dry-run -v
```

## Output naming

Files are saved as `%(title).200B [%(id)s].%(ext)s`, so a video is easy to
identify and unlikely to collide. Change it with `-o` for the directory or by
editing `OUTPUT_TEMPLATE` in the source.

## Build the .NET version from source

```bash
dotnet build dotnet/VideoDownloader/VideoDownloader.csproj -c Release
dotnet run --project dotnet/VideoDownloader -- --help

# Windows self-contained single file
dotnet publish dotnet/VideoDownloader/VideoDownloader.csproj \
  -c Release -r win-x64 --self-contained true \
  -p:PublishSingleFile=true -p:IncludeNativeLibrariesForSelfExtract=true \
  -o dist/win-x64
```

## Tests

```bash
# Unit tests (no network)
python3 -m unittest discover -s tests -v

# Real download test with a 1 MB public test clip
RUN_INTEGRATION=1 python3 -m unittest tests.test_video_downloader.TestIntegration -v

# End-to-end smoke test (Python + .NET)
bash scripts/smoke-test.sh

# Bidirectional mirror test using local bare repositories
bash scripts/test-mirror.sh
```

## Repository mirror

The project is mirrored both ways between GitHub and GitLab:

- GitHub: <https://github.com/BENDER35/video-downloader>
- GitLab: <https://gitlab.com/BENDER_5000/video-downloader>

`scripts/mirror.sh` is idempotent: it fast-forwards when one side is ahead,
merges when both sides diverged, and does nothing when they match. It is run by
GitHub Actions on every push and every 6 hours, and by a GitLab scheduled
pipeline. See [docs/MIRROR.md](docs/MIRROR.md) for setup and secrets.

## Project layout

```
.
├── src/python/          Python implementation and requirements
├── dotnet/VideoDownloader/  .NET console app
├── tests/               Python unit tests
├── scripts/             smoke test, mirror, release builder
├── docs/                guides (English, Spanish, Asturian) and mirror docs
└── .github/workflows/   CI and GitHub → GitLab mirror
```

## Documentation

- [English guide](docs/GUIDE.md)
- [Guía en español](docs/GUIA.es.md)
- [Guía n'asturianu/bable](docs/GUIA.ast.md)
- [Mirror setup](docs/MIRROR.md)
- [Windows notes](docs/WINDOWS.txt)

## License

MIT. See [LICENSE](LICENSE). `yt-dlp` is distributed under the Unlicense and is
not bundled in the source repository; the Windows release downloads it from its
official release page.


## Uso en Windows

- **WSL2 (recomendado):** `wsl --install`, después abre Ubuntu y ejecuta los scripts `.sh` como en Linux.
- **PowerShell nativo:** los scripts de espejo tienen versión `.ps1` en `scripts/`:

```powershell
$env:GITLAB_TOKEN = "tu-token-de-gitlab"
.\scripts\mirror-to-gitlab.ps1
$env:GH_TOKEN = "tu-token-de-github"
.\scripts\mirror-to-github.ps1
```

- Si el script principal solo existe en Bash, ejecútalo desde WSL o Git Bash.


## Uso en Android

- **Termux (recomendado):** instala Termux desde F-Droid y ejecuta `pkg update && pkg install git openssh`; después clona el repositorio con `git clone <url>`.
- **Scripts de espejo para Termux:** están en `scripts/` con el sufijo `.termux.sh`:

```bash
export GITLAB_TOKEN="tu-token-de-gitlab"
./scripts/mirror-to-gitlab.termux.sh
export GH_TOKEN="tu-token-de-github"
./scripts/mirror-to-github.termux.sh
```

- Los scripts `.sh` originales también funcionan en Termux. Si alguna herramienta requiere escritorio, usa `proot-distro install ubuntu`.


## Versión Windows (.NET)

El espejo también está implementado en C#/.NET 10 en `dotnet/MirrorNet`:

```powershell
cd dotnet\MirrorNet
dotnet publish -c Release -r win-x64 --self-contained false
$env:GITLAB_TOKEN = "tu-token-de-gitlab"
.\bin\Release\net10.0\win-x64\publish\MirrorNet.exe --to=gitlab
$env:GH_TOKEN = "tu-token-de-github"
.\bin\Release\net10.0\win-x64\publish\MirrorNet.exe --to=github
```

Los repositorios de destino ya vienen configurados en `mirror.json`; también puedes indicarlos con `--repo=owner/name.git`.

<!-- PLATAFORMAS:INICIO -->
## Plataformas: Windows · Android (APK) · Termux y espejo GitHub <-> GitLab

| Plataforma | Versión en este repo | Uso |
|---|---|---|
| Linux | Programa principal del repo (`dotnet/VideoDownloader/VideoDownloader.csproj`) | Ejecuta el programa como indica el README principal |
| Windows | `windows/video-downloader.cmd` / `windows/video-downloader.ps1`, o el proyecto .NET: `dotnet/VideoDownloader/VideoDownloader.csproj` | `powershell -ExecutionPolicy Bypass -File windows\video-downloader.ps1 --list` · `windows\video-downloader.cmd` |
| Android (APK) | `android/video-downloader.apk` (WebView + puente a Termux) | Instala el APK y pulsa «Ejecutar en Termux» (requiere Termux de F-Droid) |
| Termux | `termux/video-downloader.sh` | `bash termux/video-downloader.sh --install` · `bash termux/video-downloader.sh --list` · `bash termux/video-downloader.sh --run 1` |

- **Espejo bidireccional automático:** GitHub: https://github.com/BENDER35/video-downloader · GitLab: https://gitlab.com/BENDER_5000/video-downloader
- GitLab → GitHub: *push mirror* nativo de GitLab (Settings → Repository → Mirroring) + respaldo `mirror-pull-gitlab.yml`.
- GitHub → GitLab: workflow `mirror-to-gitlab.yml` + `scripts/mirror.sh --to gitlab` (sin `--force`; si diverge, avisa).
- Verificar sin escribir: `bash scripts/mirror.sh --to gitlab --verify` y `bash scripts/mirror.sh --to github --verify`.
- Detalle completo y comandos de compilación: [`PLATAFORMAS.md`](PLATAFORMAS.md).
<!-- PLATAFORMAS:FIN -->
