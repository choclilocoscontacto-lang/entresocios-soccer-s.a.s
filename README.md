# Sistema de edición de video: Tella + FFmpeg + HyperFrames

## ★ Edición por proyectos (flujo principal)

Pídele a Claude *"nuevo video: NOMBRE"*. Se crea `proyectos\NOMBRE\` con estas carpetas:

| Carpeta | Qué pones tú |
|---|---|
| `clips\` | Tus clips (numéralos si el orden importa) |
| `voz\` | La voz en off |
| `musica\` | La canción de fondo |

Escribe **"listo"** y Claude se encarga del resto con la skill **edicion-video**: transcribe, corta, añade cifras, frases, escenas de papel con jugadores recortados, focos y marcadores, renderiza y revisa. El resultado queda en `proyectos\NOMBRE\salida\final.mp4`.

Comandos del motor ([editor.py](editor.py)): `nuevo`, `analizar`, `recortar`, `montar`, `render`.
El estilo y las correcciones aprendidas están en la skill (`%USERPROFILE%\.claude\skills\edicion-video`).

Cada proyecto es independiente: no hace falta borrar nada para empezar otro. Cuando un video ya esté publicado, puedes borrar su carpeta para liberar espacio.

---

## Flujo con Tella (intro + clip + outro)

```
 Tella (grabas)  ──►  FFmpeg (recorta y normaliza)  ──►  HyperFrames (intro, rótulo, outro animados)  ──►  FFmpeg (audio, música, formatos)
   entrada/            composicion/assets/principal.mp4        salida/compuesto_sin_audio.mp4             salida/final_*.mp4
```

| Herramienta | Qué hace en el sistema |
|---|---|
| **Tella** | Grabas pantalla + cámara y haces la edición básica. El script descarga el video con su API. |
| **FFmpeg** | Recorta, lo pasa a 1920×1080 a 30 fps y normaliza el volumen. Al final mezcla voz + música y exporta las versiones. |
| **HyperFrames** | Convierte un archivo HTML (con animaciones GSAP) en video: la intro, el rótulo con tu nombre y la pantalla final. |

## Estructura

```
sistema-video/
├── config.json        ← textos, colores y música (lo único que editas a diario)
├── plantilla.html     ← diseño de la composición HyperFrames
├── pipeline.py        ← el sistema (Python, sin librerías extra)
├── entrada/           ← videos descargados de Tella y tu música
├── composicion/       ← proyecto HyperFrames (se genera solo)
└── salida/            ← resultados finales
```

---

## Paso 1 — Instalar las herramientas (una sola vez)

Abre **PowerShell** y ejecuta:

```powershell
winget install Gyan.FFmpeg
```
```powershell
winget install OpenJS.NodeJS.LTS
```

Python ya lo tienes (3.11). **Cierra y vuelve a abrir PowerShell** y comprueba:

```powershell
ffmpeg -version
```
```powershell
node -v
```

`node -v` debe mostrar **v22 o superior** (HyperFrames lo exige). Luego verifica HyperFrames (la primera vez descarga el paquete y un Chrome interno):

```powershell
npx hyperframes doctor
```

## Paso 2 — Conectar Tella

1. Entra a <https://www.tella.tv/settings/api-keys> y crea una API key.
2. Guárdala como variable de entorno (así no queda escrita en ningún archivo):

```powershell
setx TELLA_API_KEY "pega_aqui_tu_clave"
```

3. Cierra y vuelve a abrir PowerShell. Prueba la conexión desde la carpeta `sistema-video`:

```powershell
python pipeline.py tella --listar
```

Verás tus últimos 20 videos con su **ID**.

> La API de Tella requiere un plan que la incluya y que seas creador/editor del video (o que la descarga esté habilitada).

## Paso 3 — Personalizar `config.json`

```json
"titulo": "Cómo hacer X en 5 minutos",
"subtitulo": "Episodio 1",
"nombre": "Tu Nombre",
"cargo": "Creador de contenido",
"llamado_accion": "¡Suscríbete!",
"color_principal": "#ff5a36",
"musica": "entrada/musica.mp3",
"volumen_musica": 0.12
```

Copia una canción libre de derechos a `entrada/musica.mp3` (o deja la ruta vacía para no usar música).

## Paso 4 — Editar un video (todo de una vez)

```powershell
python pipeline.py todo --id ID_DEL_VIDEO_EN_TELLA
```

O con un video que ya tengas en el PC, recortando inicio y fin:

```powershell
python pipeline.py todo --archivo entrada\mi_grabacion.mp4 --inicio 00:00:04 --fin 00:03:10
```

Resultado en `salida/`:

| Archivo | Uso |
|---|---|
| `final_16x9.mp4` | YouTube (1920×1080) |
| `final_9x16.mp4` | Reels / TikTok / Shorts (fondo desenfocado) |
| `final_web_720p.mp4` | Versión ligera para web o WhatsApp |
| `miniatura.jpg` | Fotograma base para la miniatura |

## Paso 5 — Ejecutar por partes (cuando quieras ajustar algo)

```powershell
python pipeline.py tella --id ID_DEL_VIDEO
python pipeline.py preparar entrada\tella_ID.mp4 --inicio 00:00:03
python pipeline.py componer
python pipeline.py final
```

Para **ver la composición en vivo** mientras cambias el diseño:

```powershell
cd composicion
npx hyperframes preview
```

Se abre un estudio en el navegador (http://localhost:3002). Edita `plantilla.html` y vuelve a correr `python pipeline.py componer`.

---

## Cómo funciona cada etapa

**1. Tella** – `POST /v1/videos/{id}/exports` pide una exportación 1080p/30 fps; el script consulta el estado cada 5 s y descarga el MP4 cuando está `completed`.

**2. FFmpeg (preparar)** – Recorta (`-ss`/`-to`), escala a 1920×1080 sin deformar, fija 30 fps y normaliza el audio a −14 LUFS (estándar de YouTube).

**3. HyperFrames (componer)** – Rellena `plantilla.html` con tus textos y la duración real del clip. Cada elemento tiene `data-start` / `data-duration` (en segundos) y las animaciones van en un timeline GSAP registrado en `window.__timelines`. Luego `npx hyperframes render` genera el video fotograma a fotograma.

**4. FFmpeg (final)** – El clip va silenciado en HyperFrames; aquí se recupera su voz, se retrasa lo que dura la intro y se mezcla con la música, que **baja sola cuando hablas** (*sidechain ducking*). Después crea las versiones vertical y web.

## Problemas comunes

| Error | Solución |
|---|---|
| `No se encontró 'ffmpeg'` / `'npx'` | Repite el Paso 1 y reabre PowerShell. |
| `Falta TELLA_API_KEY` | Repite el Paso 2 y reabre PowerShell. |
| `HTTP Error 401` | Clave de Tella incorrecta o revocada. |
| `HTTP Error 403` | No tienes permiso de descarga de ese video. |
| La música tapa la voz | Baja `volumen_musica` (por ejemplo 0.08). |
| HyperFrames falla al renderizar | `npx hyperframes doctor` y `cd composicion; npx hyperframes lint .` |
