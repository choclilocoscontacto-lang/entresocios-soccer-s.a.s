"""Ayudas para reels NARRADOS literales (todo lo que dice la voz se ve). Uso: from narra import N
    e = N("motivacion/NOMBRE", frases, resalta)
    e.emoji / e.texto / e.pop / e.fuera / e.contar / e.cartel (fijo) / e.notif (fijo) / e.objeto + e.arco (lanzar cosas)
"""
import random

from muneco import Narrada

PI = 146  # largo de pierna (y del muñeco = cadera)

FAMOSOS = {
    "jordan": dict(piel="#6b4226", camiseta="#ce1141", numero="23", pantalon="#ce1141", zapatos="#f8fafc", brillo=False),
    "sanders": dict(piel="#f2c9a0", camiseta="#f8fafc", mangas="#f8fafc", mangas_largas=True, pantalon="#f8fafc", zapatos="#111",
                    pelo_tipo="canoso", pelo="#ffffff", gafas=True, perilla="#ffffff", bigote="#ffffff", corbata="#111", brillo=False),
    "gardner": dict(piel="#5a3825", camiseta="#475569", mangas="#475569", mangas_largas=True, pantalon="#334155", zapatos="#111",
                    corbata="#b91c1c", pelo_tipo="corto", pelo="#111", bigote="#111", brillo=False),
    "sheeran": dict(piel="#f6d3bd", camiseta="#6b7280", mangas="#6b7280", mangas_largas=True, pantalon="#1f2937", zapatos="#e5e7eb",
                    pelo_tipo="despeinado", pelo="#d9622b", barba="#c0521f", brillo=False),
    "king": dict(piel="#f1c9a5", camiseta="#7c5c3b", mangas="#7c5c3b", mangas_largas=True, pantalon="#1e3a8a", zapatos="#111",
                 pelo_tipo="corto", pelo="#111", gafas=True, bigote="#111", brillo=False),
    "tabitha": dict(piel="#f1c9a5", camiseta="#be185d", pantalon="#1f2937", pelo_tipo="largo", pelo="#3f2a1d", brillo=False),
}


def y_de(G, esc=1.0):
    return G - PI * esc


def estrellas(n, x0, x1, y0, y1, semilla=3):
    r = random.Random(semilla)
    return "".join(f'<circle cx="{r.randint(x0, x1)}" cy="{r.randint(y0, y1)}" r="{r.choice([1.5, 2, 2.5])}" fill="#fff" opacity="{r.uniform(.3, .9):.2f}"/>' for _ in range(n))


BALON = ('<circle r="26" fill="#f97316"/><path d="M-26 0h52M0 -26v52M-18 -18q10 18 0 36M18 -18q-10 18 0 36" stroke="#3b1d0a" stroke-width="3" fill="none"/>')


def _osc(hexc, f=.65):
    h = hexc.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return f"#{int(r * f):02x}{int(g * f):02x}{int(b * f):02x}"


class N(Narrada):
    _k = 0

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self._cams, self._hecho, self._fx = [], False, set()
        self.fijo('<defs><linearGradient id="bandasub" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity=".8"/><stop offset=".7" stop-color="#000" stop-opacity=".45"/><stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient></defs><rect width="1080" height="520" fill="url(#bandasub)"/>')
        self.svg('<defs><filter id="mblur" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur id="mbk" stdDeviation="0 0"/></filter></defs>')

    def camara(self, t, dur, x, y, z=1.0, ease="power2.inOut"):
        self._cams.append((t, dur, x, y, z, ease))

    def html(self):
        if not self._hecho:
            self._hecho = True
            cams = [(t, d, x, y, max(z, .42), e) for (t, d, x, y, z, e) in sorted(self._cams, key=lambda c: c[0])]
            if getattr(self, "_G", None) is not None:
                self.capas.insert(0, f'<rect x="-20000" y="{self._G - 230}" width="40000" height="9000" fill="{getattr(self, "_colG", "#1d2029")}"/>')
            prev = None
            for i, (t, dur, x, y, z, ease) in enumerate(cams):
                Narrada.camara(self, t, dur, x, y, z, ease)
                if prev and 0 < dur <= 1.1:
                    dx, dy = abs(x - prev[0]) * z, abs(y - prev[1]) * z
                    if max(dx, dy) > 450:
                        sd = "16 0" if dx >= dy else "0 16"
                        self.js.append(f"tl.call(()=>document.getElementById('mundo').setAttribute('filter','url(#mblur)'),null,{t:.3f});"
                                       f"tl.fromTo('#mbk',{{attr:{{stdDeviation:'0 0'}}}},{{attr:{{stdDeviation:'{sd}'}},duration:{dur / 2:.3f},yoyo:true,repeat:1,immediateRender:false}},{t:.3f});"
                                       f"tl.call(()=>document.getElementById('mundo').removeAttribute('filter'),null,{t + dur:.3f});")
                        self.sonido(t, "whoosh", .3)
                fin_ = t + max(dur, 0)
                sig = cams[i + 1][0] if i + 1 < len(cams) else self.total
                if sig - fin_ > .3:
                    Narrada.camara(self, fin_, sig - fin_, x, y, z * 1.045, "none")
                prev = (x, y, z)
        return super().html()

    def uid(self, p="o"):
        self._k += 1
        return f"{p}{self._k}"

    # ---------- elementos ----------
    def emoji(self, em, x, y, tam=90, oculto=True, fijo=False, id=None):
        i = id or self.uid("e")
        s = f'<text id="{i}" x="{x}" y="{y}" text-anchor="middle" dominant-baseline="middle" font-size="{tam}" opacity="{0 if oculto else 1}">{em}</text>'
        (self.fijo if fijo else self.svg)(s)
        if fijo:
            self._fx.add(i)
        return i

    def texto(self, txt, x, y, tam=60, col="#fff", oculto=True, fijo=False, id=None, fuente="Arial Black"):
        i = id or self.uid("t")
        s = (f'<text id="{i}" x="{x}" y="{y}" text-anchor="middle" font-size="{tam}" fill="{col}" font-family="{fuente}" '
             f'stroke="#000" stroke-width="{tam/14:.1f}" paint-order="stroke" opacity="{0 if oculto else 1}">{txt}</text>')
        (self.fijo if fijo else self.svg)(s)
        if fijo:
            self._fx.add(i)
        return i

    def grupo(self, contenido, oculto=True, fijo=False, id=None):
        i = id or self.uid("g")
        s = f'<g id="{i}" opacity="{0 if oculto else 1}">{contenido}</g>'
        (self.fijo if fijo else self.svg)(s)
        if fijo:
            self._fx.add(i)
        return i

    def pop(self, i, t, dur=.35, sfx=None, vol=.35):
        if i in getattr(self, "_fx", ()):  # capa fija: sin escala (evita que se descoloque)
            self.js.append(f"tl.fromTo('#{i}',{{opacity:0,y:40}},{{opacity:1,y:0,duration:{dur},ease:'back.out(1.8)',immediateRender:false}},{t:.3f});")
            if sfx:
                self.sonido(t, sfx, vol)
            return
        self.js.append(f"tl.fromTo('#{i}',{{opacity:0,scale:0}},{{opacity:1,scale:1,duration:{dur},ease:'back.out(2.2)',transformOrigin:'50% 50%',immediateRender:false}},{t:.3f});")
        if sfx:
            self.sonido(t, sfx, vol)

    def ver(self, i, t, dur=.3):
        self.js.append(f"tl.to('#{i}',{{opacity:1,duration:{dur}}},{t:.3f});")

    def fuera(self, i, t, dur=.3):
        self.js.append(f"tl.to('#{i}',{{opacity:0,duration:{dur}}},{t:.3f});")

    def contar(self, i, t, dur, a, b, pre="", suf="", ease="power1.inOut"):
        self.js.append(f"(()=>{{const el=document.getElementById('{i}'),o={{v:{a}}};tl.to(o,{{v:{b},duration:{dur:.2f},ease:'{ease}',"
                       f"onUpdate:()=>el.textContent='{pre}'+Math.round(o.v).toLocaleString('es-ES')+'{suf}'}},{t:.3f});}})();")

    def poner(self, i, t, txt):
        self.js.append(f"tl.call(()=>{{document.getElementById('{i}').textContent='{txt}';}},null,{t:.3f});")

    def cartel(self, txt, t, t1=None, y=560, col="#ffffff", fondo="#111827", tam=58, ancho=None, sfx="pop"):
        """Etiqueta fija en pantalla (debajo de los subtítulos)."""
        w = ancho or max(260, int(len(txt) * tam * .62) + 70)
        i = self.uid("c")
        self.fijo(f'<g id="{i}" opacity="0"><rect x="{540 - w/2}" y="{y - tam*1.05:.0f}" width="{w}" height="{tam*1.5:.0f}" rx="{tam*.5:.0f}" fill="#0a0e1e" fill-opacity=".88" stroke="{col}" stroke-opacity=".65" stroke-width="4"/>'
                  f'<text id="{i}t" x="540" y="{y + tam*.12:.0f}" text-anchor="middle" font-size="{tam}" fill="{col}" font-family="Arial Black">{txt}</text></g>')
        self._fx.add(i)
        self.pop(i, t, sfx=sfx)
        if t1:
            self.fuera(i, t1)
        return i

    def notif(self, titulo, txt, icono, t, t1=None, y=470, col="#22c55e"):
        i = self.uid("n")
        self.fijo(f'<g id="{i}" opacity="0"><rect x="70" y="{y}" width="940" height="150" rx="34" fill="#1f2430" stroke="{col}" stroke-width="3"/>'
                  f'<text x="150" y="{y + 98}" text-anchor="middle" font-size="66">{icono}</text>'
                  f'<text x="220" y="{y + 62}" font-size="36" fill="#9ca3af" font-family="Segoe UI" font-weight="700">{titulo}</text>'
                  f'<text x="220" y="{y + 114}" font-size="42" fill="#fff" font-family="Segoe UI" font-weight="700">{txt}</text></g>')
        self.js.append(f"tl.fromTo('#{i}',{{opacity:0,y:-60}},{{opacity:1,y:0,duration:.4,ease:'back.out(1.6)',immediateRender:false}},{t:.3f});")
        self.sonido(t, "pop", .4)
        if t1:
            self.fuera(i, t1)
        return i

    # ---------- objetos que vuelan ----------
    def objeto(self, contenido, oculto=True, id=None):
        i = id or self.uid("ob")
        self.svg(f'<g id="{i}x"><g id="{i}y" opacity="{0 if oculto else 1}">{contenido}</g></g>')
        return i

    def colocar(self, i, t, x, y):
        self.js.append(f"tl.set('#{i}x',{{x:{x}}},{t:.3f});tl.set('#{i}y',{{y:{y},opacity:1}},{t:.3f});")

    def arco(self, i, t, x0, y0, pasos):
        """pasos = [(x, y, altura_sobre_el_punto_mas_alto, duración), ...]. Devuelve el instante final."""
        self.colocar(i, t, x0, y0)
        js, tt, py = [], t, y0
        for x, y, h, d in pasos:
            js.append(f"tl.to('#{i}x',{{x:{x},duration:{d},ease:'none'}},{tt:.3f});")
            if h > 0:
                top = min(py, y) - h
                a, b = (py - top) ** .5, (y - top) ** .5
                du = d * a / (a + b)
                js.append(f"tl.to('#{i}y',{{y:{top:.0f},duration:{du:.3f},ease:'power2.out'}},{tt:.3f});")
                js.append(f"tl.to('#{i}y',{{y:{y},duration:{d - du:.3f},ease:'power2.in'}},{tt + du:.3f});")
            else:
                js.append(f"tl.to('#{i}y',{{y:{y},duration:{d},ease:'power1.in'}},{tt:.3f});")
            tt += d
            py = y
        self.js.append("".join(js))
        return tt

    def ocultar_obj(self, i, t):
        self.fuera(f"{i}y", t, .15)

    # ---------- muñecos ----------
    def andar(self, m, t, dur, x, paso=.28):
        self.ciclo(m, t, t + dur, ["paso1", "paso2"], paso)
        self.mover(m, t, dur, x=x)
        self.pose(m, t + dur, "de_pie", .2)

    def esconder(self, m, t):
        self.valores(m, t, .01, esc=0)

    def mostrar(self, m, t, esc):
        self.valores(m, t, .01, esc=esc)

    # ---------- decorados ----------
    def pared(self, x0, x1, G, alto=1400, col="#141a2b"):
        self._paredes = getattr(self, "_paredes", []) + [(x0, x1)]
        self._G = G if getattr(self, "_G", None) is None else self._G
        W = x1 - x0
        ins = min(W * .16, 260)
        Ft, Bt, Bb, Fb = G - alto, G - alto * .82, G - 230, G + 1500
        i = self.uid("lz")
        s = (f'<defs><radialGradient id="{i}" cx=".5" cy=".5"><stop offset="0" stop-color="#ffe7a8" stop-opacity=".35"/><stop offset="1" stop-color="#ffe7a8" stop-opacity="0"/></radialGradient></defs>'
             f'<polygon points="{x0},{Ft} {x1},{Ft} {x1 - ins},{Bt} {x0 + ins},{Bt}" fill="{_osc(col, .5)}"/>'
             f'<rect x="{x0 + ins}" y="{Bt}" width="{W - 2 * ins}" height="{Bb - Bt}" fill="{col}"/>'
             f'<polygon points="{x0},{Ft} {x0 + ins},{Bt} {x0 + ins},{Bb} {x0},{Fb}" fill="{_osc(col, .72)}"/>'
             f'<polygon points="{x1},{Ft} {x1 - ins},{Bt} {x1 - ins},{Bb} {x1},{Fb}" fill="{_osc(col, .72)}"/>'
             f'<polygon class="suelo" points="{x0 + ins},{Bb} {x1 - ins},{Bb} {x1},{Fb} {x0},{Fb}" fill="#2b2f3a"/>')
        n = max(4, int(W / 160))
        for k in range(n + 1):
            xb = x0 + ins + (W - 2 * ins) * k / n
            xf = x0 + W * k / n
            s += f'<line x1="{xb:.0f}" y1="{Bb}" x2="{xf:.0f}" y2="{Fb}" stroke="#000" stroke-opacity=".18" stroke-width="3"/>'
        for k, yy in enumerate((Bb + 60, Bb + 160, Bb + 330, Bb + 620)):
            s += f'<line x1="{x0}" y1="{yy}" x2="{x1}" y2="{yy}" stroke="#000" stroke-opacity=".12" stroke-width="3"/>'
        s += (f'<ellipse cx="{(x0 + x1) / 2}" cy="{Bt + 40}" rx="{W * .22:.0f}" ry="60" fill="url(#{i})"/>'
              f'<rect x="{(x0 + x1) / 2 - 70}" y="{Bt + 10}" width="140" height="14" rx="7" fill="#fff6d6" filter="url(#glow)"/>'
              f'<ellipse cx="{(x0 + x1) / 2}" cy="{G + 40}" rx="{W * .38:.0f}" ry="170" fill="url(#{i})"/>')
        self.svg(s)

    def piso(self, x0, x1, G, col="#2b2f3a", lineas=None):
        if getattr(self, "_G", None) is None:
            self._G = G + 230
        self._colG = _osc(col, .7) if col.startswith("#") and len(col) == 7 else col
        if getattr(self, "_paredes", None):
            self.svg(f'<style>.suelo{{fill:{col}}}</style>')
            return
        s = f'<rect x="{x0}" y="{G}" width="{x1 - x0}" height="900" fill="{col}"/><rect x="{x0}" y="{G}" width="{x1 - x0}" height="6" fill="#000" opacity=".35"/>'
        if lineas:
            s += "".join(f'<rect x="{x0}" y="{G + 40 * k}" width="{x1 - x0}" height="3" fill="{lineas}" opacity=".35"/>' for k in range(1, 12))
        self.svg(s)

    def ventana(self, x, y, w=220, h=260, id=None, cielo="#0b1530"):
        i = id or self.uid("v")
        self.svg(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#0f0f14" rx="6"/><rect id="{i}" x="{x + 12}" y="{y + 12}" width="{w - 24}" height="{h - 24}" fill="{cielo}"/>'
                 f'<rect x="{x + w/2 - 5}" y="{y}" width="10" height="{h}" fill="#0f0f14"/><rect x="{x}" y="{y + h/2 - 5}" width="{w}" height="10" fill="#0f0f14"/>')
        return i

    def puerta(self, x, G, col="#5b3a24", w=150, h=300, id=None):
        i = id or self.uid("pu")
        self.svg(f'<rect x="{x}" y="{G - h}" width="{w}" height="{h}" fill="#0b0b0f"/><g id="{i}"><rect x="{x}" y="{G - h}" width="{w}" height="{h}" fill="{col}"/>'
                 f'<circle cx="{x + w - 22}" cy="{G - h/2}" r="8" fill="#fbbf24"/></g>')
        return i

    def gente(self, x0, x1, y, filas=3, col="#64748b", id=None, oculto=True, semilla=1, esc=1.0):
        r = random.Random(semilla)
        s = ""
        for f in range(filas):
            for x in range(int(x0), int(x1), int(46 * esc)):
                xx = x + r.randint(-8, 8)
                yy = y + f * 54 * esc
                c = r.choice([col, "#94a3b8", "#475569", "#cbd5e1"])
                s += f'<circle cx="{xx}" cy="{yy}" r="{17 * esc:.0f}" fill="{c}"/><rect x="{xx - 20 * esc:.0f}" y="{yy + 16 * esc:.0f}" width="{40 * esc:.0f}" height="{40 * esc:.0f}" rx="12" fill="{c}"/>'
        return self.grupo(s, oculto=oculto, id=id)

    def coche(self, col="#1e3a8a", conductor=None, id=None):
        """Coche antiguo centrado en (0,0) = punto medio entre ruedas, a nivel de suelo."""
        cab = ""
        if conductor:
            cab = (f'<circle cx="-40" cy="-150" r="26" fill="{conductor.get("piel", "#f2c9a0")}"/>'
                   f'<path d="M-66 -158 q4 -24 26 -28 q22 4 26 28 q-8 -12 -26 -14 q-18 2 -26 14z" fill="{conductor.get("pelo", "#fff")}"/>')
        s = (f'{cab}<path d="M-210 -40 q0 -50 40 -60 l60 -10 l40 -70 h170 l50 70 l60 10 q30 10 30 60 z" fill="{col}"/>'
             f'<path d="M-90 -112 l34 -60 h70 v60z M24 -112 v-60 h60 l40 60z" fill="#bfdbfe" opacity=".45"/>'
             f'<circle cx="-120" cy="-30" r="34" fill="#111"/><circle cx="-120" cy="-30" r="14" fill="#9ca3af"/>'
             f'<circle cx="140" cy="-30" r="34" fill="#111"/><circle cx="140" cy="-30" r="14" fill="#9ca3af"/>'
             f'<circle cx="200" cy="-70" r="10" fill="#fde68a"/>')
        return self.objeto(s, oculto=False, id=id)


_CARAS = {"llorar": 2, "sentado_triste": 2, "rendido": 2, "celebrar": 1, "reir": 1, "saludo": 1, "congelado": 3}


def _muneco_ilu(self, x, y, capa="capa", **o):
    o.setdefault("ilustrado", True)
    if o["ilustrado"]:
        o.setdefault("camiseta", o.get("color", "#3b82f6"))
        o.setdefault("piel", "#ffe0c2")
    return Narrada.muneco(self, x, y, capa, **o)


def _pose_cara(self, m, t, pose, dur=.25, ease="sine.inOut", **extra):
    if pose in _CARAS and "cara" not in extra:
        extra["cara"] = _CARAS[pose]
    elif "cara" not in extra:
        extra["cara"] = 0
    return Narrada.pose(self, m, t, pose, dur, ease, **extra)


N.muneco = _muneco_ilu
N.pose = _pose_cara
