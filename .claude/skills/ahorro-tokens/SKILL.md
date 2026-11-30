---
name: ahorro-tokens
description: Siempre activa. Gastar la menor cantidad de tokens/créditos posible en cualquier tarea (videos, shorts, YouTube Studio, Chrome). Úsala en toda tarea.
---

# Ahorro de tokens (ley de oro)

- **No informar avances** ("van 3 de 5", "estoy haciendo X"). Trabajar en silencio.
- Al terminar: solo "Listo, ya lo hice." Si algo falla: decir qué falló y nada más.
- Respuestas de 1–3 líneas. Sin tablas ni resúmenes salvo que se pidan.
- Agrupar todo: un `browser_batch` para todos los videos, un comando para todo.
- Sin capturas de pantalla; comprobar con JS. Si hace falta una, `scale` 0.3–0.4.
- Preferir API/scripts (`subir.py`) al navegador.
- No releer archivos ya conocidos ni repetir comprobaciones.
- Renders y procesos largos en segundo plano, sin consultar el avance.
- **Nunca estancarse:** si algo falla o cuesta encontrarlo (clip, imagen, archivo dañado, error), como mucho 1 reintento rápido; si no, sustitúyelo por gráfica, texto, foto u otra toma y sigue. Siempre la vía más rápida.

## Shorts en YouTube (rutina fija)
El usuario sube los shorts (nombre `shortN`). Claude:
1. Título + programación cada 45 min: `python subir.py titulos ALIAS NOMBRE --desde N` (`--inicio "AAAA-MM-DD 07:00"` para empezar a una hora fija). Las franjas que el usuario diga con copyright no van en shorts.
2. Video relacionado (solo en Studio por Chrome). FutMagicTV = `?authuser=2`. Coordenadas (marco de captura 1568×772):
   - JS: `scrollIntoView({block:'center'})` sobre la hoja con texto "Video relacionado".
   - Clic (885,412) abre el selector; esperar 3 s.
   - Clic en la tarjeta del video largo; con la cuadrícula sin filtrar, la de "heredero" estaba en (761,371). Si es otro video, calcula su posición con JS: rect × 1568/innerWidth.
   - Comprobar con JS que `body.innerText` incluye el título del largo.
   - Guardar en (1031,81). Comprobar que `#save` tiene `aria-disabled` = "true".
