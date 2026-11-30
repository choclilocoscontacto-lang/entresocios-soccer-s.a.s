"""Descarga videos de YouTube (720p, mp4, sin audio) a proyectos/NOMBRE/clips/.

  python descargar.py NOMBRE "https://youtu.be/..." "Real Madrid 2014 Champions final"

Cada argumento puede ser un link o unas palabras de búsqueda (baja el primer resultado de menos de 10 min).
Los archivos quedan numerados en el orden en que los escribes: 01_..., 02_...
"""
import subprocess, sys
from pathlib import Path

if len(sys.argv) < 3:
    sys.exit(__doc__)

carpeta = Path(__file__).parent / "proyectos" / sys.argv[1] / "clips"
if not carpeta.parent.exists():
    sys.exit(f"No existe el proyecto '{sys.argv[1]}'. Créalo con: python editor.py nuevo {sys.argv[1]}")
carpeta.mkdir(exist_ok=True)
inicio = len(list(carpeta.glob("*.mp4"))) + 1

for i, q in enumerate(sys.argv[2:], inicio):
    link = q.startswith("http")
    # en búsquedas: de los 12 primeros resultados, baja el primero que dure menos de 10 min (el clip exacto)
    fuente = q if link else f"ytsearch12:{q}"
    filtro = [] if link else ["--match-filter", "duration<600", "--max-downloads", "1"]
    print(f"\n[{i:02d}] {q}")
    subprocess.run([
        sys.executable, "-m", "yt_dlp", fuente, *filtro,
        "-f", "bv*[height<=720][ext=mp4]/bv*[height<=720]",  # solo imagen: los clips no llevan su sonido
        "--remux-video", "mp4", "--js-runtimes", "node", "--remote-components", "ejs:github",
        "--retries", "5", "--fragment-retries", "5",
        "-N", "8", "--no-playlist",
        "-o", str(carpeta / f"{i:02d}_%(title).60B.%(ext)s"),
    ])
print(f"\nListo. Clips en: {carpeta}")
