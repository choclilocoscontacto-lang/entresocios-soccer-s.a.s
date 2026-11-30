"""Ejemplo de generar_plan.py estilo neon (GTA). Copiar a proyectos/gta6/NOMBRE/generar_plan.py y cambiar los datos.
t("palabra", s) = segundo en que la voz dice esa palabra a partir de s. [Entre corchetes] = degradado rosa-lila.
Las imágenes (img, fondo) van en la carpeta recortes/ del proyecto: fotogramas de los clips o mapas."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "plantillas"))
from plan_base import *
TOTAL = iniciar(__file__, cola=1.5)

A, B = "01_fuente.mp4", "02_fuente.mp4"          # nombres de clips/ (mínimo 2 fuentes alternadas)
A_ = {"encuadre": 1.25, "origen": "0% 100%"}     # tapa un logo arriba-der (el origen es la esquina que se conserva)
NOCHE = {"brillo": 1.4}                          # tomas oscuras

# Pantallas completas (segundo, duración, escena)
fijas = [
    (t("norte", 10), 3.0, MAPAN("mapa.jpg", "Key Lento", x=.55, y=.30, pie="al norte")),
    (t("finales", 15), 3.5, COMP("hay [tres finales]", [
        {"img": "final1.jpg", "texto": "disparar"}, {"img": "final2.jpg", "texto": "no disparar"},
        {"img": "final3.jpg", "texto": "esperar", "foco": "60% 50%"}], "fondo.jpg", transicion="zoom")),
    (t("pagan", 22), 4.0, RESULT("¿cuál [paga más]?", [
        {"texto": "final 1", "detalle": "lo más rápido", "valor": "$5.000"},
        {"texto": "final 2", "detalle": "esperar al último segundo", "valor": "$10.000", "gana": True}], "fondo.jpg")),
]

# Relleno: (desde, hasta, duración máxima de toma, [(clip, segundo, opciones)])
secciones = [
    (0.0, 8.0, 1.4, [(A, 2.0, A_), (B, 5.0), (A, 9.0, A_), (B, 12.0), (A, 15.0, A_), (B, 18.0)]),
    (8.0, TOTAL, 2.8, [(B, 25.0, NOCHE), (A, 22.0, A_), (B, 31.0), (A, 28.0, A_), (B, 36.0), (A, 34.0, A_), (B, 41.0), (A, 40.0, A_)]),
]

# Textos y ayudas sobre el gameplay (variar pos: abajo, arriba-izq, izq, der…)
capas = [
    TX("toca este árbol y [te desmayas]", "árbol", 0, 2.0, "abajo"),
    PIL([("1", "sigue el rastro"), ("2", "busca la figura")], "rastro", 4, 3.5, "izq", titulo="cómo [empieza]"),
    MINI("mapa.jpg", "Key Lento", "pantano", 8, 2.0, x=.55, y=.30),
    DECI("¿qué [haces]?", [("A", "disparar"), ("B", "no disparar"), ("C", "esperar")], "decides", 19, 2.5),
]

# Música baja (0.03-0.06; 0.10 solo en gancho o clímax sin voz), con pausas completas en las revelaciones
musica = [tramo(0, 8, 0, 0.08, 0.05, fi=0.2), tramo(9.5, 21, 38, 0.04, 0.05)]

guardar(fijas, secciones, capas, musica, gancho=8.0, ducking=8,
        golpes=[("desmayas", 0, "boom")], risers=[("finales", 15)], extra={"estilo": "neon"})
