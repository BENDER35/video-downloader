# Video Downloader

[Español](README.es.md) · [Bable/Asturianu](README.ast.md) · [English](README.md)

Ferramienta de llinia de comandos pa **buscar y descargar vídeos que seyan tos
o pa los que tengas permisu de descarga**. Ye un envoltorio pequeñu y bien
documentáu sobre [yt-dlp](https://github.com/yt-dlp/yt-dlp) con dos
implementaciones:

- **Python** — script multiplataforma (`src/python/video_downloader.py`).
- **.NET** — aplicación de consola autocontenida pa Windows
  (`dotnet/VideoDownloader`).

> **Avisu llegal**
>
> Usa esta ferramienta solo con conteníu propio o pa el que tengas permisu de
> descarga: les tos propies xubíes, obres de dominiu públicu, material con
> llicencia Creative Commons o conteníu que los sos términos permitan la
> descarga. Yes responsable de cumplir la llexislación de derechos d'autor y
> los términos de serviciu de cada sitiu. Los autores nun sofiten la infracción
> de derechos d'autor nin la elusión de midíes teunolóxiques de proteición.

---

## Carauterístiques

- Búsqueda de vídeos y seleición de resultaos (`search ... --download 1,3-5`)
- Descarga de vídeos sueltos o llistes de reproducción completes
- Calidá máxima configurable (`-q 720`, `-q 1080` o `best`)
- Estracción d'audiu a MP3 (`--audio-only`)
- Inxertu de metadatos y usu de `ffmpeg` pa fusionar formatos
- Reanudación de descargues y omisión d'elementos yá descargaos (`--archive`)
- Cookies, proxy y llende de velocidá pa accesos llexítimos
- Comandu `info` con salida llexible o JSON
- Comandu `doctor` que comprueba dependencies y pue instalar `yt-dlp`
- Mou de simulación (`--dry-run`) pa probar ensin escribir archivos
- Pruebes unitaries en Python, prueba funcional y prueba del espeyu

## Requisitos

| Componente | Pa qué | Notes |
|------------|--------|-------|
| Python 3.10+ | Script de Python | `yt-dlp` instálase con `pip` |
| yt-dlp | Dambes versiones | La release de Windows inclúi `yt-dlp.exe` |
| ffmpeg | Fusión de formatos, MP3, miniatures | Opcional pero recomendáu |
| .NET 10 SDK | Compilar la versión .NET | Solo pa compilar dende'l códigu |

## Inicio rápidu (Python)

```bash
git clone https://github.com/BENDER35/video-downloader.git
cd video-downloader

python3 -m pip install -r src/python/requirements.txt
python3 src/python/video_downloader.py doctor

# Buscar y llistar resultaos
python3 src/python/video_downloader.py search "naturaleza creative commons" -n 5

# Buscar y descargar el primer resultáu
python3 src/python/video_downloader.py search "naturaleza creative commons" --download 1

# Descargar una URL a 1080p en ./downloads
python3 src/python/video_downloader.py download "https://example.com/video" -q 1080 -o downloads

# Descargar solo l'audiu
python3 src/python/video_downloader.py download "https://example.com/video" --audio-only
```

Si `yt-dlp` nun ta nel `PATH`, define `YTDLP_PATH`:

```bash
export YTDLP_PATH="$HOME/.local/bin/yt-dlp"      # Linux/macOS
setx YTDLP_PATH "C:\tools\yt-dlp.exe"            # Windows (terminal nueva)
```

## Inicio rápidu (Windows .NET)

Descarga `video-downloader-1.0.0-win-x64.zip` dende la
[páxina de releases](https://github.com/BENDER35/video-downloader/releases) y
dempués:

```powershell
Expand-Archive .\video-downloader-1.0.0-win-x64.zip -DestinationPath .
cd .\win-x64
.\VideoDownloader.exe doctor
.\VideoDownloader.exe search "naturaleza creative commons" -n 5
.\VideoDownloader.exe search "naturaleza creative commons" --download 1
.\VideoDownloader.exe download "https://example.com/video" -q 1080
```

El paquete inclúi `yt-dlp.exe` xunto a `VideoDownloader.exe`. Si compiles dende
el códigu y falta, executa:

```powershell
.\VideoDownloader.exe doctor --install-ytdlp
```

## Usu

```
VideoDownloader <comandu> [opciones]

Comandos:
  download <url> [url...]   Descarga unu o dellos vídeos o llistes
  search <consulta>         Busca y, opcionalmente, descarga resultaos
  info <url>                Amuesa metadatos ensin descargar
  doctor                    Comprueba dependencies y el direutoriu de salida
```

### Opciones comunes

| Opción | Descripción |
|--------|-------------|
| `-o, --output <dir>` | Direutoriu de salida (por defectu: `downloads`) |
| `-f, --format <selector>` | Selector de formatu de yt-dlp (por defectu: `bv*+ba/b`) |
| `-q, --quality <altura>` | Altura máxima: `720`, `1080`, `best`… |
| `--audio-only` | Estrai l'audiu como MP3 |
| `--playlist` | Descarga la llista de reproducción completa |
| `--archive <archivu>` | Rexistra IDs descargaos y omítelos dempués |
| `--cookies <archivu>` | Archivu de cookies Netscape pa sitios con login |
| `--proxy <url>` | Usa un proxy, p. ex. `socks5://127.0.0.1:1080` |
| `--limit-rate <tasa>` | Llenda la velocidá, p. ex. `2M` |
| `--dry-run` | Simula ensin escribir archivos de medios |
| `--no-embed` | Nun inxerta metadatos |
| `-v, --verbose` | Amuesa'l comandu de yt-dlp |
| `-h, --help` | Amuesa l'ayuda |

### Opciones de búsqueda

| Opción | Descripción |
|--------|-------------|
| `-n, --limit <n>` | Númberu de resultaos (1–50, por defectu 10) |
| `--download <índices>` | Descarga los resultaos indicaos, p. ex. `1,3-5` |
| `--all` | Descarga tolos resultaos |
| `--json` | Amuesa'l JSON orixinal de yt-dlp |

### Exemplos

```bash
# Ver metadatos
python3 src/python/video_downloader.py info "https://example.com/video"

# Guardar metadatos como JSON
python3 src/python/video_downloader.py info "https://example.com/video" --json > video.json

# Archivu de descargues pa nun repetir
python3 src/python/video_downloader.py download \
  "https://example.com/playlist" --playlist \
  --archive archive.txt -o videos

# Ver el comandu exactu de yt-dlp ensin descargar
python3 src/python/video_downloader.py download "https://example.com/video" --dry-run -v
```

## Nomes d'archivu

Los archivos guárdense como `%(title).200B [%(id)s].%(ext)s`, de forma que cada
vídeu ye fácil d'identificar y ye difícil que colisione. Camuda'l direutoriu con
`-o` o la plantía `OUTPUT_TEMPLATE` nel códigu.

## Compilar la versión .NET dende'l códigu

```bash
dotnet build dotnet/VideoDownloader/VideoDownloader.csproj -c Release
dotnet run --project dotnet/VideoDownloader -- --help

# Archivu únicu autocontenido pa Windows
dotnet publish dotnet/VideoDownloader/VideoDownloader.csproj \
  -c Release -r win-x64 --self-contained true \
  -p:PublishSingleFile=true -p:IncludeNativeLibrariesForSelfExtract=true \
  -o dist/win-x64
```

## Pruebes

```bash
# Pruebes unitaries (ensin rede)
python3 -m unittest discover -s tests -v

# Prueba real de descarga con un clip públicu de 1 MB
RUN_INTEGRATION=1 python3 -m unittest tests.test_video_downloader.TestIntegration -v

# Prueba funcional completa (Python + .NET)
bash scripts/smoke-test.sh

# Prueba del espeyu bidireccional con repositorios locales
bash scripts/test-mirror.sh
```

## Espeyu del repositoriu

El proyeutu sincronízase nos dos sentíos ente GitHub y GitLab:

- GitHub: <https://github.com/BENDER35/video-downloader>
- GitLab: <https://gitlab.com/BENDER_5000/video-downloader>

`scripts/mirror.sh` ye idempotente: avanza rápido cuando un llau va per delantre,
fusiona cuando ambos diverxen y nun fai nada cuando coinciden. Execútalu GitHub
Actions en cada push y cada 6 hores, y una pipeline programada de GitLab.
Consulta [docs/MIRROR.md](docs/MIRROR.md) pa la configuración y los secretos.

## Estructura del proyeutu

```
.
├── src/python/              Implementación en Python y dependencies
├── dotnet/VideoDownloader/  Aplicación de consola .NET
├── tests/                   Pruebes unitaries de Python
├── scripts/                 prueba funcional, espeyu, xenerador de release
├── docs/                    guíes (inglés, español, bable) y espeyu
└── .github/workflows/       CI y espeyu GitHub → GitLab
```

## Documentación

- [Guía n'inglés](docs/GUIDE.md)
- [Guía n'español](docs/GUIA.es.md)
- [Guía n'asturianu/bable](docs/GUIA.ast.md)
- [Configuración del espeyu](docs/MIRROR.md)
- [Notes de Windows](docs/WINDOWS.txt)

## Llicencia

MIT. Consulta [LICENSE](LICENSE). `yt-dlp` distribúise baxo la Unlicense y nun
s'inclúi nel repositoriu; la release de Windows descárgalu dende la so páxina
oficial de releases.
