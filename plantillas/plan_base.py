"""Motor común de los generar_plan.py: el proyecto solo escribe los DATOS (tarjetas, tomas, capas, música).

Uso en proyectos/CANAL/NOMBRE/generar_plan.py:

    import sys; from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "plantillas"))
    from plan_base import *
    TOTAL = iniciar(__file__, cola=1.5)
    A = "clip1.mp4"
    fijas = [(t("pregunta", 60), 1.6, FR("la pregunta no es esa", rojo=["no"], transicion="flash")), ...]
    secciones = [(0.0, 9.8, 1.4, [(A, 0.5), (A, 16.0)]), ..., (500.0, TOTAL, 2.8, [...])]
    capas = [TITULO("la idea", 0.2, 1.8), SU("texto", "palabra", 10, 1.6, "abajo-izq"), CI("84%", "84", 20), ...]
    musica = [tramo(0, 23, 270, 0.24, 0.16, fi=0.2), ...]
    guardar(fijas, secciones, capas, musica, gancho=9.8,
            golpes=[("expulsado", 18, "glitch")], risers=[("Rodri", 160)])

Modelo completo: proyectos/futbol/vinicius/generar_plan.py (versión anterior, con todo escrito a mano).
"""
import json
import unicodedata
from pathlib import Path

P = None
PAL = []
DUR = {}
TOTAL = 0.0


def iniciar(archivo, cola=1.5):
    """Carga voz.json y clips.json del proyecto y devuelve la duración total."""
    global P, PAL, DUR, TOTAL
    P = Path(archivo).resolve().parent
    voz = json.loads((P / "trabajo" / "voz.json").read_text(encoding="utf-8"))
    PAL = [w for s in voz["segmentos"] for w in s["palabras"]]
    DUR = {c["clip"]: c["duracion"] for c in json.loads((P / "trabajo" / "clips.json").read_text(encoding="utf-8"))}
    TOTAL = round(voz["duracion"] + cola, 2)
    return TOTAL


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if c.isalnum() and unicodedata.category(c) != "Mn")


def t(palabra, despues=0.0):
    """Inicio de la primera palabra que empieza por `palabra` a partir del segundo `despues`."""
    n = norm(palabra)
    for margen in (0, 6, 15):
        for w in PAL:
            if w["i"] >= despues - margen and norm(w["p"]).startswith(n):
                if w["i"] - despues > 8:  # casi siempre es otra palabra ("Gala"→"Galácticos", "3-1"→"31")
                    print(f"AVISO t('{palabra}', {despues}) cae en {w['i']:.1f} ('{w['p']}'): revisa")
                return round(w["i"], 2)
    raise SystemExit(f"No encuentro '{palabra}' después de {despues}")


# ------------------------------------------------------------------ atajos de escenas y capas
FR = lambda texto, rojo=(), amarillo=(), **x: {"tipo": "frase", "texto": texto, "rojo": list(rojo), "amarillo": list(amarillo), **x}
FOTO = lambda img, nombre, detalle="", **x: {"tipo": "foto", "img": img, "nombre": nombre, "detalle": detalle, **x}
IMG = lambda img, **x: {"tipo": "imagen", "img": img, **x}
J = lambda img, nombre="", etiqueta="": {"img": img, "nombre": nombre, "etiqueta": etiqueta}
PAPEL = lambda titulo, jug, **x: {"tipo": "papel", "titulo": titulo, "jugadores": jug, **x}
DATO = lambda items, titulo="", **x: {"tipo": "dato", "items": items, "titulo": titulo, **x}  # items: [{"icono"|"img", "texto", "destacar"}]
DOC = lambda medio, titulo, cita, resaltar="", **x: {"tipo": "documento", "medio": medio, "titulo": titulo, "cita": cita, "resaltar": resaltar, **x}
MAPA = lambda img, etiqueta="", pines=(), zx=0.5, zy=0.5, z1=1.25, **x: {"tipo": "mapa", "img": img, "etiqueta": etiqueta, "pines": list(pines), "zx": zx, "zy": zy, "z1": z1, **x}
CAM = lambda num, nombre="", pie="", **x: {"tipo": "camiseta", "numero": num, "nombre": nombre, "pie": pie, **x}

CI = lambda texto, palabra, desde, dur=1.5, pos="centro", **x: {"tipo": "cifra", "texto": texto, "inicio": t(palabra, desde), "dur": dur, "pos": pos, **x}
SU = lambda texto, palabra, desde, dur=1.5, pos="abajo", **x: {"tipo": "subtitulo", "texto": texto, "inicio": t(palabra, desde), "dur": dur, "pos": pos, **x}
TITULO = lambda texto, inicio, dur, **x: {"tipo": "titulo", "texto": texto, "inicio": inicio, "dur": dur, **x}
CONT = lambda valor, palabra, desde, dur=1.8, pos="arriba-der", **x: {"tipo": "contador", "valor": valor, "inicio": t(palabra, desde), "dur": dur, "pos": pos, **x}
LINEA = lambda hitos, palabra, desde, dur=3.0, pos="abajo", **x: {"tipo": "linea_tiempo", "hitos": hitos, "inicio": t(palabra, desde), "dur": dur, "pos": pos, **x}
BARRAS = lambda titulo, items, palabra, desde, dur=4.0, pos="izq", **x: {"tipo": "barras", "titulo": titulo, "items": items, "inicio": t(palabra, desde), "dur": dur, "pos": pos, **x}
# Estilo neon, GTA (extra={"estilo": "neon"}): [entre corchetes] = degradado rosa-lila
TX = lambda texto, palabra, desde, dur=1.8, pos="abajo", **x: {"tipo": "texto", "texto": texto, "inicio": t(palabra, desde), "dur": dur, "pos": pos, **x}
PIL = lambda items, palabra, desde, dur=4.0, pos="izq", **x: {"tipo": "pildoras", "items": items, "inicio": t(palabra, desde), "dur": dur, "pos": pos, **x}  # items: [("1", "texto")], tiempos=[s absolutos]
MINI = lambda img, lugar, palabra, desde, dur=3.0, **x: {"tipo": "minimapa", "img": img, "lugar": lugar, "inicio": t(palabra, desde), "dur": dur, **x}
DECI = lambda titulo, items, palabra, desde, dur=4.0, **x: {"tipo": "decision", "titulo": titulo, "items": items, "inicio": t(palabra, desde), "dur": dur, **x}
MAPAN = lambda img, lugar, x=.5, y=.5, pie="", **k: {"tipo": "mapa_neon", "img": img, "lugar": lugar, "x": x, "y": y, "pie": pie, **k}
COMP = lambda titulo, items, fondo, **k: {"tipo": "comparar", "titulo": titulo, "items": items, "fondo": fondo, **k}  # items: [{"img","texto","foco"}]
RESULT = lambda titulo, items, fondo, **k: {"tipo": "resultados", "titulo": titulo, "items": items, "fondo": fondo, **k}  # items: [{"texto","detalle","valor","gana"}]
# Estilo Glooby (GTA 6)
TJ = lambda items, titulo="", zona="", **x: {"tipo": "tarjetas", "items": items, "titulo": titulo, "zona": zona, **x}  # items: [{"img", "eti", "ratio"}]
ETQ = lambda texto, x_, y_, px, py, palabra, desde, dur=2.0, **x: {"tipo": "etiqueta", "texto": texto, "x": x_, "y": y_, "px": px, "py": py, "inicio": t(palabra, desde), "dur": dur, **x}
INS = lambda img, eti, palabra, desde, dur=2.5, pos="der", **x: {"tipo": "inserto", "img": img, "eti": eti, "inicio": t(palabra, desde), "dur": dur, "pos": pos, **x}
ROT = lambda texto, sub, fecha, palabra, desde, dur=2.5, **x: {"tipo": "rotulo", "texto": texto, "sub": sub, "fecha": fecha, "inicio": t(palabra, desde), "dur": dur, **x}
CAP = lambda texto, ini, fin: {"tipo": "capitulo", "texto": texto, "inicio": ini, "fin": fin}  # barra de capítulo sobre las tomas de [ini, fin)
MARCA = lambda texto, x_, y_, palabra, desde, dur=1.5, **x: {"tipo": "marcador", "texto": texto, "x": x_, "y": y_, "inicio": t(palabra, desde), "dur": dur, **x}


def tramo(i, f, desde, v0, v1=None, fi=1.0, fo=1.0):
    """Tramo de música: [i, f) de la línea de tiempo suena desde el segundo `desde` de la canción."""
    return {"inicio": i, "dur": round(f - i, 2), "desde": desde, "volumen": v0,
            "volumen_fin": v0 if v1 is None else v1, "fade_in": fi, "fade_out": fo}


# ------------------------------------------------------------------ armado
BLOQUEANTES = ("frase", "papel", "camiseta", "foto", "imagen", "dato", "documento", "mapa", "tarjetas", "lamina",
               "mapa_neon", "comparar", "resultados")
MAX_TOMA = 3.0  # copyright: ninguna toma de clip dura más de 3 s


def _escenas(fijas, secciones):
    fijas = sorted(fijas, key=lambda x: x[0])
    escenas, uso = [], {id(s[3]): 0 for s in secciones}

    def rellenar(ini, fin):
        while fin - ini > 0.05:
            sec = next((s for s in secciones if s[0] <= ini + 0.01 < s[1]), secciones[-1])
            s_fin, maxd, tomas = sec[1], sec[2], sec[3]
            k = uso[id(tomas)]
            uso[id(tomas)] += 1
            clip, desde, *ex = tomas[k % len(tomas)]  # (clip, desde[, {"encuadre": 1.34, "zoom": 1.1, "max": 2.0}])
            ex = dict(ex[0]) if ex else {}
            tope_toma = ex.pop("max", MAX_TOMA)  # "max": 2.0 en clips de canales oficiales (copyright)
            tope = min(fin, s_fin) if s_fin > ini + 0.3 else fin
            d = min(maxd, MAX_TOMA, tope_toma, tope - ini)
            if tope - (ini + d) < 0.6:  # no dejar una toma de menos de 0,6 s
                d = tope - ini if tope - ini <= tope_toma else (tope - ini) / 2
            if fin - (ini + d) < 0.3:  # ni un resto diminuto antes de la siguiente tarjeta
                d = fin - ini if fin - ini <= tope_toma else (fin - ini) / 2
            desde = min(desde + (k // len(tomas)) * 1.2, DUR[clip] - d - 0.1)  # en la 2.ª vuelta, otro tramo
            escenas.append({"tipo": "clip", "src": clip, "desde": round(desde, 2), "inicio": round(ini, 3), "dur": round(d, 3), **ex})
            ini += d

    cur = 0.0
    for ini, dur, esc in fijas:
        if ini > cur + 0.3:
            rellenar(cur, ini)
        elif ini > cur and escenas:  # hueco diminuto entre tarjetas: estira la anterior
            escenas[-1]["dur"] = round(escenas[-1]["dur"] + ini - cur, 3)
            cur = ini
        e = dict(esc)
        e["inicio"], e["dur"] = round(max(ini, cur), 3), round(dur - max(0, cur - ini), 3)
        escenas.append(e)
        cur = e["inicio"] + e["dur"]
    rellenar(cur, TOTAL)
    return escenas


def _transiciones(escenas, secciones, gancho, sobrio=False):
    if sobrio:  # estilo documental (Micro): cortes limpios, sin flashes automáticos
        return
    for e in escenas:  # gancho: transición en casi cada corte
        if e["inicio"] < gancho and e["tipo"] == "clip":
            e.setdefault("transicion", ["zoom", "flash", "sacudida", "flash"][int(e["inicio"] / 1.4) % 4])
            e.setdefault("zoom", 1.1)
    for s in secciones[1:]:  # una transición en cada cambio de sección
        for e in escenas:
            if abs(e["inicio"] - s[0]) < 0.05 and e["tipo"] == "clip":
                e.setdefault("transicion", "flash")


def _capas(capas, escenas):
    capas = sorted(capas, key=lambda c: c["inicio"])
    bloq = [e for e in escenas if e["tipo"] in BLOQUEANTES]
    for k, c in enumerate(capas):  # recorta las que se pisan o caen sobre una tarjeta
        fin = c["inicio"] + c["dur"]
        if k + 1 < len(capas):
            fin = min(fin, capas[k + 1]["inicio"] - 0.05)
        fin = min([fin] + [e["inicio"] - 0.02 for e in bloq if e["inicio"] > c["inicio"]])
        c["dur"] = round(max(0.6, fin - c["inicio"]), 2)
    dentro = lambda x: any(e["inicio"] - 0.01 <= x < e["inicio"] + e["dur"] for e in bloq)
    quitados = [c.get("texto", c["tipo"]) for c in capas if dentro(c["inicio"])]
    return [c for c in capas if not dentro(c["inicio"])], quitados


# Sonido por contexto: cada capa puede llevar "sonido" (whoosh, impacto, pop, tic, riser, glitch,
# dinero, latido, silbato, camara, boom) o "sonido": None para callarla. Sin "sonido": tema verde -> dinero,
# titular -> camara, post/barras -> pop, contador -> tic, titulo -> impacto.
def _sonidos(escenas, capas, golpes, risers):
    s = []
    for e in escenas:
        if "sonido" in e:
            if e["sonido"]:
                s.append({"tipo": e["sonido"], "inicio": e["inicio"], "volumen": e.get("vol_sonido", 0.45)})
            continue
        tr = e.get("transicion")
        if tr in ("flash", "zoom"):
            s.append({"tipo": "whoosh", "inicio": round(max(0, e["inicio"] - 0.25), 2), "volumen": 0.4})
        elif tr == "sacudida":
            s.append({"tipo": "impacto", "inicio": e["inicio"], "volumen": 0.5})
    defecto = {"titulo": "impacto", "titular": "camara", "post": "pop", "barras": "pop", "contador": "tic"}
    for c in capas:
        tipo = c.pop("sonido") if "sonido" in c else ("dinero" if c.get("tema") == "verde" else defecto.get(c["tipo"]))
        if tipo:
            s.append({"tipo": tipo, "inicio": c["inicio"], "volumen": 0.5})
        if c["tipo"] == "linea_tiempo":
            s += [{"tipo": "tic", "inicio": round(c["inicio"] + 0.3 + 0.25 * h, 2), "volumen": 0.35, "serie": 1} for h in range(len(c["hitos"]))]
    s += [{"tipo": tipo, "inicio": t(p, d), "volumen": 0.5} for p, d, tipo in golpes]
    s += [{"tipo": "riser", "inicio": round(max(0, t(p, d) - 2.0), 2), "volumen": 0.3} for p, d in risers]
    s.sort(key=lambda x: x["inicio"])
    out = []
    for x in s:
        # nunca dos efectos a menos de 0,35 s, ni el mismo efecto repetido a menos de 4 s (salvo series de tics)
        if out and x["inicio"] - out[-1]["inicio"] < 0.35 and x["tipo"] != "riser" and not x.get("serie"):
            continue
        sep = 12 if x["tipo"] == "whoosh" else 4  # el whoosh cansa: como mucho uno cada 12 s
        if not x.get("serie") and any(y["tipo"] == x["tipo"] and x["inicio"] - y["inicio"] < sep for y in out[-8:]):
            continue
        x.pop("serie", None)
        out.append(x)
    return out


def guardar(fijas, secciones, capas, musica, gancho=10.0, golpes=(), risers=(), ducking=3, extra=None, sobrio=False):
    """Arma escenas contiguas, transiciones, capas sin solapes y efectos, y escribe plan.json."""
    escenas = _escenas(fijas, secciones)
    _transiciones(escenas, secciones, gancho, sobrio)
    caps = [c for c in capas if c["tipo"] == "capitulo"]
    capas, quitados = _capas([c for c in capas if c["tipo"] != "capitulo"], escenas)
    for c in caps:  # la barra de capítulo solo va sobre las tomas de clip, rellenándose según el avance del capítulo
        ini, fin, tramos = c["inicio"], c["fin"], []
        for e in escenas:
            a, b = max(ini, e["inicio"]), min(fin, e["inicio"] + e["dur"])
            if b - a < 0.05:
                continue
            if e["tipo"] == "clip" and tramos and abs(tramos[-1][1] - a) < 0.01:
                tramos[-1][1] = b
            elif e["tipo"] == "clip":
                tramos.append([a, b])
        for a, b in tramos:
            if b - a >= 1.0:
                capas.append({"tipo": "capitulo", "texto": c["texto"], "inicio": round(a, 3), "dur": round(b - a, 3),
                              "p0": round((a - ini) / (fin - ini), 3), "p1": round((b - ini) / (fin - ini), 3)})
    sonidos = _sonidos(escenas, capas, golpes, risers)
    usos = {}  # aviso: tramos de clip usados más de 2 veces (cansa al espectador)
    for e in escenas:
        if e["tipo"] == "clip":
            usos.setdefault((e["src"], int(e["desde"] // 2)), []).append(e["inicio"])
    for (src, b), v in usos.items():
        if len(v) > 2:
            print(f"AVISO repetido x{len(v)}: {src[:30]} ~{b * 2}s en {v}")
    plan = {"duracion": TOTAL, "ducking": ducking, "escenas": escenas, "capas": capas, "musica": musica, "sonidos": sonidos, **(extra or {})}
    (P / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(escenas)} escenas · {len(capas)} capas · {len(sonidos)} efectos · {TOTAL} s")
    if quitados:
        print("Quitados (caían sobre una tarjeta):", quitados)
    return plan
