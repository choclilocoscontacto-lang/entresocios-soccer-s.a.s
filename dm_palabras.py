"""Palabras de reels "Comenta X" -> link por DM (sistema propio en instagram-dm/).

  python dm_palabras.py nueva PALABRA "LINK" [--reel ID_DEL_REEL] [--mensaje "..."]
  python dm_palabras.py borrar PALABRA
  python dm_palabras.py lista
  python dm_palabras.py probar "comentario de prueba"
  python dm_palabras.py subir          (publica los cambios en Cloudflare)

`nueva` y `borrar` publican solas. Los errores de ortografía los resuelve el
servidor (fubol, fútbol, FUTBOOL, "quiero futbol"...), no hace falta listarlos.
"""
import json, subprocess, sys
from pathlib import Path

DIR = Path(__file__).with_name("instagram-dm")
REG = DIR / "palabras.json"


def cargar():
    return json.loads(REG.read_text(encoding="utf-8")) if REG.exists() else {}


def guardar(reg):
    REG.write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8")


def subir():
    subprocess.run("npx wrangler deploy", cwd=DIR, shell=True, check=True)


def opcion(a, n):
    return a[a.index(n) + 1] if n in a else None


def main(a):
    if not a:
        return print(__doc__)
    reg = cargar()
    if a[0] == "nueva":
        d = {"link": a[2]}
        if opcion(a, "--reel"):
            d["reel"] = opcion(a, "--reel")
        if opcion(a, "--mensaje"):
            d["mensaje"] = opcion(a, "--mensaje")
        reg[a[1].lower()] = d
        guardar(reg)
        subir()
    elif a[0] == "borrar":
        reg.pop(a[1].lower(), None)
        guardar(reg)
        subir()
    elif a[0] == "lista":
        for p, d in reg.items():
            print(f"{p}\t{d['link']}\t{d.get('reel', '')}")
    elif a[0] == "probar":
        js = ("import {buscar} from './src/coincidir.js';"
              f"console.log(buscar({json.dumps(a[1])}, {json.dumps(list(reg))}) ?? 'sin coincidencia')")
        subprocess.run(["node", "--input-type=module", "-e", js], cwd=DIR)
    elif a[0] == "subir":
        subir()


if __name__ == "__main__":
    main(sys.argv[1:])
