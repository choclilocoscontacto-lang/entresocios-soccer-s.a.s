"""La caída de Pedro Sánchez (elecciones 29-N 2026). Política: documental con noticias en tomas <=2 s, fotos Wikimedia, gráficas propias."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "plantillas"))
from plan_base import *
from collections import deque
TOTAL = iniciar(__file__, cola=1.5)

C = lambda n: f"{n:02d}.mp4"


def L(n, a, b, paso=3.0, ex=None):
    out, x = [], a
    while x < b:
        out.append((C(n), round(x, 1), ex) if ex else (C(n), round(x, 1)))
        x += paso
    return out


def OF(enc=None):
    d = {"max": 2.0}
    if enc:
        d["encuadre"] = enc
    return d


def mezcla(*listas):
    qs = [deque(l) for l in listas if l]
    out = []
    while any(qs):
        for q in qs:
            if q:
                out.append(q.popleft())
    return out


POOL = {
    "congreso": mezcla(L(1, 1, 19, 2.5), L(18, 20, 340, 7, OF(1.15))),
    "madrid": L(3, 10, 470, 9),
    "sanchez": mezcla(L(4, 12, 280, 6, OF()), L(16, 30, 500, 11, OF(1.3))),
    "votos": L(5, 1, 52, 2.5, OF()),
    "puig": mezcla(L(6, 5, 86, 4, OF(1.2)), L(24, 3, 64, 4, OF(1.2)), L(25, 3, 56, 4, OF(1.2))),
    "moncloa": L(7, 2, 56, 3),
    "bandera": L(8, 10, 290, 12),
    "sevilla": L(9, 2, 54, 3, {"encuadre": 1.6}),
    "protesta": mezcla(L(10, 36, 66, 3, {"encuadre": 1.12}), L(29, 6, 143, 4, OF(1.15))),
    "supremo": mezcla(L(12, 2, 7, 2.5), L(12, 20, 46, 2.5)),
    "piso": L(13, 5, 132, 5),
    "europa": L(14, 1, 36, 3, {"encuadre": 1.34}),
    "feijoo": mezcla(L(17, 2, 88, 4, OF()), L(23, 8, 56, 4, OF(1.2))),
    "dana": mezcla(L(20, 5, 126, 6, OF(1.2)), L(19, 84, 150, 5, OF(1.2))),
    "apagon": mezcla(L(21, 100, 200, 5, OF()), L(21, 290, 370, 6, OF())),
    "ferraz": L(22, 15, 295, 6, OF(1.15)),
    "carcel": mezcla(L(26, 8, 165, 6, OF(1.25)), L(27, 2, 112, 8, OF())),
    "vox": L(30, 5, 135, 4, OF()),
}
POOL = {k: deque(v) for k, v in POOL.items()}


def S(n, *nombres):
    out = []
    while len(out) < n:
        for k in nombres:
            q = POOL[k]
            if q and len(out) < n:
                x = q.popleft(); q.append(x); out.append(x)
    return out


def SEC(a, b, d, *pools):
    return (a, b, d, S(int((b - a) / d) + 6, *pools))


fijas = [
    # Gancho
    (t("Pedro", 16), 2.6, FOTO("sanchez_serio.jpg", "Pedro Sánchez", "pierde las elecciones · 29-N")),
    (t("caída", 24), 2.2, FR("la caída empezó mucho antes", rojo=["caída"])),
    (t("números", 44) - 0.7, 1.6, FR("primero, los números", amarillo=["números"])),
    (t("Partido", 48), 2.8, FOTO("feijoo.jpg", "Alberto Núñez Feijóo", "Partido Popular · gana el 29-N")),
    (t("pregunta", 102), 1.8, FR("la pregunta", amarillo=["pregunta"])),
    (t("sobrevivió", 106) - 0.4, 2.6, FR("¿cómo pierde el que sobrevivió a todo?", rojo=["pierde"])),
    (t("sobreviviente", 118), 1.6, FR("un sobreviviente", amarillo=["sobreviviente"])),
    (t("Manual", 159), 2.4, FR("Manual de resistencia", amarillo=["resistencia"])),
    (t("Rajoy", 164) - 0.3, 2.8, FOTO("rajoy.jpg", "Mariano Rajoy", "tumbado por la moción de censura · 2018")),
    (t("ironía", 180), 2.6, FR("prometió limpiar la corrupción", amarillo=["limpiar"])),
    (t("carta", 216), 2.4, FR("5 días en silencio", amarillo=["5"])),
    (t("Puigdemont", 257) - 0.3, 3.0, FOTO("puigdemont.jpg", "Carles Puigdemont", "Junts · huyó tras el referéndum de 2017")),
    (t("amnistía", 264), 2.2, FR("la ley de amnistía", rojo=["amnistía"])),
    (t("etiqueta", 280), 2.8, FR("dice una cosa y hace la contraria", rojo=["contraria"])),
    (t("escándalos", 292), 1.8, FR("los escándalos", rojo=["escándalos"])),
    (t("Ábalos", 296) - 0.3, 3.0, FOTO("abalos.jpg", "José Luis Ábalos", "exministro de Transportes")),
    (t("Cerdán", 324) - 0.3, 3.0, FOTO("cerdan.jpg", "Santos Cerdán", "ex número 3 del PSOE")),
    (t("jefe", 352) - 0.3, 2.4, FR("¿el jefe no se enteraba?", rojo=["no"])),
    (t("Begoña", 357) - 0.4, 3.0, FOTO("begona.jpg", "Begoña Gómez", "investigada por un juez")),
    (t("fiscal", 370), 2.8, FR("el fiscal general, condenado", rojo=["condenado"])),
    (t("calle", 394), 1.8, FR("y la calle", amarillo=["calle"])),
    (t("cayó", 456), 2.0, FR("Sánchez no cayó hoy", rojo=["no"])),
    (t("Montero", 494) - 0.4, 3.0, FOTO("montero.jpg", "María Jesús Montero", "candidata en Andalucía")),
    (t("miedo", 517), 2.0, FR("el miedo a Vox", rojo=["Vox"])),
    (t("Apostar", 551), 2.2, FR("todo a una sola carta", amarillo=["carta"])),
    (t("milagro", 562), 1.8, FR("esta vez no hubo milagro", rojo=["no"])),
    (t("Volveremos", 569), 2.8, FR("volveremos a gobernar antes de lo que creen", amarillo=["volveremos"])),
    (t("irse", 582) - 0.6, 2.2, FR("no habló de irse. habló de volver", rojo=["irse."], amarillo=["volver"])),
    (t("Isabel", 602) - 0.2, 2.8, FOTO("ayuso.jpg", "Isabel Díaz Ayuso", "celebra con Feijóo en Génova")),
    (t("derribar", 609) - 0.3, 2.4, FR("hemos conseguido derribar el muro", amarillo=["muro"])),
    (t("viene", 622), 1.8, FR("¿y qué viene ahora?", amarillo=["ahora?"])),
    (t("escudo", 674) - 0.5, 2.2, FR("pierde también el escudo", rojo=["escudo"])),
    (t("Yolanda", 713) - 0.3, 3.0, FOTO("yolanda.jpg", "Yolanda Díaz", "Sumar")),
    (t("estrategia", 768), 3.0, FR("lo que lo mantuvo vivo lo terminó tumbando", rojo=["tumbando"])),
    (t("voto", 802) - 0.3, 2.4, FR("el voto de la gente", amarillo=["voto"])),
    (t("comentarios", 811), 2.4, FR("¿el fin o el regreso?", rojo=["fin"], amarillo=["regreso?"])),
]

secciones = [
    (0.0, 12.0, 1.3, S(12, "ferraz", "votos", "sanchez", "protesta", "feijoo", "congreso")),
    SEC(12.0, 47.0, 2.4, "votos", "sanchez", "ferraz", "feijoo", "congreso"),
    SEC(47.0, 102.0, 2.6, "votos", "congreso", "feijoo", "vox", "ferraz"),
    SEC(102.0, 121.0, 2.8, "madrid", "sanchez"),
    SEC(121.0, 162.0, 2.6, "sanchez", "madrid", "ferraz"),
    SEC(162.0, 192.0, 2.6, "congreso", "sanchez", "moncloa"),
    SEC(192.0, 239.0, 2.8, "sanchez", "madrid", "moncloa"),
    SEC(239.0, 289.0, 2.6, "puig", "congreso", "protesta"),
    SEC(289.0, 356.0, 2.6, "carcel", "supremo", "sanchez"),
    SEC(356.0, 396.0, 2.6, "supremo", "moncloa", "sanchez"),
    SEC(396.0, 418.0, 2.4, "dana"),
    SEC(418.0, 429.0, 2.4, "apagon"),
    SEC(429.0, 454.0, 2.8, "piso", "madrid"),
    SEC(454.0, 502.0, 2.8, "bandera", "sevilla", "madrid", "ferraz"),
    SEC(502.0, 564.0, 2.6, "congreso", "sanchez", "vox", "madrid"),
    SEC(564.0, 601.0, 2.6, "ferraz", "sanchez"),
    SEC(601.0, 623.0, 2.6, "feijoo"),
    SEC(623.0, 668.0, 2.6, "vox", "congreso", "feijoo"),
    SEC(668.0, 699.0, 2.8, "supremo", "carcel", "moncloa", "madrid"),
    SEC(699.0, 742.0, 2.8, "congreso", "protesta", "madrid"),
    SEC(742.0, 775.0, 2.6, "vox", "protesta", "puig"),
    SEC(775.0, 796.0, 3.0, "europa", "bandera", "madrid"),
    SEC(796.0, TOTAL, 3.0, "madrid", "ferraz", "bandera", "moncloa"),
]

capas = [
    TITULO("LA CAÍDA DE SÁNCHEZ", 0.3, 1.8),
    CI("8 AÑOS", "poder", 1, 1.4, "arriba-izq", mayus=True),
    CI("4 DERROTAS", "derrotas", 3, 1.4, "arriba-der", mayus=True, rojo=["DERROTAS"]),
    SU("señalado por los tribunales", "tribunales", 5, 1.8, "abajo"),
    SU("todo se vino abajo", "vino", 13, 1.8, "abajo-izq", rojo=["abajo"]),
    SU("quiénes lo arrastraron", "arrastraron", 32, 1.8, "abajo-der"),
    SU("un detalle del discurso", "detalle", 39, 2.0, "abajo", amarillo=["discurso"]),
    CI("32,5%", "32", 54, 1.6, "arriba-der"),
    BARRAS("escaños 29-N", [{"etiqueta": "PP", "valor": 132, "destacar": True}, {"etiqueta": "PSOE", "valor": 116},
                            {"etiqueta": "Vox", "valor": 52}, {"etiqueta": "Sumar", "valor": 10}], "escaños", 58, 6.5, "izq"),
    CI("31 → 10", "pasa", 69, 1.8, "arriba-der", rojo=["10"]),
    SU("Podemos desaparece", "desaparecer", 71, 1.8, "abajo-der", rojo=["desaparece"]),
    CI("PP + VOX: 185", "juntos", 74, 2.0, "centro", mayus=True),
    CONT(176, "absoluta", 78, 2.0, "arriba-der", etiqueta="mayoría absoluta"),
    SU("sin pedirle permiso a nadie", "permiso", 85, 2.0, "abajo"),
    CONT(80, "participación", 88, 2.0, "arriba-izq", sufijo="%", etiqueta="participación"),
    SU("votó para cambiar de gobierno", "cambiar", 99, 2.0, "abajo", amarillo=["cambiar"]),
    LINEA([{"anio": "2014", "texto": "gana las primarias"}, {"anio": "2016", "texto": "su partido lo echa"},
           {"anio": "2017", "texto": "vuelve y gana"}, {"anio": "2018", "texto": "presidente", "destacar": True}], "diputado", 120, 5.0, "abajo"),
    SU("pueblo por pueblo", "pueblo", 141, 1.8, "abajo-izq"),
    SU("moción de censura", "moción", 169, 1.8, "abajo-der", amarillo=["censura"]),
    SU("sin ganar unas elecciones", "ganado", 178, 2.0, "abajo", rojo=["sin"]),
    SU("pandemia", "pandemia", 195, 1.4, "arriba-izq"),
    SU("inflación", "inflación", 200, 1.4, "arriba-der"),
    SU("¿amor o teatro?", "críticos", 232, 2.0, "abajo", rojo=["teatro?"]),
    SU("perdió, pero gobernó", "quedó", 243, 2.0, "abajo-izq"),
    SU("una línea roja", "línea", 272, 1.8, "abajo", rojo=["roja"]),
    SU("comisiones en mascarillas", "comisiones", 305, 2.0, "abajo-der", rojo=["mascarillas"]),
    SU("prisión provisional", "prisión", 322, 1.8, "abajo", rojo=["prisión"]),
    SU("Guardia Civil", "Guardia", 332, 1.6, "arriba-izq"),
    SU("pidió perdón en público", "perdón", 339, 1.8, "abajo-izq"),
    SU("su hermano, a juicio", "hermano", 364, 1.8, "abajo-der"),
    SU("nunca antes visto", "Nunca", 380, 1.8, "abajo", rojo=["nunca"]),
    CI("+200 MUERTOS", "200", 401, 1.8, "arriba-der", mayus=True, rojo=["MUERTOS"]),
    SU("barro, insultos y empujones", "barro", 408, 2.2, "abajo", rojo=["barro,"]),
    SU("el gran apagón", "apagón", 418, 1.8, "abajo-izq"),
    CI("US$1.100 / mes", "apartamento", 432, 2.4, "arriba-der", tema="verde"),
    SU("trabajar para pagar un techo", "techo", 444, 2.2, "abajo"),
    LINEA([{"anio": "dic 2025", "texto": "Extremadura"}, {"anio": "feb 2026", "texto": "Aragón"},
           {"anio": "mar 2026", "texto": "Castilla y León"}, {"anio": "may 2026", "texto": "Andalucía", "destacar": True}], "diciembre", 464, 9.0, "abajo"),
    CI("28 DIPUTADOS", "28", 489, 1.8, "arriba-der", mayus=True, rojo=["28"]),
    CI("4 DERROTAS", "Cuatro", 500, 1.6, "arriba-izq", mayus=True, rojo=["DERROTAS"]),
    SU("Junts rompió con él", "rompió", 527, 1.8, "abajo-der", rojo=["rompió"]),
    SU("vivienda: bloqueada", "bloqueado", 541, 1.8, "abajo", rojo=["bloqueada"]),
    SU("sin presupuestos, sin mayoría", "presupuestos", 543, 2.0, "abajo-izq"),
    CI("29-N", "noviembre", 554, 1.6, "arriba-der", mayus=True),
    SU("estaremos siempre enfrente", "Estaremos", 572, 2.0, "abajo"),
    SU("un nuevo principio", "principio", 576, 1.8, "abajo-der", amarillo=["principio"]),
    SU("seguirá hasta mayo", "frente", 594, 2.0, "abajo-izq"),
    CI("VOX: 52", "52", 630, 1.8, "arriba-der", mayus=True),
    SU("inmigración, autonomías, economía", "inmigración", 638, 2.4, "abajo"),
    CI("23 DE DICIEMBRE", "posesión", 642, 2.0, "arriba-izq", mayus=True),
    SU("antes de terminar el invierno", "invierno", 655, 2.0, "abajo-der"),
    SU("las cuentas empiezan a cobrarse", "cuentas", 691, 2.2, "abajo", rojo=["cobrarse"]),
    BARRAS("la izquierda se desploma", [{"etiqueta": "Sumar 2023", "valor": 31}, {"etiqueta": "Sumar 2026", "valor": 10, "destacar": True},
                                        {"etiqueta": "Podemos 2026", "valor": 0}], "Sumar", 712, 5.0, "der"),
    SU("ya no tenía con quién sumar", "quién", 737, 2.0, "abajo", rojo=["no"]),
    SU("la llave del gobierno", "llave", 748, 1.8, "abajo-der", amarillo=["llave"]),
    SU("más gasolina a la derecha", "gasolina", 764, 2.0, "abajo"),
    SU("la izquierda europea, sola", "europea", 783, 2.0, "abajo-izq"),
    SU("corrupción y promesas rotas", "perdonan", 790, 2.2, "abajo", rojo=["rotas"]),
    SU("¿el final de una era?", "era", 809, 2.0, "abajo-der", rojo=["final"]),
]

musica = [
    tramo(0, 47, 250, 0.24, 0.16, fi=0.2),
    tramo(46, 120, 0, 0.10, 0.11),
    tramo(119, 196, 140, 0.09, 0.10),
    tramo(195, 289, 200, 0.10, 0.12),
    tramo(288, 397, 262, 0.14, 0.18),
    tramo(396, 455, 60, 0.12, 0.12),
    tramo(454, 565, 140, 0.11, 0.15),
    tramo(564, 623, 0, 0.08, 0.08),
    tramo(622, 699, 300, 0.13, 0.15),
    tramo(698, 797, 150, 0.10, 0.11),
    tramo(796, TOTAL, 338, 0.14, 0.14, fo=2.0),
]

guardar(fijas, secciones, capas, musica, gancho=12.0,
        golpes=[("prisión", 322, "glitch"), ("condenado", 375, "boom"), ("milagro", 562, "impacto")],
        risers=[("Volveremos", 568), ("Begoña", 356)])
