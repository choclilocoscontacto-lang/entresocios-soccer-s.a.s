import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "plantillas"))
from plan_base import *
from collections import deque
from math import ceil
import json, plan_base
TOTAL = iniciar(__file__, cola=1.5)

P = lambda w, d: t(w, d - 1.5)
F = lambda a, b, s=2.5: [round(a + i * s, 2) for i in range(int((b - a) / s))]
L = lambda c, xs, ex=None: deque((c, x, dict(ex or {})) for x in xs)
P25 = {"max": 2.5}
OF = {"max": 2.0}
E15 = {"max": 2.5, "encuadre": 1.15}

VINI = deque(x for par in zip(L("01.mp4", F(3, 49, 2.5), P25), L("02.mp4", F(3, 22, 2.5) + F(31, 39, 2.5) + F(47, 59, 2.5), P25)) for x in par)
VDOR = L("02.mp4", [24, 26.5, 28.5, 40, 42.5, 44.5], P25)        # Dortmund / Wembley
SUB = L("03.mp4", F(3, 53, 2.5), P25)                              # cambio con Xabi
C04 = L("04.mp4", F(12, 178, 3), OF)                               # 0-4 Bernabéu
C05 = L("05.mp4", F(12, 245, 3), OF)                               # 5-2 Supercopa
C06 = L("06.mp4", F(12, 245, 3), OF)                               # 3-2 Copa
C07 = L("07.mp4", F(12, 210, 3), OF)                               # 4-3 Montjuïc
C08 = L("08.mp4", F(12, 245, 3), OF)                               # 3-2 Supercopa 2026
MBA = L("09.mp4", F(4, 178, 2.5), P25)
YAM = L("10.mp4", F(4, 184, 2.5), P25)
RAP = L("11.mp4", F(4, 176, 2.5), P25)
LIV = deque([("12.mp4", x, OF) for x in (4.5, 6.5, 8.5, 10.5)] + [("13.mp4", x, {"max": 2.0, "encuadre": 1.2}) for x in (1, 3, 5, 7, 11, 14, 16)])
FLA = L("14.mp4", F(20, 250, 4) + F(256, 510, 4), E15)
ROD = L("15.mp4", F(60, 476, 4), OF)
BRA = L("17.mp4", F(5, 125, 2.5), OF)
XAB = L("18.mp4", F(25, 114, 3), OF)
DAN = L("19.mp4", F(8, 250, 3), P25)
MES = L("20.mp4", [0.5, 2.6, 4.7, 6.8, 8.9, 11], OF)
ANG = L("21.mp4", F(20, 300, 3), P25)
PED = L("22.mp4", F(4, 132, 2.5), P25)
TODO = [VINI, ANG, DAN, YAM, RAP, PED, MBA, FLA]
GL = deque(x for par in zip(L("19.mp4", F(9.4, 250, 3), P25), L("21.mp4", F(21.4, 300, 3), P25), L("01.mp4", F(4.2, 49, 2.5), P25)) for x in par)


def tomar(ini, fin, maxd, *montones):
    n, out, k = ceil((fin - ini) / maxd * 1.1) + 1, [], 0
    while len(out) < n and any(montones):
        m = montones[k % len(montones)]
        if m:
            out.append(m.popleft())
        k += 1
    if len(out) < n:
        out += tomar(ini, ini + (n - len(out)) * maxd / 1.1, maxd, *[m for m in TODO if m])
    return out


S = lambda ini, fin, maxd, *m: (ini, fin, maxd, tomar(ini, fin, maxd, *m))
CTA0, CTA = 33.95, 9.25

fijas = [
    (CTA0, CTA, {"tipo": "clip", "src": "cta.mp4", "desde": 0.0, "zoom": False}),
    (P("entender", 46), 1.4, FR("PRIMERO, LA ALTURA", amarillo=["ALTURA"], transicion="flash")),
    (P("Flamengo", 52), 2.0, FOTO("f_vini_fla.jpg", "Vinícius Júnior", "Flamengo · llegó a Madrid en 2018")),
    (P("Ancelotti", 70), 2.0, FOTO("f_ancelotti.jpg", "Carlo Ancelotti", "el técnico de su explosión")),
    (P("Aquí", 90), 1.4, FR("AQUÍ EMPIEZA EL PROBLEMA", rojo=["PROBLEMA"], transicion="flash")),
    (P("clarísimo", 125), 1.6, FR("ALGO CLARÍSIMO", amarillo=["CLARÍSIMO"])),
    (P("primer", 155), 1.3, FR("PRIMER GOLPE", rojo=["GOLPE"], transicion="sacudida")),
    (P("premio", 171), 1.5, FR("EL PREMIO NO ES PARA ÉL", rojo=["NO"], transicion="sacudida")),
    (P("gana", 185.3), 1.5, FR("SI NO GANA EL NUESTRO, NO VAMOS", rojo=["NO"])),
    (P("segundo", 219.7), 1.3, FR("SEGUNDO GOLPE", rojo=["GOLPE"], transicion="sacudida")),
    (P("Mbappé", 221.3), 2.0, FOTO("f_mbappe.jpg", "Kylian Mbappé", "fichado en el verano de 2024")),
    (P("tercer", 278.2), 1.3, FR("TERCER GOLPE", rojo=["GOLPE"], transicion="sacudida")),
    (P("Hansi", 285), 1.8, FOTO("f_flick.jpg", "Hansi Flick", "el Barça 2024-25")),
    (P("clave", 333), 1.4, FR("AHÍ ESTÁ LA CLAVE", amarillo=["CLAVE"], transicion="flash")),
    (P("dinero", 364), 1.4, FR("EL CAPÍTULO DEL DINERO", verde=["DINERO"], transicion="zoom")),
    (P("Alonso", 401), 2.0, FOTO("f_xabi.jpg", "Xabi Alonso", "nuevo entrenador · 2025")),
    (P("estallido", 425.5), 1.3, FR("EL ESTALLIDO", rojo=["ESTALLIDO"], transicion="sacudida")),
    (P("hecho", 469), 1.4, FR("YA ES UN HECHO", rojo=["HECHO"], transicion="flash")),
    (P("casa", 551), 1.3, FR("VINO DE SU PROPIA CASA", rojo=["CASA"], transicion="sacudida")),
    (P("poética", 581.5), 1.4, FR("JUSTICIA POÉTICA", amarillo=["POÉTICA"], transicion="zoom")),
    (P("Carlo", 626), 2.0, FOTO("f_ancelotti_br.jpg", "Carlo Ancelotti", "seleccionador de Brasil")),
    (P("común", 647.5), 1.4, FR("¿QUÉ TIENEN EN COMÚN?", amarillo=["COMÚN"], transicion="flash")),
    (P("leyenda", 693), 1.6, FR("LEYENDA VS JUGADOR DE ÉPOCA", amarillo=["LEYENDA"])),
    (P("acabó", 716.5), 1.2, FR("SE ACABÓ", rojo=["ACABÓ"], transicion="sacudida")),
    (P("resulta", 745.4), 1.6, FR("EL FUTURO TENÍA OTRA CAMISETA", amarillo=["CAMISETA"], transicion="zoom")),
    (P("lección", 765), 1.4, FR("UNA LECCIÓN", amarillo=["LECCIÓN"])),
]

secciones = [
    S(0.0, 12.0, 1.2, VINI, DAN, ANG),
    S(12.0, 19.6, 1.4, ANG, SUB),
    S(19.6, 28.1, 1.6, VINI, ANG),
    S(28.1, CTA0, 1.6, C04, C08),
    S(CTA0 + CTA, 49.4, 2.4, VINI),
    S(49.4, 62.6, 2.4, FLA),
    S(62.6, 72.5, 2.4, VINI, FLA),
    S(72.5, 77.4, 2.4, VINI),
    S(77.4, 81.5, 2.0, LIV),
    S(81.5, 84.7, 2.0, VDOR),
    S(84.7, 121.7, 2.4, DAN, ANG, VINI),
    S(121.7, 153.9, 2.5, VINI),
    S(153.9, 171.1, 2.4, VINI, ROD),
    S(171.1, 202.7, 2.4, ROD, ANG),
    S(202.7, 219.7, 2.4, ANG, VINI),
    S(219.7, 278.2, 2.4, MBA, DAN, MBA, ANG),
    S(278.2, 293.4, 2.2, YAM, PED, RAP, C07),
    S(293.4, 299.5, 2.0, C04),
    S(299.5, 302.7, 2.0, C05),
    S(302.7, 306.5, 2.0, C06),
    S(306.5, 311.6, 2.0, C07),
    S(311.6, 334.4, 2.2, ANG, C05, C06, ANG, C04),
    S(334.4, 362.2, 2.4, YAM, RAP, ANG),
    S(362.2, 396.7, 2.4, VINI, DAN),
    S(396.7, 425.2, 2.4, XAB, ANG),
    S(425.2, 467.3, 2.4, SUB, ANG),
    S(467.3, 497.9, 2.4, ANG, VINI),
    S(497.9, 512.8, 2.2, C08),
    S(512.8, 546.3, 2.4, XAB, ANG),
    S(546.3, 574.2, 2.4, ANG, VINI),
    S(574.2, 604.7, 2.4, C08, YAM, ANG, PED, C04),
    S(604.7, 646.2, 2.4, BRA, RAP),
    S(646.2, 675.7, 2.4, ANG, VINI, MBA),
    S(675.7, 691.3, 2.2, MES, ANG),
    S(691.3, 704.6, 2.4, VINI, DAN),
    S(704.6, 734.3, 2.4, VINI, DAN),
    S(734.3, 763.2, 2.4, YAM, PED, RAP),
    S(763.2, TOTAL, 2.5, VINI, ANG, YAM),
]

capas = [
    TITULO("LA CAÍDA DE VINÍCIUS", 0.3, 1.6),
    SU("el Balón de Oro", "balón", 8, 1.6, "abajo-der", amarillo=["Oro"]),
    SU("pitos en su propio estadio", "pitos", 12, 1.6, "abajo-izq", color="rojo"),
    SU("el rey de la provocación", "rey", 19.6, 1.8, "abajo-der", amarillo=["rey"]),
    SU("nadie en Madrid quiere admitirlo", "admitir", 25, 1.6, "abajo-izq", color="rojo"),
    CI("2018 · 18 AÑOS", "2018", 49, 1.6, "arriba-der", mayus=True),
    CI("45 MILLONES €", "45", 53, 1.6, "arriba-izq", tema="verde"),
    SU("le pegaba al banderín", "banderín", 59, 1.6, "abajo-der"),
    CI("FINAL CHAMPIONS 2022", "2022", 77, 1.6, "arriba-izq", mayus=True),
    CI("WEMBLEY 2024", "Wembley", 81, 1.6, "arriba-der", mayus=True),
    SU("el mejor jugador del mundo", "mejor", 85, 1.6, "abajo-izq", amarillo=["mejor"]),
    PIL([("1", "taparse la boca"), ("2", "señalar el escudo"), ("3", "«a segunda»"), ("4", "90' contra el árbitro")],
        "show", 100, 10.0, "izq", tiempos=[100.9, 101.9, 105.6, 108.4]),
    SU("«carácter de ganador»", "carácter", 110.4, 1.8, "abajo-der"),
    SU("no al racismo", "racismo", 129.5, 2.0, "centro", color="rojo", mayus=True),
    SU("el futbolista, no la persona", "futbolista", 150, 2.0, "abajo"),
    CI("OCTUBRE 2024", "octubre", 155, 1.5, "arriba-der", mayus=True),
    SU("Rodri · Manchester City", "Rodri", 172, 1.8, "abajo-izq", azul=["Rodri"]),
    SU("campeón de la Eurocopa", "Eurocopa", 174, 1.6, "abajo-der", amarillo=["Eurocopa"]),
    SU("viaje a París, cancelado", "canceló", 180.5, 1.8, "abajo-izq", color="rojo"),
    {"tipo": "post", "usuario": "Vini Jr.", "handle": "@vinijr", "texto": "Lo haré 10 veces si es necesario. Ellos no están preparados.",
     "inicio": P("publicó", 188), "dur": 4.2, "pos": "der"},
    SU("fiesta montada, sin invitados", "invitados", 199, 1.8, "abajo-izq", color="rojo"),
    SU("trabajo o rabia", "opciones", 211.8, 2.0, "abajo-der", rojo=["rabia"]),
    CI("VERANO 2024", "verano", 224, 1.5, "arriba-izq", mayus=True),
    SU("la misma banda izquierda", "banda", 232, 1.8, "abajo-der"),
    CI("BOTA DE ORO 2024-25", "bota", 251, 1.8, "arriba-izq", mayus=True),
    CONT(40, "40", 252, 2.0, "arriba-der", prefijo="+", etiqueta="goles de Mbappé"),
    SU("el Bernabéu ya tenía nuevo ídolo", "ídolo", 259.8, 2.0, "abajo-izq", amarillo=["ídolo"]),
    SU("Lamine · Pedri · Raphinha · Lewandowski", "Mine", 286.8, 2.8, "abajo", azul=["Lamine", "Pedri", "Raphinha", "Lewandowski"]),
    CI("REAL MADRID 0-4 BARÇA", "Primero", 293.4, 2.2, "arriba-der", mayus=True),
    CI("BARÇA 5-2 · SUPERCOPA", "Después", 299.5, 2.2, "arriba-izq", mayus=True),
    CI("BARÇA 3-2 · COPA DEL REY", "final", 302.7, 2.4, "arriba-der", mayus=True),
    CI("BARÇA 4-3 · MONTJUÏC", "cerrar", 306.5, 2.4, "arriba-izq", mayus=True),
    CI("4 CLÁSICOS · 4 VICTORIAS", "Cuatro", 311.4, 2.2, "centro", mayus=True, tema="azul"),
    CI("17 AÑOS", "17", 326.5, 1.6, "arriba-der", mayus=True),
    SU("en la pelea por el Balón de Oro", "pelea", 345.5, 2.0, "abajo-izq", amarillo=["Oro"]),
    SU("del podio a actor secundario", "podio", 359, 2.2, "abajo-der", color="rojo"),
    CI("1.000 MILLONES €", "mil", 377, 1.8, "centro", tema="verde", mayus=True),
    CI("CONTRATO HASTA 2027", "contrato", 380, 1.8, "arriba-der", mayus=True),
    SU("nadie está por encima del escudo", "nadie", 390, 2.2, "abajo-izq"),
    CI("VERANO 2025", "verano", 396.5, 1.5, "arriba-izq", mayus=True),
    SU("presionar · defender · correr", "presionen", 407, 2.4, "abajo-der"),
    CI("OCTUBRE 2025 · CLÁSICO", "octubre", 427, 2.0, "arriba-der", mayus=True),
    {"tipo": "titular", "medio": "Lo que captaron las cámaras", "texto": "«Me voy del equipo, mejor me voy»",
     "resaltar": "me voy", "inicio": P("captaron", 442), "dur": 3.4, "pos": "abajo"},
    CI("80.000 PERSONAS", "80", 446, 1.6, "arriba-izq", mayus=True),
    SU("pidió disculpas", "disculpas", 456.5, 1.8, "abajo-der"),
    SU("el entrenador, en segundo plano", "entrenador", 462, 2.0, "abajo-izq", color="rojo"),
    SU("partido tras partido sin marcar", "Partido", 473.5, 2.2, "abajo-der", color="rojo"),
    SU("preguntas incómodas", "incómodas", 482, 1.8, "abajo-izq"),
    CI("ENERO 2026", "Enero", 498, 1.6, "arriba-izq", mayus=True),
    CI("BARÇA 3-2 · SUPERCOPA", "ganó", 504, 2.0, "arriba-der", mayus=True, tema="azul"),
    SU("Xabi Alonso, destituido", "destituyó", 514.5, 2.0, "abajo-izq", color="rojo"),
    SU("el vestuario · los egos", "vestuario", 524.8, 2.0, "abajo-der"),
    SU("pitos en el Bernabéu", "pitos", 552.5, 2.0, "abajo-izq", color="rojo"),
    SU("su propia gente, en contra", "gente", 570, 2.0, "abajo-der", color="rojo"),
    SU("selección de Brasil", "Brasil", 606, 1.8, "abajo-izq", amarillo=["Brasil"]),
    SU("partidos grises", "grises", 619, 1.6, "abajo-der"),
    SU("Raphinha", "Rafinha", 634, 1.6, "abajo-izq", azul=["Raphinha"]),
    LINEA([{"anio": "1", "texto": "Balón de Oro"}, {"anio": "2", "texto": "Mbappé"}, {"anio": "3", "texto": "clásicos"},
           {"anio": "4", "texto": "renovación"}, {"anio": "5", "texto": "Xabi Alonso"}, {"anio": "6", "texto": "sin goles"},
           {"anio": "7", "texto": "pitos", "destacar": True}], "balón", 648.5, 9.0, "abajo"),
    SU("subió el volumen", "volumen", 667, 1.8, "abajo-der", color="rojo"),
    CI("MUNDIAL 2022", "Mundial", 685, 1.6, "arriba-izq", mayus=True),
    CI("15 AÑOS", "15", 689.5, 1.5, "arriba-der", mayus=True),
    SU("enorme talento", "talento", 706, 1.6, "abajo-izq", amarillo=["talento"]),
    SU("el mito del sucesor de Cristiano", "mito", 723.5, 2.2, "abajo-der", rojo=["mito"]),
    SU("Rocafonda · La Masia", "rocafonda", 748, 2.2, "abajo-izq", azul=["Masia"]),
    SU("la actitud decide", "actitud", 768, 1.8, "abajo-der", amarillo=["actitud"]),
    SU("déjamelo en los comentarios", "Déjamelo", 791.5, 2.0, "abajo-izq"),
]

musica = [
    tramo(0, 34.5, 250, 0.26, 0.20, fi=0.2),
    tramo(34, 45.5, 110, 0.08, 0.08),
    tramo(45, 90.5, 150, 0.10, 0.13),
    tramo(90, 122.2, 175, 0.12, 0.14),
    tramo(121.7, 154.4, 40, 0.06, 0.07),
    tramo(153.9, 220.2, 255, 0.18, 0.22),
    tramo(219.7, 278.7, 120, 0.10, 0.13),
    tramo(278.2, 334.9, 310, 0.18, 0.24),
    tramo(334.4, 397.2, 60, 0.09, 0.11),
    tramo(396.7, 467.8, 318, 0.16, 0.22),
    tramo(467.3, 546.8, 175, 0.12, 0.14),
    tramo(546.3, 605.2, 300, 0.16, 0.22),
    tramo(604.7, 676.2, 0, 0.10, 0.12),
    tramo(675.7, 734.8, 40, 0.07, 0.09),
    tramo(734.3, 763.7, 310, 0.14, 0.20),
    tramo(763.2, TOTAL, 150, 0.10, 0.10, fo=1.5),
]

plan = guardar(fijas, secciones, capas, musica, gancho=12,
               golpes=[("premio", 170, "impacto"), ("estallido", 425, "boom"), ("mil", 376, "dinero")],
               risers=[("noticia", 168), ("Octubre", 428), ("casa", 549)])

# Content ID: máx. 3 s de la misma fuente oficial en cualquier ventana de 10 s
GRUPOS = {"04.mp4", "05.mp4", "06.mp4", "07.mp4", "08.mp4", "12.mp4", "13.mp4", "15.mp4", "17.mp4", "18.mp4", "20.mp4"}
pf = Path(__file__).parent / "plan.json"
plan = json.loads(pf.read_text(encoding="utf-8"))
usadas, cambios = {}, 0
cabe = lambda g, a, b: sum(max(0, min(y, b) - max(x, b - 10)) for x, y in usadas.get(g, [])) + (b - a) <= 3.0
for s in plan["escenas"]:
    g = s.get("src")
    if g not in GRUPOS:
        continue
    a, b = s["inicio"], s["inicio"] + s["dur"]
    if cabe(g, a, b):
        usadas.setdefault(g, []).append((a, b)); continue
    c = (GL if GL else next(m for m in TODO if m)).popleft(); cambios += 1
    s["src"], s["desde"] = c[0], float(c[1])
    s.pop("encuadre", None)
    s.update({x: v for x, v in c[2].items() if x != "max"})
for s in plan["escenas"]:
    if s["tipo"] == "clip":
        s["desde"] = round(max(0, min(s["desde"], plan_base.DUR[s["src"]] - s["dur"] - 0.1)), 2)
pf.write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
print("cambiadas por Content ID:", cambios)

shorts = [
    {"inicio": 157.86, "fin": 202.44, "resaltar": ["RODRI", "INVITADOS"]},
    {"inicio": 219.74, "fin": 259.64, "resaltar": ["MBAPPÉ", "LEJOS"]},
    {"inicio": 293.44, "fin": 334.40, "resaltar": ["CUATRO", "YAMAL"]},
    {"inicio": 425.18, "fin": 466.94, "resaltar": ["TÚNEL", "RABIETA"]},
    {"inicio": 512.78, "fin": 551.58, "resaltar": ["DESTITUYÓ", "CASA"]},
]
(Path(__file__).parent / "shorts.json").write_text(json.dumps(shorts, ensure_ascii=False, indent=1), encoding="utf-8")
