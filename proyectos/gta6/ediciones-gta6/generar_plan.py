import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "plantillas"))
from plan_base import *
from collections import deque
from math import ceil
import json
TOTAL = iniciar(__file__, cola=1.5)

OF = {"max": 2.0, "credito": "Tráiler oficial · Rockstar Games"}
ON = {"credito": "GTA Online · Rockstar Games"}
G6 = {"credito": "GTA VI · Rockstar Games"}                                  # tráileres oficiales de Rockstar: tomas ≤2 s
L = lambda c, xs, ex=None: deque((c, x) if ex is None else (c, x, ex) for x in xs)
F = lambda a, b, s=2.5: [round(a + i * s, 2) for i in range(int((b - a) / s))]
# Descartados: 06/19 (gráficas de otros creadores), 08/12 (hechos por fans), 09 (mapa IA rotulado),
# 10 (rótulos de otro canal), 13 (memes).
T1 = L("01.mp4", F(6, 73), OF)                     # tráiler 1
PL = L("02.mp4", [4.5, 8.5, 18.5], OF)      # tráiler pre-load
EL = L("03.mp4", [7, 9], OF)                       # póster Jason y Lucía
LT = L("04.mp4", F(4, 74), OF)                     # tráiler de lanzamiento
FT = L("05.mp4", [10, 12.5, 14.5, 16.5, 19, 21.5, 25, 27, 35.5, 38, 40.5, 43], OF)  # tráiler PS5
JL = L("07.mp4", F(0.5, 29), OF)                   # escenas Jason y Lucía
CH = L("11.mp4", F(10, 480, 5), ON)                    # Grotti Cheetah GTA Online
LSC = L("14.mp4", F(70, 320, 4), ON)                   # Los Santos Customs
GAR = L("15.mp4", F(140, 170, 4) + F(330, 530, 5), ON)  # garajes llenos
ARM = L("16.mp4", [150, 155, 195, 200, 240, 245, 372, 377, 417, 422, 505], G6)  # armas
SAL = L("17.mp4", [5, 18, 43, 107, 119], G6)           # peluquería y ropa
PS = L("18.mp4", F(12, 60, 4))                     # tienda de PlayStation
NW = L("20.mp4", [205, 252, 298, 344, 436, 528], G6)   # arte oficial
APOYO = [CH, LSC, GAR]


def tomar(ini, fin, maxd, *montones):
    n, out, k = ceil((fin - ini) / maxd * 1.1) + 1, [], 0
    while len(out) < n and any(montones):
        m = montones[k % len(montones)]
        if m:
            out.append(m.popleft())
        k += 1
    if len(out) < n:
        out += tomar(ini, ini + (n - len(out)) * maxd / 1.1, maxd, *APOYO)
    return out


S = lambda ini, fin, maxd, *m: (ini, fin, maxd, tomar(ini, fin, maxd, *m))
X = lambda txt, dest=False: {"icono": "✕", "texto": txt, "destacar": dest}
OK = lambda txt, dest=False: {"icono": "✓", "texto": txt, "destacar": dest}
N = lambda n, txt, dest=False: {"icono": str(n), "texto": txt, "destacar": dest}

fijas = [
    (t("detalle", 24), 1.4, FR("el detalle que nadie cuenta", amarillo=["nadie"], transicion="zoom")),
    (t("trae", 33), 3.6, DATO([N(1, "Qué trae cada edición"), N(2, "Los 16 bonos de la Ultimate", True),
                               N(3, "Lo que te dan al reservar"), N(4, "Qué edición te conviene")], "En este video")),
    (t("Empecemos", 52), 1.3, FR("estándar · 79,99 US$", amarillo=["79,99"], transicion="flash")),
    (t("Ultimate", 82), 1.3, FR("ultimate · 99,99 US$", amarillo=["99,99"], transicion="flash")),
    (t("Rockstar", 100), 4.4, DATO([X("Historia más larga"), X("Mapa más grande"), X("Mejores gráficos")],
                                   "Lo que la Ultimate NO trae")),
    (t("trampa", 110), 1.2, FR("la trampa", rojo=["trampa"], transicion="sacudida")),
    (t("lista", 131), 1.3, FR("16 bonos", amarillo=["16"], transicion="zoom")),
    (t("vehículos", 143), 1.2, FR("1 · vehículos y garajes", amarillo=["1"], transicion="flash")),
    (t("segunda", 205), 1.2, FR("2 · armas y ropa", amarillo=["2"], transicion="flash")),
    (t("tercera", 242), 1.2, FR("3 · tiendas y lugares", amarillo=["3"], transicion="flash")),
    (t("últimos", 281), 1.2, FR("4 · los dos últimos", amarillo=["4"], transicion="flash")),
    (t("Mezcla", 298), 4.2, DATO([OK("Vehículos"), OK("Armas"), OK("Ropa"), OK("Clásicos para restaurar"),
                                  OK("Lugares nuevos")], "Los 16 bonos")),
    (t("detalle", 309), 1.4, FR("bonos para todos", amarillo=["todos"], transicion="zoom")),
    (t("paquete", 317), 5.0, DATO([OK("Vapid Stanier del 55 + garaje"), OK("Ropa y peinados extra"),
                                   OK("Diseño de arma exclusivo"), OK("Estándar y Ultimate", True)],
                                  "Paquete Vintage Vice City")),
    (t("cuidado", 334), 1.3, FR("se renueva sola", rojo=["sola"], transicion="sacudida")),
    (t("parte", 354), 1.5, FR("lo que más plata te ahorra", amarillo=["plata"], transicion="zoom")),
    (t("Puedes", 372), 5.2, DATO([N(1, "Compra la Estándar"), N(2, "Juega la historia"),
                                  N(3, "¿Quieres más? Compra la mejora", True)], "La jugada inteligente")),
    (t("tipo", 391), 1.4, FR("¿qué jugador eres?", amarillo=["jugador"], transicion="zoom")),
    (t("primero", 395), 1.2, FR("1 · el de la historia", amarillo=["1"], transicion="flash")),
    (t("segundo", 409), 1.2, FR("2 · el explorador", amarillo=["2"])),
    (t("tercero", 426), 1.2, FR("3 · el coleccionista", amarillo=["3"])),
    (t("cuarto", 444), 1.2, FR("4 · el de la pinta", amarillo=["4"])),
    (t("quinto", 456), 1.2, FR("5 · el que no sabe", amarillo=["5"])),
    (t("resumir", 483), 1.2, FR("en resumen", amarillo=["resumen"], transicion="flash")),
    (t("La", 484.5), 7.0, DATO([N("E", "Estándar · 79,99 US$ · juego completo"), N("U", "Ultimate · +20 US$ · 16 bonos", True),
                                    OK("Vintage Vice City · las dos"), OK("1 mes de GTA+ · se renueva"),
                                    OK("Mejora a Ultimate · después")], "Resumen")),
    (t("mejor", 510), 1.6, FR("no gastes en lo que no vas a usar", rojo=["no"], transicion="zoom")),
]

secciones = [
    S(0.0, 13.0, 1.3, T1, LT, JL, FT, PL),
    S(13.0, 31.0, 1.8, LT, GAR, T1, JL, CH),
    S(31.0, 46.0, 2.0, T1, FT, LT),
    S(46.0, 54.0, 2.0, PL, LT, EL, T1),
    S(54.0, 63.0, 2.4, PS, T1, PS, LT),
    S(63.0, 82.0, 2.2, T1, LT, JL, FT),
    S(82.0, 98.0, 2.2, PS, GAR, ARM, CH),
    S(98.0, 131.0, 2.4, LT, GAR, T1, PS),
    S(131.0, 146.0, 2.4, GAR, CH),
    S(146.0, 158.0, 2.4, CH, LT, CH, LSC),
    S(158.0, 175.0, 2.2, LT, T1, JL),
    S(175.0, 186.0, 2.4, GAR, LSC),
    S(186.0, 207.0, 2.4, GAR, LSC, CH),
    S(207.0, 229.0, 2.4, ARM, T1, LT),
    S(229.0, 244.0, 2.4, SAL, FT, CH, JL, LT),
    S(244.0, 253.0, 2.4, LSC, CH),
    S(253.0, 263.0, 2.4, SAL, LT),
    S(263.0, 283.0, 2.4, T1, LT, SAL, JL),
    S(283.0, 296.0, 2.4, LSC, GAR, LT),
    S(296.0, 309.0, 2.4, T1, GAR, ARM),
    S(309.0, 334.0, 2.4, PS, LT, GAR, CH),
    S(334.0, 353.0, 2.4, PS, NW, LSC, T1, CH),
    S(353.0, 390.0, 2.4, NW, PS, LT, T1),
    S(390.0, 409.0, 2.4, JL, LT, T1),
    S(409.0, 427.0, 2.4, T1, CH, LT, FT, CH),
    S(427.0, 445.0, 2.4, GAR, LSC, CH),
    S(445.0, 457.0, 2.4, SAL, JL, LT),
    S(457.0, 484.0, 2.4, PS, LT, T1, NW),
    S(484.0, 509.0, 2.4, T1, LT),
    S(509.0, TOTAL, 2.4, JL, CH, LT, GAR, T1, PL),
]

capas = [
    TITULO("¿80 O 100?", 0.3, 1.8),
    CI("79,99 US$", "79", 7, 1.6, "arriba-izq", mayus=True),
    CI("+20 US$", "20", 9, 1.5, "arriba-der", mayus=True, tema="verde"),
    SU("bonos que crees exclusivos", "bonos", 14, 1.8, "abajo-izq"),
    SU("no desde el primer minuto", "primer", 21, 1.6, "abajo", rojo=["no"]),
    SU("ni un dólar extra", "dólar", 27, 1.6, "abajo-der", amarillo=["dólar"]),
    SU("no todos jugamos igual", "todos", 42, 1.6, "arriba"),
    SU("suscríbete y activa la campanita", "suscríbete", 45, 2.5, "abajo", amarillo=["suscríbete"]),
    CI("79,99 US$", "79", 55, 1.6, "arriba-der", mayus=True),
    SU("tienda de PlayStation de EE. UU.", "PlayStation", 57, 1.8, "abajo-izq"),
    SU("no es una demo", "demo", 64, 1.4, "abajo", rojo=["no"]),
    SU("el juego completo", "completo", 69, 1.5, "arriba-izq", amarillo=["completo"]),
    SU("Jason y Lucía", "Jason", 71, 1.5, "abajo-der"),
    SU("vehículos · armas · ropa", "vehículos", 90, 2.2, "abajo"),
    SU("no todo desde el inicio", "desbloqueado", 114, 1.6, "abajo-izq", rojo=["no"]),
    SU("ligado a tu progreso", "progreso", 118, 1.6, "arriba-der", amarillo=["progreso"]),
    SU("eso no va a pasar", "pasar", 126, 1.4, "abajo", rojo=["no"]),
    SU("objetos · colecciones · lugares", "objetos", 136, 2.0, "abajo"),
    CI("Grotti Cheetah '95", "Grotichita", 146, 2.0, "arriba-izq"),
    SU("vuelve de GTA Online", "Online", 151, 1.6, "abajo-der"),
    CI("Dinka Enduro + kayak Kraken", "moto", 158, 2.2, "arriba-der"),
    SU("pantanos y ríos", "pantanos", 164, 1.6, "abajo-izq"),
    CI("Shitzu Squalo", "Shitzu", 170, 1.8, "arriba-izq"),
    CI("Vapid Dominator '67 + garaje", "Boogie", 175, 2.2, "arriba-der"),
    SU("casillero de armas", "casillero", 180, 1.6, "abajo-izq"),
    SU("colección de carros clásicos", "colección", 186, 2.0, "abajo", amarillo=["clásicos"]),
    SU("encontrar y restaurar", "restaurarlos", 194, 1.6, "arriba-der"),
    CI("Hawk & Little Morgan", "Hawk", 207, 2.0, "arriba-izq"),
    SU("estilo, no daño", "estilo", 225, 1.6, "abajo", rojo=["daño"]),
    CI("Vice City Styles + Good Time Gear", "Vice", 230, 2.4, "arriba-der"),
    CI("Right Up Customs", "Right", 244, 1.6, "arriba-izq"),
    CI("One-Eyed Willie's", "One", 248, 1.6, "arriba-der"),
    CI("Salón de Sarah", "salón", 253, 1.6, "abajo-izq"),
    CI("Stock 305", "stock", 258, 1.4, "arriba-izq"),
    CONT(50, "50", 263, 1.8, "arriba-der", prefijo="+", etiqueta="tatuajes"),
    SU("¿exclusivo o no?", "exclusivo", 275, 1.6, "abajo"),
    CI("Vapid Ganado retro", "versión", 284, 1.8, "arriba-izq"),
    CI("Compuesto PTT Youngan", "compuesto", 288, 1.8, "arriba-der"),
    SU("¿cuánto vas a usar?", "Cuánto", 307, 1.6, "abajo", amarillo=["usar"]),
    CI("1 MES DE GTA+", "mes", 332, 1.6, "arriba-der", mayus=True),
    SU("cancélala a tiempo", "cancélala", 340, 1.6, "abajo-izq", rojo=["cancélala"]),
    SU("revisa la tienda de tu país", "revisa", 348, 1.8, "abajo"),
    SU("PlayStation y Microsoft", "PlayStation", 364, 1.8, "abajo-izq"),
    SU("sin haber jugado ni una hora", "hora", 371, 1.5, "arriba-der"),
    SU("el precio cambia por región", "precio", 383, 1.8, "abajo"),
    SU("Estándar sin dudarlo", "Para", 403, 1.8, "abajo", amarillo=["Estándar"]),
    SU("el mapa es el mismo", "mapa", 419, 1.6, "abajo-izq"),
    SU("Ultimate sí vale la pena", "Ultimate", 434, 1.8, "abajo", amarillo=["Ultimate"]),
    SU("Ultimate también", "Ultimate", 450, 1.6, "abajo-der", amarillo=["Ultimate"]),
    SU("compra la Estándar", "Comprá", 463, 1.6, "abajo", amarillo=["Estándar"]),
    SU("ni gráficos ni mapa más grande", "gráficos", 475, 1.8, "abajo", rojo=["ni"]),
    SU("¿Estándar o Ultimate?", "Cuál", 515, 2.0, "arriba", amarillo=["Ultimate"]),
    SU("dale like y suscríbete", "like", 520, 2.0, "abajo", amarillo=["suscríbete"]),
]

# Música synthwave libre (Kevin MacLeod, CC BY 4.0): 0-160 Neon Laser Horizon, 160-287 Voxel Revolution.
musica = [
    tramo(0, 14, 85, 0.20, 0.16, fi=0.2),
    tramo(13, 55, 0, 0.10),
    tramo(54, 131, 42, 0.09),
    tramo(130, 211, 160, 0.09),
    tramo(210, 276, 119, 0.08, fo=2.0),
    tramo(309, 354, 236, 0.10, fi=2.0),
    tramo(353, 391, 85, 0.13, 0.16),
    tramo(390, 484, 180, 0.09, fo=2.0),
    tramo(509, TOTAL, 100, 0.11, 0.18, fi=1.5, fo=1.5),
]

# Estilo GTA (virales de Nik Solo): cortes limpios sin flashes, tarjetas que entran suaves,
# textos centrados blancos con la palabra clave en rosa, pocos efectos de sonido.
for f in fijas:
    f[2].pop("transicion", None)
for k, c in enumerate([c for c in capas if c["tipo"] == "subtitulo"]):
    c["pos"] = "centro" if k % 3 != 2 else "abajo-izq"
guardar(fijas, secciones, capas, musica, gancho=13.0, risers=[("Sí", 359)], sobrio=True, extra={"estilo": "gta"})

shorts = [
    {"inicio": t("La", 82), "fin": 128.82, "resaltar": ["NO", "TRAMPA"]},
    {"inicio": t("Y", 309), "fin": 353.48, "resaltar": ["TODOS", "GRATIS"]},
    {"inicio": t("Y", 353), "fin": 389.26, "resaltar": ["SÍ", "DESPUÉS"]},
    {"inicio": t("Y", 186), "fin": 228.36, "resaltar": ["CLÁSICOS", "DAÑO"]},
    {"inicio": t("El", 426), "fin": 461.34, "resaltar": ["ULTIMATE", "ESTÁNDAR"]},
]
(Path(__file__).parent / "shorts.json").write_text(json.dumps(shorts, ensure_ascii=False, indent=1), encoding="utf-8")
