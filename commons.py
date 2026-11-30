"""Busca en Wikimedia Commons y descarga candidatas: python commons.py PROYECTO "clave|búsqueda" ...
Guarda recortes/_cand/<clave>_<n>.jpg (3 por búsqueda) y una hoja de contacto recortes/_cand/hoja.jpg."""
import json, subprocess, sys, time, urllib.parse, urllib.request
from pathlib import Path

UA = {"User-Agent": "sistema-video/1.0 (choclilocos)"}
proy = Path(__file__).parent / "proyectos" / sys.argv[1] / "recortes"
cand = proy / "_cand"
cand.mkdir(parents=True, exist_ok=True)


def get(url):
    for k in range(4):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40).read()
        except Exception as e:
            if "429" in str(e):
                time.sleep(8 * (k + 1))
            else:
                raise
    raise SystemExit("429 persistente")


creditos = []
for arg in sys.argv[2:]:
    clave, q = arg.split("|", 1)
    url = ("https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6&gsrlimit=6"
           "&prop=imageinfo&iiprop=url|extmetadata&iiurlwidth=1400&gsrsearch=" + urllib.parse.quote(q + " filetype:bitmap"))
    pages = sorted(json.loads(get(url)).get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 99))
    n = 0
    for p in pages:
        ii = p["imageinfo"][0]
        if not ii.get("thumburl", "").split("?")[0].lower().endswith((".jpg", ".jpeg", ".png")):
            continue
        n += 1
        (cand / f"{clave}_{n}.jpg").write_bytes(get(ii["thumburl"]))
        meta = ii.get("extmetadata", {})
        lic = meta.get("LicenseShortName", {}).get("value", "?")
        autor = meta.get("Artist", {}).get("value", "?")
        creditos.append(f"{clave}_{n}: {p['title']} · {lic} · {autor} · {ii['descriptionurl']}")
        time.sleep(2)
        if n == 3:
            break
    print(clave, n)
(cand / "creditos.txt").write_text("\n".join(creditos), encoding="utf-8")
fotos = sorted(cand.glob("*_?.jpg"))
lista = cand / "lista.txt"
lista.write_text("".join(f"file '{f.as_posix()}'\n" for f in fotos), encoding="utf-8")
vf = "scale=360:300:force_original_aspect_ratio=decrease,pad=360:300:(ow-iw)/2:0:black"
print("orden:", " ".join(f.stem for f in fotos))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lista),
                "-vf", vf + f",tile=6x{(len(fotos) + 5) // 6}", "-frames:v", "1", str(cand / "hoja.jpg")])
print("hoja:", cand / "hoja.jpg")
