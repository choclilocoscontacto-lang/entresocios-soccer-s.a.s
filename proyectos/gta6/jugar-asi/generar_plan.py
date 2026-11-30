"""GTA 6 es MUCHO mejor si lo juegas así — estilo neon. Fuentes en clips/fuentes.txt."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "plantillas"))
from plan_base import *
TOTAL = iniciar(__file__, cola=1.5)

C = lambda n: f"{n:02d}.mp4"
K13 = {"encuadre": 1.38, "origen": "100% 100%"}   # facecam arriba-izq
K07 = {"encuadre": 1.25, "origen": "100% 100%"}   # rótulo del creador arriba-izq
K03 = {"encuadre": 1.32, "origen": "50% 0%"}      # subtítulos quemados abajo
K14 = {"encuadre": 1.22, "origen": "50% 0%"}
IGN = {"max": 2.0}
NOCHE = {"brillo": 1.4}


def R(n, a, b, paso, op=None):
    return [(C(n), float(s), op) if op else (C(n), float(s)) for s in range(a, b, paso)]


def mezcla(*listas):
    out, i = [], 0
    while any(i < len(l) for l in listas):
        for l in listas:
            if i < len(l):
                out.append(l[i])
        i += 1
    return out


fijas = [
    (t("bolsas", 176), 3.6, COMP("[cuatro bolsas] entre dos", [
        {"img": "robo.jpg", "texto": "Jason carga 2"}, {"img": "lucia_bolsa.jpg", "texto": "Lucía carga 2"},
        {"img": "ryde.jpg", "texto": "RydeMe al reducidor"}], "fondo_aereo.jpg", transicion="zoom")),
    (t("reducidores", 298), 3.6, MAPAN("mapa_fence.jpg", "Reducidor", x=.52, y=.42, pie="marca el que [paga más]")),
    (t("mejorar", 376), 3.8, COMP("sube tu [focus]", [
        {"img": "basket.jpg", "texto": "básquetbol y tiro"}, {"img": "tienda.jpg", "texto": "café antes de salir"},
        {"img": "focus.jpg", "texto": "combate no letal"}], "fondo_aereo.jpg")),
    (t("azul", 629), 3.8, MAPAN("mapa_azul.jpg", "Interiores", x=.45, y=.48, pie="azul oscuro = [hay interior]")),
    (t("metas", 755), 4.0, RESULT("metas del [ahorro]", [
        {"texto": "RydeMe", "detalle": "en cada viaje", "valor": "-20%"},
        {"texto": "Garajes", "detalle": "al comprar", "valor": "-20%", "gana": True}], "playa.jpg")),
]

secciones = [
    (0.0, 18.0, 1.4, mezcla(R(2, 2, 120, 23), R(1, 62, 140, 17), R(16, 80, 200, 31), R(9, 200, 330, 41))),
    (18.0, 76.0, 2.6, mezcla(R(11, 0, 160, 9), R(12, 200, 300, 11, NOCHE), R(16, 0, 120, 9), R(5, 240, 420, 15))),
    (76.0, 178.0, 2.8, mezcla(R(15, 40, 190, 5), R(16, 380, 600, 9), R(1, 0, 60, 6), R(6, 0, 100, 7))),
    (178.0, 240.0, 2.6, mezcla(R(2, 0, 60, 4), R(1, 150, 236, 6), R(12, 200, 300, 9, NOCHE), R(16, 600, 600, 1))),
    (240.0, 290.0, 2.4, mezcla(R(9, 186, 420, 7), R(5, 300, 440, 11), R(16, 125, 200, 8))),
    (290.0, 349.0, 2.6, mezcla(R(2, 60, 226, 7), R(1, 100, 150, 6), R(12, 230, 300, 7, NOCHE), R(11, 480, 600, 11))),
    (349.0, 479.0, 2.8, mezcla(R(6, 100, 270, 6, NOCHE), R(13, 270, 300, 3, K13), R(11, 330, 380, 5), R(1, 60, 100, 4), R(14, 180, 222, 6))),
    (479.0, 575.0, 2.8, mezcla(R(7, 4, 600, 9, K07), R(16, 360, 420, 6), R(13, 440, 600, 8, K13))),
    (575.0, 673.0, 2.8, mezcla(R(11, 160, 330, 7), R(8, 20, 380, 13), R(14, 100, 460, 40, K14), R(10, 2, 30, 9, IGN))),
    (673.0, 717.0, 2.6, mezcla(R(11, 60, 160, 6), R(10, 40, 75, 6, IGN), R(13, 376, 392, 4, K13))),
    (717.0, 814.0, 2.8, mezcla(R(3, 60, 112, 4, K03), R(12, 338, 356, 4, NOCHE), R(16, 240, 340, 7), R(11, 360, 480, 8))),
    (814.0, 891.0, 2.8, mezcla(R(5, 20, 70, 3) + R(5, 120, 240, 6) + R(5, 430, 450, 3), R(16, 524, 600, 8), R(8, 27, 380, 13))),
    (891.0, 949.0, 2.8, mezcla(R(18, 25, 88, 4), R(12, 120, 196, 7, NOCHE), R(16, 420, 520, 9))),
    (949.0, 1037.0, 2.8, mezcla(R(17, 8, 70, 4), R(8, 380, 600, 9), R(13, 140, 270, 9, K13))),
    (1037.0, TOTAL, 2.6, mezcla(R(16, 200, 380, 9), R(2, 120, 226, 13), R(15, 100, 190, 11), R(11, 380, 480, 12))),
]

capas = [
    TX("¿Lucía vende el botín [sola]?", "Lucía", 0, 3.0, "abajo"),
    TX("no es truco ni [glitch]", "truco", 10, 2.4, "arriba-izq"),
    TX("misión, viaje, misión... [repetitivo]", "misión", 18, 3.2, "abajo"),
    TX("el problema es [cómo lo juegas]", "problema", 27, 2.8, "der"),
    PIL([("1", "la pareja"), ("2", "el focus"), ("3", "los extraños"), ("4", "el mapa"), ("5", "el celular"), ("6", "el dinero")],
        "pareja", 50, 6.5, "izq", titulo="lo que [vas a usar]"),
    TX("sin [spoilers]", "spoilers", 57, 2.2, "arriba-der"),
    TX("deja de explorar [solo]", "explorar", 74, 2.6, "abajo"),
    TX("juntos [hablan]", "juntos", 87, 2.2, "arriba-izq"),
    TX("detalles de su [pasado]", "pasado", 95, 2.4, "der"),
    TX("también sirve para [jugar mejor]", "jugar", 121, 2.6, "abajo"),
    PIL([("!", "una entrada por atrás"), ("!", "esa cámara"), ("!", "algo que revisar")], "entrada", 128, 5.0, "izq", titulo="te [avisa]"),
    TX("sube el volumen de los [diálogos]", "diálogos", 146, 2.6, "abajo"),
    TX("mira a tu pareja = [más opciones]", "miras", 165, 2.8, "der"),
    TX("[menos viajes], más plata", "viajes", 198, 2.6, "abajo"),
    TX("gatillo izq. = [prepara el carro]", "gatillo", 211, 3.0, "arriba-izq"),
    DECI("¿cómo [escapas]?", [("A", "juntos en un carro"), ("B", "cada uno por su lado")], "policía", 239, 4.5),
    TX("el helicóptero sigue [al otro]", "helicóptero", 253, 2.8, "abajo"),
    TX("[mándalo a vender]", "manejes", 284, 2.2, "der"),
    MINI("mapa_mariana.jpg", "Reducidor", "Marcas", 289, 3.0, x=.55, y=.45),
    PIL([("1", "robas"), ("2", "Lucía vende"), ("3", "tú al siguiente golpe")], "rutina", 314, 6.0, "izq", titulo="la [rutina]"),
    TX("[el doble] por hora", "doblar", 330, 2.4, "abajo"),
    TX("son un [equipo]", "equipo", 344, 2.6, "abajo"),
    TX("el focus no es solo para [disparar]", "focus", 349, 2.8, "arriba-izq"),
    TX("cigarrillos = [recargan]", "cigarrillos", 392, 2.4, "der"),
    TX("tu [perfil criminal]", "perfil", 411, 2.4, "abajo"),
    PIL([("1", "botín"), ("2", "armas"), ("3", "salud"), ("4", "coleccionables"), ("5", "puertas ocultas")], "resalta", 432, 6.5, "izq", titulo="el focus [resalta]"),
    TX("la [caja fuerte]", "caja", 455, 2.4, "der"),
    TX("en Leonida la gente [habla]", "gente", 477, 2.6, "abajo"),
    TX("gatillo izq. = [interactuar]", "gatillo", 492, 2.6, "arriba-izq"),
    PIL([("1", "una charla"), ("2", "un lugar con botín"), ("3", "una misión nueva")], "nunca", 498, 6.0, "izq", titulo="¿qué te [puede salir]?"),
    TX("práctica de tiro con [extraños]", "práctica", 548, 3.0, "abajo"),
    TX("[oportunidad], no ruido", "oportunidad", 565, 2.4, "der"),
    TX("cambia tu forma de [explorar]", "cambia", 575, 2.8, "abajo"),
    TX("cuadrado / X = [marcador]", "cuadrado", 603, 3.0, "arriba-izq"),
    TX("tu mejor [libreta]", "libreta", 610, 2.4, "der"),
    TX("descubrimientos de [verdad]", "descubrimientos", 655, 2.6, "abajo"),
    TX("no toda la ropa [se compra]", "ropa", 678, 2.6, "arriba-izq"),
    TX("[objetos encontrados]", "encontrados", 692, 2.4, "der"),
    TX("el centro comercial [más barato]", "centro", 712, 2.6, "abajo"),
    TX("ahorro [familiar]", "familiar", 716, 2.4, "arriba-izq"),
    TX("la [mitad] al ahorro", "mitad", 739, 2.6, "abajo"),
    TX("aportes pequeños pero [constantes]", "constantes", 790, 2.6, "der"),
    TX("tarda unos días: [es normal]", "tarda", 804, 2.6, "abajo"),
    TX("no es solo para [robar carros]", "escanear", 818, 2.6, "arriba-izq"),
    PIL([("1", "vinilos"), ("2", "pinturas"), ("3", "rines")], "personalización", 838, 5.0, "izq", titulo="carros [especiales]"),
    TX("códigos [QR] escondidos", "QR", 869, 2.6, "abajo"),
    TX("[apúntale] con el celular", "apúntale", 888, 2.2, "der"),
    TX("lee y [responde]", "responderlos", 900, 2.4, "abajo"),
    TX("algunos [vencen]", "vencimiento", 923, 2.6, "arriba-izq"),
    TX("[para siempre]", "siempre", 930, 2.0, "der"),
    TX("Snapmatic, la red social del [juego]", "Snapmatic", 946, 3.0, "abajo"),
    TX("ícono de [ubicación]", "ubicación", 970, 2.6, "arriba-izq"),
    TX("cuadrado / X = [marcar en el mapa]", "cuadrado", 973, 3.0, "abajo"),
    PIL([("1", "tiendas"), ("2", "minijuegos"), ("3", "personajes"), ("4", "lugares")], "tiendas", 980, 5.5, "der", titulo="te [lleva a]"),
    TX("pistas de [motos]", "motos", 995, 2.6, "abajo"),
    TX("revisa el feed [cada pocas misiones]", "costumbre", 1015, 3.0, "arriba-izq"),
    PIL([("1", "la pareja"), ("2", "el focus"), ("3", "los extraños"), ("4", "el mapa"), ("5", "el ahorro"), ("6", "el escáner"),
         ("7", "los mensajes"), ("8", "Snapmatic")], "pareja", 1036, 8.0, "izq", titulo="[todo] junto"),
    TX("estaba ahí [desde el primer día]", "primer", 1060, 3.0, "abajo"),
    TX("la diferencia era [cómo lo jugabas]", "diferencia", 1066, 3.0, "der"),
    TX("¿cuál [no conocías]?", "comentarios", 1086, 3.0, "abajo"),
]

# Música baja; partes de la canción: 0-38 intensa · 38-77 tranquila · 77-134 media · 134-192 clímax
def fondo(i, f, a, b, v):
    out, cur = [], i
    while f - cur > 1:
        d = min(b - a, f - cur)
        out.append(tramo(cur, cur + d, a, v, fi=1.0, fo=1.0))
        cur += d - 1
    return out

musica = ([tramo(0, 18, 0, 0.10, 0.05, fi=0.2)] + fondo(17, 238, 38, 134, 0.045) + fondo(246, 946, 77, 134, 0.04)
          + fondo(955, 1056, 134, 192, 0.05) + fondo(1068, TOTAL, 134, 211, 0.06))

guardar(fijas, secciones, capas, musica, gancho=18.0, ducking=8,
        golpes=[("glitch", 10, "glitch"), ("helicóptero", 252, "whoosh"), ("mitad", 738, "dinero"), ("ejemplo", 762, "dinero")],
        risers=[("Snapmatic", 945)], extra={"estilo": "neon"})
