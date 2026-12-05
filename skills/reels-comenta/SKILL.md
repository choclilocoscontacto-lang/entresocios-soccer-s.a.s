---
name: reels-comenta
description: Reels/shorts verticales "Comenta la palabra y te lo envío al DM" que hacen puente a un video largo de YouTube (estilo @adolfoloratv adaptado al fútbol, personajes 2D, estadio, tabla, cierre con miniatura). Úsala SIEMPRE que el usuario mande un video de YouTube para sacar reels/shorts, pida "reels con comenta", "palabra para el DM", o hable de la automatización de DM de Instagram.
---
# Reels "Comenta la palabra"
Todo el método está en `Documents\sistema-video\plantillas\reels_comenta.md` (léelo entero antes de empezar; no releas reels.py).
Rápido: 5 reels por video largo, ~45-55 s cada uno, misma estructura exacta (gancho de lista → 5 puntos → bucle abierto → "apenas la superficie" → CTA Comenta PALABRA → cierre con miniatura).
1. Guion del largo: `proyectos/<canal>/<nombre>/guion.txt` si existe; si no, subtítulos de YouTube.
2. `proyectos/reels/<nombre>[-N]/guion.json` copiando el modelo `proyectos/reels/united-descenso/`.
3. `python reels.py hacer reels/<nombre>` (voz es-MX-JorgeNeural +8 %), hoja 1/2 fps, corregir solapes, entregar.
4. Registrar la palabra: `python dm_palabras.py nueva PALABRA "LINK_DEL_LARGO"`.
Subtítulos con puntuación del guion y palabra en blanco al decirla; logo del canal en el cierre. Sin avisos de progreso; tabla de liga solo con datos reales (si no se conocen, filas "· · ·").
