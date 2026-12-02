# Video Downloader — Guía didáctica

Esta guía te enseña a usar **Video Downloader** paso a paso. Está pensada para
principiantes: no necesitas saber Python ni .NET para usar la herramienta, solo
abrir una terminal y escribir comandos.

> **Úsala de forma responsable.** Descarga solo contenido propio o para el que
> tengas permiso de descarga. Respeta los derechos de autor y los términos de
> servicio de cada sitio. Consulta la sección «Uso legal y ético».

---

## Qué vas a aprender

1. A instalar la herramienta y sus dependencias.
2. A comprobar que todo funciona con `doctor`.
3. A buscar vídeos y leer la tabla de resultados.
4. A descargar un vídeo, varios o una lista de reproducción.
5. A elegir calidad, extraer audio e incrustar metadatos.
6. A evitar descargar dos veces el mismo vídeo.
7. A diagnosticar y corregir los errores más habituales.

---

## Antes de empezar

Necesitas:

- Un ordenador con Windows, Linux o macOS.
- Una terminal (PowerShell en Windows, Terminal en Linux/macOS).
- Conexión a internet.
- Permiso para descargar el contenido que vas a usar.

### Uso legal y ético

Esta herramienta es un envoltorio sobre `yt-dlp`. No te concede derechos sobre
ningún vídeo. Antes de descargar, pregúntate:

- ¿El vídeo es mío o el autor me ha dado permiso?
- ¿Es de dominio público o tiene una licencia que permita la descarga?
- ¿Los términos de servicio del sitio permiten descargarlo?
- ¿Voy a redistribuirlo? Si es así, ¿tengo los derechos necesarios?

Si alguna respuesta es «no» o «no lo sé», no descargues el vídeo. Los autores de
esta herramienta no apoyan la infracción de derechos de autor ni la elusión de
medidas tecnológicas de protección.

---

## Lección 1 — Instalación

### Opción A: Python (Windows, Linux, macOS)

1. Instala Python 3.10 o superior desde <https://www.python.org/downloads/>.
   En Windows, marca **«Add Python to PATH»** durante la instalación.
2. Abre una terminal y comprueba la versión:

   ```bash
   python3 --version
   ```

   En Windows el comando puede ser `python --version`.

3. Clona el repositorio e instala la dependencia:

   ```bash
   git clone https://github.com/BENDER35/video-downloader.git
   cd video-downloader
   python3 -m pip install -r src/python/requirements.txt
   ```

4. (Recomendado) Instala `ffmpeg`:
   - Windows: `winget install Gyan.FFmpeg`
   - macOS: `brew install ffmpeg`
   - Debian/Ubuntu: `sudo apt install ffmpeg`

`ffmpeg` es opcional, pero es necesario para fusionar vídeo y audio de alta
calidad y para extraer audio MP3.

### Opción B: Windows .NET (sin Python)

1. Descarga `video-downloader-1.0.0-win-x64.zip` desde la página de releases.
2. Haz clic derecho en el ZIP → **Extraer todo**.
3. Abre PowerShell en la carpeta `win-x64` extraída.
4. Ejecuta:

   ```powershell
   .\VideoDownloader.exe doctor
   ```

El paquete ya incluye `yt-dlp.exe`. Si falta, ejecuta:

```powershell
.\VideoDownloader.exe doctor --install-ytdlp
```

---

## Lección 2 — Comprobar la instalación con `doctor`

`doctor` indica si la herramienta encuentra `yt-dlp`, si `ffmpeg` está
disponible y si la carpeta de salida se puede escribir.

```bash
python3 src/python/video_downloader.py doctor
```

Salida de ejemplo:

```
video-downloader 1.0.0
Python:  3.12.4 (/usr/bin/python3)
yt-dlp:  2025.06.09
ffmpeg:  /usr/bin/ffmpeg
Output:  /home/tu-usuario/video-downloader/downloads
Output directory: writable
```

Qué mirar:

- **yt-dlp: not found** → instálalo con `python3 -m pip install -U yt-dlp` o usa
  `doctor --install-ytdlp` en la versión .NET.
- **ffmpeg: not found** → instala `ffmpeg` si necesitas fusionar o MP3.
- **Output directory: NOT writable** → elige otra carpeta con `-o`.

---

## Lección 3 — Buscar vídeos

El comando `search` usa la búsqueda integrada de yt-dlp. Empieza con pocos
resultados:

```bash
python3 src/python/video_downloader.py search "naturaleza creative commons" -n 5
```

Verás una tabla como esta:

```
Results for: naturaleza creative commons

  #  Title                                                      Duration  Uploader
----------------------------------------------------------------------------------------------------
  1  Un río tranquilo en el bosque                                 3:12  Canal de ejemplo
  2  Creative Commons explicado                                   8:45  Profesor de ejemplo
  3  Imágenes de naturaleza de dominio público                   12:03  Archivo
```

Lee las columnas:

- **#** — el índice que usarás para descargar ese resultado.
- **Title** — el título (los títulos largos se acortan con `…`).
- **Duration** — `m:ss` o `h:mm:ss`.
- **Uploader** — el canal o autor.

La búsqueda solo lista resultados; no descarga nada.

---

## Lección 4 — Descargar

### Descargar una URL

```bash
python3 src/python/video_downloader.py download "https://example.com/video"
```

Por defecto, los archivos van a `./downloads`.

### Descargar un resultado de búsqueda

Usa el índice de la tabla:

```bash
python3 src/python/video_downloader.py search "naturaleza creative commons" --download 1
```

Descargar varios resultados a la vez:

```bash
python3 src/python/video_downloader.py search "naturaleza creative commons" --download 1,3-4
```

Descargar todos los resultados (con cuidado):

```bash
python3 src/python/video_downloader.py search "naturaleza creative commons" -n 3 --all
```

### Elegir la carpeta de salida

```bash
python3 src/python/video_downloader.py download "https://example.com/video" -o videos
```

La carpeta se crea si no existe.

---

## Lección 5 — Calidad, audio y metadatos

### Limitar la calidad

```bash
python3 src/python/video_downloader.py download "URL" -q 720
python3 src/python/video_downloader.py download "URL" -q 1080
python3 src/python/video_downloader.py download "URL" -q best
```

`-q` es una altura **máxima**. Si el vídeo no tiene 1080p, la herramienta elige
la mejor opción disponible por debajo de ese límite.

### Extraer solo el audio

```bash
python3 src/python/video_downloader.py download "URL" --audio-only
```

Esto genera un archivo MP3. Requiere `ffmpeg`.

### Metadatos

Por defecto, los metadatos se incrustan en el archivo si `ffmpeg` está
disponible. Para desactivarlo:

```bash
python3 src/python/video_downloader.py download "URL" --no-embed
```

### Ver el comando exacto de yt-dlp

```bash
python3 src/python/video_downloader.py download "URL" -v
```

Es útil para aprender y para diagnosticar problemas.

---

## Lección 6 — Listas de reproducción y archivos de descarga

### Listas de reproducción

Algunas URL apuntan a una lista. Por defecto, la herramienta descarga solo el
vídeo de la URL. Para descargar la lista completa:

```bash
python3 src/python/video_downloader.py download "https://example.com/playlist" --playlist
```

### Evitar descargar dos veces el mismo vídeo

Usa un archivo de descargas:

```bash
python3 src/python/video_downloader.py download \
  "https://example.com/playlist" --playlist \
  --archive archive.txt -o videos
```

El archivo guarda los IDs de los vídeos descargados. La próxima vez que ejecutes
el mismo comando, esos vídeos se omiten.

---

## Lección 7 — Metadatos y automatización

### Ver metadatos

```bash
python3 src/python/video_downloader.py info "URL"
```

Verás el título, ID, autor, duración, extractor, página web y una descripción
corta.

### Salida para programas

```bash
python3 src/python/video_downloader.py info "URL" --json > video.json
```

La salida JSON es útil para scripts. La opción `search --json` funciona igual.

### Simular una descarga

```bash
python3 src/python/video_downloader.py download "URL" --dry-run -v
```

`--dry-run` pide a yt-dlp que resuelva los formatos sin escribir archivos. Es una
forma segura de comprobar que una URL funciona.

### Ejemplo de script

```bash
#!/usr/bin/env bash
set -euo pipefail

QUERY="naturaleza creative commons"
OUT="videos"

python3 src/python/video_downloader.py search "$QUERY" -n 5
python3 src/python/video_downloader.py search "$QUERY" --download 1,2 -o "$OUT"
```

---

## Lección 8 — Solución de problemas

| Problema | Causa probable | Solución |
|----------|----------------|----------|
| `yt-dlp was not found` | No instalado o no está en `PATH` | `python3 -m pip install -U yt-dlp` o define `YTDLP_PATH` |
| `ffmpeg: not found` | Falta ffmpeg | Instálalo; la fusión y el MP3 lo necesitan |
| `HTTP Error 403` | El sitio rechazó la petición | Revisa la URL, actualiza yt-dlp o usa cookies que tengas derecho a usar |
| `Sign in to confirm you're not a bot` | El sitio pide sesión | Usa `--cookies cookies.txt` con tus propias cookies, si los términos lo permiten |
| La descarga va muy lenta | Red o limitación | Prueba `--limit-rate` o cambia de red |
| `Output directory: NOT writable` | Permisos | Elige una carpeta tuya con `-o` |
| La búsqueda no devuelve nada | Consulta muy específica o red | Prueba una consulta más corta; revisa la conexión |
| La lista descarga solo un vídeo | Falta `--playlist` | Añade `--playlist` |
| El archivo no tiene audio | Streams separados sin fusionar | Instala ffmpeg; actualiza yt-dlp |

### Actualizar yt-dlp

Los sitios cambian con frecuencia. Mantén yt-dlp actualizado:

```bash
python3 -m pip install -U yt-dlp
```

En la versión .NET:

```powershell
.\VideoDownloader.exe doctor --install-ytdlp
```

---

## Ejercicios

1. Ejecuta `doctor` y anota las versiones de yt-dlp y ffmpeg.
2. Busca «animación de dominio público» con 5 resultados.
3. Descarga el primer resultado a 720p en una carpeta llamada `practica`.
4. Extrae el audio del mismo vídeo.
5. Ejecuta la misma descarga dos veces con `--archive` y comprueba que la
   segunda omite el vídeo.
6. Usa `info --json` y localiza el campo `duration`.
7. Explica con tus palabras por qué descargar un vídeo que no es tuyo puede ser
   ilegal.

---

## Glosario

- **yt-dlp**: programa de código abierto que resuelve y descarga medios de
  muchos sitios. Este proyecto lo envuelve.
- **ffmpeg**: herramienta multimedia para fusionar vídeo y audio, convertir
  formatos e incrustar metadatos.
- **Selector de formato**: expresión de yt-dlp que elige qué streams descargar.
- **Lista de reproducción**: grupo de vídeos publicados juntos.
- **Archivo de descargas**: archivo de texto que registra los IDs descargados.
- **Metadatos**: título, autor, duración y otra información incrustada.
- **Dry run**: simulación que no escribe archivos de medios.
- **Espejo (mirror)**: copia de un repositorio alojada en otro servicio.

---

## Siguientes pasos

- Lee el [README](../README.es.md) para la referencia completa de opciones.
- Lee la [documentación del espejo](MIRROR.md) si mantienes el repositorio.
- Ejecuta las pruebas de `tests/` y `scripts/` para verificar tu instalación.
