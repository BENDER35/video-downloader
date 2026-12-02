# Video Downloader

[Español](README.es.md) · [Bable/Asturianu](README.ast.md) · [English](README.md)

Herramienta de línea de comandos para **buscar y descargar vídeos que sean
tuyos o que tengas permiso para descargar**. Es un envoltorio pequeño y bien
documentado sobre [yt-dlp](https://github.com/yt-dlp/yt-dlp) con dos
implementaciones:

- **Python** — script multiplataforma (`src/python/video_downloader.py`).
- **.NET** — aplicación de consola autocontenida para Windows
  (`dotnet/VideoDownloader`).

> **Aviso legal**
>
> Usa esta herramienta solo con contenido propio o para el que tengas permiso
> de descarga: tus propias subidas, obras de dominio público, material con
> licencia Creative Commons o contenido cuyos términos permitan la descarga.
> Eres responsable de cumplir la legislación de derechos de autor y los
> términos de servicio de cada sitio. Los autores no apoyan la infracción de
> derechos de autor ni la elusión de medidas tecnológicas de protección.

---

## Características

- Búsqueda de vídeos y selección de resultados (`search ... --download 1,3-5`)
- Descarga de vídeos sueltos o listas de reproducción completas
- Calidad máxima configurable (`-q 720`, `-q 1080` o `best`)
- Extracción de audio a MP3 (`--audio-only`)
- Incrustación de metadatos y uso de `ffmpeg` para fusionar formatos
- Reanudación de descargas y omisión de elementos ya descargados (`--archive`)
- Cookies, proxy y límite de velocidad para accesos legítimos
- Comando `info` con salida legible o JSON
- Comando `doctor` que comprueba dependencias y puede instalar `yt-dlp`
- Modo de simulación (`--dry-run`) para probar sin escribir archivos
- Pruebas unitarias en Python, prueba funcional y prueba del espejo

## Requisitos

| Componente | Para qué | Notas |
|------------|----------|-------|
| Python 3.10+ | Script de Python | `yt-dlp` se instala con `pip` |
| yt-dlp | Ambas versiones | La release de Windows incluye `yt-dlp.exe` |
| ffmpeg | Fusión de formatos, MP3, miniaturas | Opcional pero recomendado |
| .NET 10 SDK | Compilar la versión .NET | Solo para compilar desde el código |

## Inicio rápido (Python)

```bash
git clone https://github.com/BENDER35/video-downloader.git
cd video-downloader

python3 -m pip install -r src/python/requirements.txt
python3 src/python/video_downloader.py doctor

# Buscar y listar resultados
python3 src/python/video_downloader.py search "naturaleza creative commons" -n 5

# Buscar y descargar el primer resultado
python3 src/python/video_downloader.py search "naturaleza creative commons" --download 1

# Descargar una URL a 1080p en ./downloads
python3 src/python/video_downloader.py download "https://example.com/video" -q 1080 -o downloads

# Descargar solo el audio
python3 src/python/video_downloader.py download "https://example.com/video" --audio-only
```

Si `yt-dlp` no está en el `PATH`, define `YTDLP_PATH`:

```bash
export YTDLP_PATH="$HOME/.local/bin/yt-dlp"      # Linux/macOS
setx YTDLP_PATH "C:\tools\yt-dlp.exe"            # Windows (terminal nueva)
```

## Inicio rápido (Windows .NET)

Descarga `video-downloader-1.0.0-win-x64.zip` desde la
[página de releases](https://github.com/BENDER35/video-downloader/releases) y
después:

```powershell
Expand-Archive .\video-downloader-1.0.0-win-x64.zip -DestinationPath .
cd .\win-x64
.\VideoDownloader.exe doctor
.\VideoDownloader.exe search "naturaleza creative commons" -n 5
.\VideoDownloader.exe search "naturaleza creative commons" --download 1
.\VideoDownloader.exe download "https://example.com/video" -q 1080
```

El paquete incluye `yt-dlp.exe` junto a `VideoDownloader.exe`. Si compilas
desde el código y falta, ejecuta:

```powershell
.\VideoDownloader.exe doctor --install-ytdlp
```

## Uso

```
VideoDownloader <comando> [opciones]

Comandos:
  download <url> [url...]   Descarga uno o varios vídeos o listas
  search <consulta>         Busca y, opcionalmente, descarga resultados
  info <url>                Muestra metadatos sin descargar
  doctor                    Comprueba dependencias y el directorio de salida
```

### Opciones comunes

| Opción | Descripción |
|--------|-------------|
| `-o, --output <dir>` | Directorio de salida (por defecto: `downloads`) |
| `-f, --format <selector>` | Selector de formato de yt-dlp (por defecto: `bv*+ba/b`) |
| `-q, --quality <altura>` | Altura máxima: `720`, `1080`, `best`… |
| `--audio-only` | Extrae el audio como MP3 |
| `--playlist` | Descarga la lista de reproducción completa |
| `--archive <archivo>` | Registra IDs descargados y los omite después |
| `--cookies <archivo>` | Archivo de cookies Netscape para sitios con login |
| `--proxy <url>` | Usa un proxy, p. ej. `socks5://127.0.0.1:1080` |
| `--limit-rate <tasa>` | Limita la velocidad, p. ej. `2M` |
| `--dry-run` | Simula sin escribir archivos de medios |
| `--no-embed` | No incrusta metadatos |
| `-v, --verbose` | Muestra el comando de yt-dlp |
| `-h, --help` | Muestra la ayuda |

### Opciones de búsqueda

| Opción | Descripción |
|--------|-------------|
| `-n, --limit <n>` | Número de resultados (1–50, por defecto 10) |
| `--download <índices>` | Descarga los resultados indicados, p. ej. `1,3-5` |
| `--all` | Descarga todos los resultados |
| `--json` | Muestra el JSON original de yt-dlp |

### Ejemplos

```bash
# Ver metadatos
python3 src/python/video_downloader.py info "https://example.com/video"

# Guardar metadatos como JSON
python3 src/python/video_downloader.py info "https://example.com/video" --json > video.json

# Archivo de descargas para no repetir
python3 src/python/video_downloader.py download \
  "https://example.com/playlist" --playlist \
  --archive archive.txt -o videos

# Ver el comando exacto de yt-dlp sin descargar
python3 src/python/video_downloader.py download "https://example.com/video" --dry-run -v
```

## Nombres de archivo

Los archivos se guardan como `%(title).200B [%(id)s].%(ext)s`, de forma que
cada vídeo es fácil de identificar y es difícil que colisione. Cambia el
directorio con `-o` o la plantilla `OUTPUT_TEMPLATE` en el código.

## Compilar la versión .NET desde el código

```bash
dotnet build dotnet/VideoDownloader/VideoDownloader.csproj -c Release
dotnet run --project dotnet/VideoDownloader -- --help

# Archivo único autocontenido para Windows
dotnet publish dotnet/VideoDownloader/VideoDownloader.csproj \
  -c Release -r win-x64 --self-contained true \
  -p:PublishSingleFile=true -p:IncludeNativeLibrariesForSelfExtract=true \
  -o dist/win-x64
```

## Pruebas

```bash
# Pruebas unitarias (sin red)
python3 -m unittest discover -s tests -v

# Prueba real de descarga con un clip público de 1 MB
RUN_INTEGRATION=1 python3 -m unittest tests.test_video_downloader.TestIntegration -v

# Prueba funcional completa (Python + .NET)
bash scripts/smoke-test.sh

# Prueba del espejo bidireccional con repositorios locales
bash scripts/test-mirror.sh
```

## Espejo del repositorio

El proyecto se sincroniza en ambos sentidos entre GitHub y GitLab:

- GitHub: <https://github.com/BENDER35/video-downloader>
- GitLab: <https://gitlab.com/BENDER_5000/video-downloader>

`scripts/mirror.sh` es idempotente: avanza rápido cuando un lado va por delante,
fusiona cuando ambos divergen y no hace nada cuando coinciden. Lo ejecuta GitHub
Actions en cada push y cada 6 horas, y una pipeline programada de GitLab. Consulta
[docs/MIRROR.md](docs/MIRROR.md) para la configuración y los secretos.

## Estructura del proyecto

```
.
├── src/python/              Implementación en Python y dependencias
├── dotnet/VideoDownloader/  Aplicación de consola .NET
├── tests/                   Pruebas unitarias de Python
├── scripts/                 prueba funcional, espejo, generador de release
├── docs/                    guías (inglés, español, bable) y espejo
└── .github/workflows/       CI y espejo GitHub → GitLab
```

## Documentación

- [Guía en inglés](docs/GUIDE.md)
- [Guía en español](docs/GUIA.es.md)
- [Guía n'asturianu/bable](docs/GUIA.ast.md)
- [Configuración del espejo](docs/MIRROR.md)
- [Notas de Windows](docs/WINDOWS.txt)

## Licencia

MIT. Consulta [LICENSE](LICENSE). `yt-dlp` se distribuye bajo la Unlicense y no
se incluye en el repositorio; la release de Windows lo descarga desde su página
oficial de releases.
