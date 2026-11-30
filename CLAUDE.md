# Sistema de video — instrucciones rápidas

**Prioridad n.º 1: gastar la menor cantidad de créditos posible, manteniendo la buena calidad.**
Carga siempre la skill **ahorro-tokens**: sin avisos de progreso; al final solo "Listo, ya lo hice" o qué falló.


**LEY DE ORO: cero reclamos de copyright en todos los canales.** Orden de material: gráficas propias > dominio público/CC (Wikimedia, NASA, archive.org) > stock gratis (Pexels, Pixabay) > clips de YouTube al final. Clips de terceros: tomas ≤3 s (películas, TV, anuncios y canales oficiales ≤2 s), nunca el mismo tramo dos veces, nunca su audio, varias fuentes alternadas bajo nuestra narración. Música solo libre de derechos. Búsquedas de descargar.py con "stock footage", "public domain", "archive".

Todo el método está en la skill **edicion-video** (cárgala para editar). No releas `editor.py` ni la plantilla salvo para cambiar el motor.

## Velocidad y créditos
- `generar_plan.py` de cada proyecto: usa `plantillas/plan_base.py` (motor común: `t()`, atajos FR/FOTO/PAPEL/SU/CI/CONT/LINEA/BARRAS, relleno de tomas, transiciones, capas sin solapes, efectos). El proyecto solo escribe los datos (ver docstring del archivo).
- Proyectos separados por canal: `proyectos/futbol/` y `proyectos/economia/` (canal inglés, plantilla `plantillas/economia_geopolitica.md`). NOMBRE en los comandos = `futbol/xxx` o `economia/xxx`.
- Comandos: `python editor.py nuevo|analizar|recortar|montar|render|mezclar NOMBRE` · clips: `python descargar.py NOMBRE "búsqueda" ...` (lo corre Claude solo, en segundo plano, con búsquedas sacadas del guion).
- Renders largos en segundo plano (`run_in_background`), sin consultar el avance.
- Una sola hoja de revisión final; nunca dos renders por algo comprobable antes.
- Respuestas cortas. Todo lo pedido en una sola entrega.
- Subir a YouTube: `python subir.py proyecto ALIAS NOMBRE` (varios canales en `canales/`, ver docstring). Necesita `salida/youtube.json` con titulo/descripcion/tags (lo escribe Claude); miniatura del usuario en `miniaturas/NOMBRE.jpg/png`; programar con `--programar "AAAA-MM-DD HH:MM"`. Sube privado por defecto; publicar/programar solo con confirmación del usuario.
- Cuenta de motivación (reels animados por código, español): plantilla `plantillas/motivacion_reels.md`, proyectos en `proyectos/motivacion/` ("15 ideas" → `ideas/AAAA-MM-DD.md`; estado de series en `series/*.json`).
- Canal GTA 6 (Noches de Vice City): carga la skill **gta-videos** (estilo `neon`, ref. BreeZe). Proyectos en `proyectos/gta6/`; plan: copia `plantillas/ejemplo_gta.py`; modelo: `proyectos/gta6/skunk-ape/`.
