# Reels "Comenta la palabra" → link por DM

## Carpetas
- `proyectos/reels/referencias/` — reels de referencia del usuario (estilo a copiar). Al llegar:
  Claude los analiza UNA vez y escribe abajo la sección "Estilo" (ritmo, subtítulos, fuente,
  colores, gancho, duración, cierre). Después no se vuelven a ver.
- `proyectos/reels/NOMBRE/` — uno por video de YouTube:
  - `fuente.txt` — link de YouTube + link a entregar por DM + cuenta de IG.
  - `fuente.mp4`, `transcripcion.json` — descarga (yt-dlp) y texto con tiempos (faster-whisper).
  - `reels.json` — tramos elegidos: [{"inicio", "fin", "gancho", "palabra"}].
  - `salida/reel1..N.mp4` — 9:16 listos para publicar.

Objetivo: los reels son un puente a YouTube. El link del DM es, por defecto, el video largo
de YouTube del que sale el reel.

## Flujo por video
1. Preguntar la cuenta de IG (única pregunta).
2. Descargar y transcribir el video de YouTube.
3. Elegir los mejores momentos autónomos (gancho en los 2 primeros segundos, 30–60 s).
4. Montar cada reel en el estilo de las referencias. Cierre SIEMPRE:
   voz/texto grande "Comenta «PALABRA» y te lo envío al DM".
   PALABRA: 1 palabra corta, ligada al reel, sin tildes si se puede.
5. Registrar: `python dm_palabras.py nueva PALABRA "LINK"` (publica sola en Cloudflare).
6. Hoja de revisión a 1 fps antes de entregar.

## Copyright (ley de oro)
Videos propios del usuario: libres. Videos de terceros: solo con permiso del dueño, o como
comentario/reacción con nuestra voz encima (tomas cortas, nunca su audio largo).

## DM automático (instagram-dm/)
Worker de Cloudflare + API oficial de Instagram. Comentario con la palabra (acepta errores:
fubol, fútbol, FUTBOOL, "fut bol", "quiero futbol") → DM con el link + respuesta pública
"¡Te lo envié al DM! 📩". Palabras en `instagram-dm/palabras.json`.
- `python dm_palabras.py nueva|borrar|lista|probar|subir`
- `--reel ID` ata la palabra a un reel; `--mensaje "..."` cambia el texto del DM.

## Estilo
Ref: @adolfoloratv (2 reels en referencias/, analizados 2026-12-04). NO son cortes del largo:
son un guion nuevo narrado (voz en off) + gráficas animadas propias → cero copyright.
- 9:16, 50–70 s, ~150 palabras. Una escena por frase (cambio cada 2–3 s).
- Fondo oscuro con foco/viñeta (verde, ámbar o azul según tema), luz cenital tipo escenario.
- Personajes: foto recortada en marco polaroid (borde crema, sombra) o figura ilustrada al centro.
  Objetos que cuentan la frase: celular con llamada/perdidas, contrato con sello, monedas,
  máscaras, micrófono, reloj de arena, planetas, etiqueta "$", sello rojo "NO SE VENDE".
- Subtítulo pequeño arriba (blanco, Montserrat), 2–4 palabras; palabra clave en negrita y
  algunas en caja azul resaltada. Rótulos grandes en MAYÚSCULAS (blanco + acento verde/amarillo;
  tachado rojo para "ya no es X"; sellos rojos inclinados para fechas/negaciones).
- Guion: gancho 1ª frase (lista "Si vas a ver X sin saber estas 5 cosas…" o curiosidad
  "X lleva años… y casi nadie se ha dado cuenta") → puntos rápidos → bucle abierto que NO se
  resuelve ("y lo que admitió… lo cambia todo") → "Hice un video de N minutos… Comenta «PALABRA»
  y te lo mando por DM" (+ "suscríbete").
- Cierre (últimos ~5 s): miniatura del video largo en tarjeta YouTube (canal + "N MIN"/fecha) y
  debajo "COMENTA «PALABRA»" grande blanco con la palabra en color + flecha; botón Suscribirse con clic.

## Motor (rápido, ~20 s de render por reel)
`python reels.py hacer reels/NOMBRE` con `proyectos/reels/NOMBRE/guion.json` (modelo: `proyectos/reels/muestra/`).
Voz IA gratis edge-tts `es-MX-JorgeNeural` +8 % (grave, parecida a la del largo; OmniVoice se queda sin memoria).
Fondos `foco_rojo|foco_ambar|foco_verde|foco_azul`; tarjetas nuevas `imagen` (polaroid con foto real, `src`) y `sello`; `"subs": "arriba"`.
Cada escena debe tener algo en pantalla desde el inicio (`"t": 0.1`), nunca fondo vacío.
Más tarjetas: `jugador` (recorte PNG grande con halo, entra de lado; recortar con rembg modelo `u2net_human_seg` y NUMBA_CACHE_DIR en scratchpad, el normal se queda sin memoria) y `tabla` (filas [pos, nombre, pts, escudo, destacada], zona roja, fila destacada late). Modelo dinámico: `proyectos/reels/muestra2/`. 2–3 elementos por escena, que entren con las palabras.

## Adaptación fútbol (pedida por el usuario 2026-12-04) — MISMA estructura exacta de las referencias
- Personajes 2D planos (no fotos recortadas): `personajes: [{"id": "futbolista", "kit": "mun", "numero": "8", "cara": "serio|triste|shock|feliz|normal", "pelo": "corto|rapado|largo|calvo|canoso", "silueta": true}]`
  y `{"id": "entrenador", ...}`. Kits en `plantillas/reels_futbol.py` (KITS: mun, mci, liv, new, bre, lee, ars, che, bar, rma; añadir más ahí).
- Fondos de fútbol en vez de teatro: `estadio` (verde), `estadio_rojo`, `estadio_ambar` (gradas, focos, cancha), `cesped` (para pasado/historia).
- Escudos y logos COMPLETOS sin recortar: `{"tipo": "imagen", "marco": false, "src": "escudos/x.png"}`. Fotos solo si salen bien y completas (polaroid).
- Estructura (no cambiar): gancho de lista "Si crees que X…, mira estas 5 cosas" → "Primero… Segundo… Tercero… Cuarto… Y quinto…" (un dato por escena) →
  bucle abierto sin resolver → "Pero esto es apenas la superficie" → "Hice un video de N minutos… Comenta PALABRA y te lo mando por DM. Y suscríbete…".
- Cierre: tarjeta `cierre` (miniatura real del largo `i.ytimg.com/vi/ID/maxresdefault.jpg`, "N MIN", canal, COMENTA «PALABRA» latiendo, flecha, Suscribirse con clic).
- Modelo completo: `proyectos/reels/united-descenso/guion.json` (48 s, 12 escenas, render ~1 min).
- Subtítulos: SIEMPRE con la ortografía y puntuación del guion (reels.py `puntuar` las copia del texto; escribir el `texto` de cada escena impecable: tildes, comas, puntos, ¿?, ¡!).
  Karaoke: palabras en gris y cada una se pone BLANCA cuando la voz la dice.
- Cierre: logo del canal (avatar redondo) junto al nombre bajo la miniatura: `"logo": "logos/futmagictv.jpg"` (bajar el avatar del canal con og:image si falta).
