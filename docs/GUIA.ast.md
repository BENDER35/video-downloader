# Video Downloader — Guía didáutica

Esta guía enséñate a usar **Video Downloader** paso a paso. Ta pensada pa
principiantes: nun necesites saber Python nin .NET pa usar la ferramienta, solo
abrir una terminal y escribir comandos.

> **Úsala de forma responsable.** Descarga solo conteníu propio o pa el que
> tengas permisu de descarga. Respeta los derechos d'autor y los términos de
> serviciu de cada sitiu. Consulta la sección «Usu llegal y éticu».

---

## Qué vas aprender

1. A instalar la ferramienta y les sos dependencies.
2. A comprobar que too funciona con `doctor`.
3. A buscar vídeos y lleer la tabla de resultaos.
4. A descargar un vídeu, varios o una llista de reproducción.
5. A escoyer calidá, estraer audiu ya inxertar metadatos.
6. A evitar descargar dos veces el mesmu vídeu.
7. A diagnosticar y correxir los errores más habituales.

---

## Antes d'empezar

Necesites:

- Un ordenador con Windows, Linux o macOS.
- Una terminal (PowerShell en Windows, Terminal en Linux/macOS).
- Conexón a internet.
- Permisu pa descargar el conteníu que vas usar.

### Usu llegal y éticu

Esta ferramienta ye un envoltorio sobre `yt-dlp`. Nun te concede derechos sobre
nengún vídeu. Antes de descargar, entruga:

- ¿El vídeu ye míu o l'autor dame permisu?
- ¿Ye de dominiu públicu o tien una llicencia que permita la descarga?
- ¿Los términos de serviciu del sitiu permiten descargalu?
- ¿Voi redistribuilu? Si ye asina, ¿tengo los derechos necesarios?

Si dalguna respuesta ye «non» o «nun lo sé», nun descargues el vídeu. Los
autores d'esta ferramienta nun sofiten la infracción de derechos d'autor nin la
elusión de midíes teunolóxiques de proteición.

---

## Lección 1 — Instalación

### Opción A: Python (Windows, Linux, macOS)

1. Instala Python 3.10 o superior dende <https://www.python.org/downloads/>.
   En Windows, marca **«Add Python to PATH»** durante la instalación.
2. Abre una terminal y comprueba la versión:

   ```bash
   python3 --version
   ```

   En Windows el comandu pue ser `python --version`.

3. Clona el repositoriu ya instala la dependencia:

   ```bash
   git clone https://github.com/BENDER35/video-downloader.git
   cd video-downloader
   python3 -m pip install -r src/python/requirements.txt
   ```

4. (Recomendáu) Instala `ffmpeg`:
   - Windows: `winget install Gyan.FFmpeg`
   - macOS: `brew install ffmpeg`
   - Debian/Ubuntu: `sudo apt install ffmpeg`

`ffmpeg` ye opcional, pero ye necesario pa fusionar vídeu y audiu d'alta calidá
y pa estraer audiu MP3.

### Opción B: Windows .NET (ensin Python)

1. Descarga `video-downloader-1.0.0-win-x64.zip` dende la páxina de releases.
2. Fai clic derechu nel ZIP → **Estrayer too**.
3. Abre PowerShell na carpeta `win-x64` estrayida.
4. Executa:

   ```powershell
   .\VideoDownloader.exe doctor
   ```

El paquete yá inclúi `yt-dlp.exe`. Si falta, executa:

```powershell
.\VideoDownloader.exe doctor --install-ytdlp
```

---

## Lección 2 — Comprobar la instalación con `doctor`

`doctor` indica si la ferramienta atopa `yt-dlp`, si `ffmpeg` ta disponible y si
la carpeta de salida se pue escribir.

```bash
python3 src/python/video_downloader.py doctor
```

Salida d'exemplo:

```
video-downloader 1.0.0
Python:  3.12.4 (/usr/bin/python3)
yt-dlp:  2025.06.09
ffmpeg:  /usr/bin/ffmpeg
Output:  /home/tu-usuariu/video-downloader/downloads
Output directory: writable
```

Qué mirar:

- **yt-dlp: not found** → instálalu con `python3 -m pip install -U yt-dlp` o usa
  `doctor --install-ytdlp` na versión .NET.
- **ffmpeg: not found** → instala `ffmpeg` si necesites fusionar o MP3.
- **Output directory: NOT writable** → escueye otra carpeta con `-o`.

---

## Lección 3 — Buscar vídeos

El comandu `search` usa la búsqueda integrada de yt-dlp. Empieza con pocos
resultaos:

```bash
python3 src/python/video_downloader.py search "naturaleza creative commons" -n 5
```

Verás una tabla como esta:

```
Results for: naturaleza creative commons

  #  Title                                                      Duration  Uploader
----------------------------------------------------------------------------------------------------
  1  Un ríu tranquilo nel monte                                   3:12  Canal d'exemplo
  2  Creative Commons esplicáu                                   8:45  Profesor d'exemplo
  3  Imáxenes de naturaleza de dominiu públicu                   12:03  Archivu
```

Llee les columnes:

- **#** — l'índiz que vas usar pa descargar esi resultáu.
- **Title** — el títulu (los títulos llargos acúrtense con `…`).
- **Duration** — `m:ss` o `h:mm:ss`.
- **Uploader** — el canal o autor.

La búsqueda solo llista resultaos; nun descarga nada.

---

## Lección 4 — Descargar

### Descargar una URL

```bash
python3 src/python/video_downloader.py download "https://example.com/video"
```

Por defectu, los archivos van a `./downloads`.

### Descargar un resultáu de búsqueda

Usa l'índiz de la tabla:

```bash
python3 src/python/video_downloader.py search "naturaleza creative commons" --download 1
```

Descargar varios resultaos a la vez:

```bash
python3 src/python/video_downloader.py search "naturaleza creative commons" --download 1,3-4
```

Descargar tolos resultaos (con procuru):

```bash
python3 src/python/video_downloader.py search "naturaleza creative commons" -n 3 --all
```

### Escoyer la carpeta de salida

```bash
python3 src/python/video_downloader.py download "https://example.com/video" -o videos
```

La carpeta se crea si nun esiste.

---

## Lección 5 — Calidá, audiu y metadatos

### Llendar la calidá

```bash
python3 src/python/video_downloader.py download "URL" -q 720
python3 src/python/video_downloader.py download "URL" -q 1080
python3 src/python/video_downloader.py download "URL" -q best
```

`-q` ye una altura **máxima**. Si el vídeu nun tien 1080p, la ferramienta
escueye la meyor opción disponible per debaxo d'esi llímite.

### Estraer solo l'audiu

```bash
python3 src/python/video_downloader.py download "URL" --audio-only
```

Esto xenera un archivu MP3. Requier `ffmpeg`.

### Metadatos

Por defectu, los metadatos inxértense nel archivu si `ffmpeg` ta disponible.
Pa desactivalo:

```bash
python3 src/python/video_downloader.py download "URL" --no-embed
```

### Ver el comandu exactu de yt-dlp

```bash
python3 src/python/video_downloader.py download "URL" -v
```

Ye útil pa aprender y pa diagnosticar problemes.

---

## Lección 6 — Llistes de reproducción y archivos de descarga

### Llistes de reproducción

Delles URL apunten a una llista. Por defectu, la ferramienta descarga solo el
vídeu de la URL. Pa descargar la llista completa:

```bash
python3 src/python/video_downloader.py download "https://example.com/playlist" --playlist
```

### Evitar descargar dos veces el mesmu vídeu

Usa un archivu de descargues:

```bash
python3 src/python/video_downloader.py download \
  "https://example.com/playlist" --playlist \
  --archive archive.txt -o videos
```

L'archivu guarda los IDs de los vídeos descargaos. La próxima vez que executes el
mesmu comandu, esos vídeos omítense.

---

## Lección 7 — Metadatos y automatización

### Ver metadatos

```bash
python3 src/python/video_downloader.py info "URL"
```

Verás el títulu, ID, autor, duración, extractor, páxina web y una descripción
curtia.

### Salida pa programes

```bash
python3 src/python/video_downloader.py info "URL" --json > video.json
```

La salida JSON ye útil pa scripts. La opción `search --json` funciona igual.

### Simular una descarga

```bash
python3 src/python/video_downloader.py download "URL" --dry-run -v
```

`--dry-run` pide a yt-dlp que resuelva los formatos ensin escribir archivos. Ye
una forma segura de comprobar que una URL funciona.

### Exemplo de script

```bash
#!/usr/bin/env bash
set -euo pipefail

QUERY="naturaleza creative commons"
OUT="videos"

python3 src/python/video_downloader.py search "$QUERY" -n 5
python3 src/python/video_downloader.py search "$QUERY" --download 1,2 -o "$OUT"
```

---

## Lección 8 — Solución de problemes

| Problema | Causa probable | Solución |
|----------|----------------|----------|
| `yt-dlp was not found` | Nun ta instaláu o nun ta nel `PATH` | `python3 -m pip install -U yt-dlp` o define `YTDLP_PATH` |
| `ffmpeg: not found` | Falta ffmpeg | Instálalu; la fusión y el MP3 necesítenlu |
| `HTTP Error 403` | El sitiu refugó la petición | Revisa la URL, actualiza yt-dlp o usa cookies que tengas derechu a usar |
| `Sign in to confirm you're not a bot` | El sitiu pide sesión | Usa `--cookies cookies.txt` coles tos propies cookies, si los términos lo permiten |
| La descarga va mui lenta | Rede o llendación | Prueba `--limit-rate` o camuda de rede |
| `Output directory: NOT writable` | Permisos | Escueye una carpeta to con `-o` |
| La búsqueda nun devuelve nada | Consulta mui específica o rede | Prueba una consulta más curtia; revisa la conexón |
| La llista descarga solo un vídeu | Falta `--playlist` | Amiesta `--playlist` |
| L'archivu nun tien audiu | Streams separaos ensin fusionar | Instala ffmpeg; actualiza yt-dlp |

### Actualizar yt-dlp

Los sitios cambien con frecuencia. Caltién yt-dlp actualizáu:

```bash
python3 -m pip install -U yt-dlp
```

Na versión .NET:

```powershell
.\VideoDownloader.exe doctor --install-ytdlp
```

---

## Exercicios

1. Executa `doctor` y anota les versions de yt-dlp y ffmpeg.
2. Busca «animación de dominiu públicu» con 5 resultaos.
3. Descarga el primer resultáu a 720p nuna carpeta llamada `practica`.
4. Estrai l'audiu del mesmu vídeu.
5. Executa la mesma descarga dos veces con `--archive` y comprueba que la segunda
   omite el vídeu.
6. Usa `info --json` y alcuentra el campu `duration`.
7. Esplica coles tos pallabres por qué descargar un vídeu que nun ye to pue ser
   illegal.

---

## Glosariu

- **yt-dlp**: programa de códigu abiertu que resuelve y descarga medios de munchos
  sitios. Esti proyeutu envolver.
- **ffmpeg**: ferramienta multimedia pa fusionar vídeu y audiu, convertir
  formatos ya inxertar metadatos.
- **Selector de formatu**: espresión de yt-dlp qu'escueye qué streams descargar.
- **Llista de reproducción**: grupu de vídeos publicaos xuntos.
- **Archivu de descargues**: archivu de testu que rexistra los IDs descargaos.
- **Metadatos**: títulu, autor, duración y otra información inxertada.
- **Dry run**: simulación que nun escribe archivos de medios.
- **Espeyu (mirror)**: copia d'un repositoriu agospiada n'otru serviciu.

---

## Siguientes pasos

- Llee el [README](../README.ast.md) pa la referencia completa d'opciones.
- Llee la [documentación del espeyu](MIRROR.md) si caltién el repositoriu.
- Executa les pruebes de `tests/` y `scripts/` pa verificar la to instalación.
