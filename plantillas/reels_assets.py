"""Dibujos vectoriales (SVG) para reels verticales 1080x1920: fondos, personajes y tarjetas.
Todo propio (cero copyright). Para un personaje nuevo: copia personaje_leo() y cambia colores/pelo.
"""

W, H = 1080, 1920


# ---------------- FONDOS ----------------
def _estrellas(n=40, alto=700, semilla=7):
    import random
    r = random.Random(semilla)
    return "".join(f'<circle cx="{r.randint(0, W)}" cy="{r.randint(0, alto)}" r="{r.choice([2, 2, 3, 4])}" fill="#fff" opacity="{r.uniform(.3, .9):.2f}"/>' for _ in range(n))


def fondo(nombre):
    f = FONDOS.get(nombre, FONDOS["negro"])
    return f'<svg class="fondo" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice">{f()}</svg>'


def _cuarto():
    return f'''
<rect width="{W}" height="{H}" fill="#2a2f4a"/>
<rect y="0" width="{W}" height="{H}" fill="url(#gcuarto)"/>
<defs><radialGradient id="gcuarto" cx=".5" cy=".55" r=".7"><stop offset="0" stop-color="#3b4166"/><stop offset="1" stop-color="#171a2e"/></radialGradient>
<linearGradient id="gmon" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5ef0ff"/><stop offset="1" stop-color="#1f7a9c"/></linearGradient></defs>
<rect x="90" y="250" width="330" height="420" rx="14" fill="#0e1430" stroke="#4a3b2a" stroke-width="22"/>
<g clip-path="url(#cv)"><defs><clipPath id="cv"><rect x="101" y="261" width="308" height="398"/></clipPath></defs>
<circle cx="320" cy="360" r="50" fill="#f4f1c9"/><circle cx="340" cy="345" r="48" fill="#0e1430"/>
<circle cx="160" cy="320" r="3" fill="#fff"/><circle cx="220" cy="480" r="2" fill="#fff"/><circle cx="370" cy="560" r="3" fill="#fff"/><circle cx="140" cy="590" r="2" fill="#fff"/></g>
<line x1="255" y1="250" x2="255" y2="670" stroke="#4a3b2a" stroke-width="12"/>
<rect x="640" y="230" width="190" height="260" rx="6" fill="#c0392b" transform="rotate(4 735 360)"/>
<text x="735" y="330" font-size="44" font-weight="900" fill="#ffd23f" text-anchor="middle" transform="rotate(4 735 360)" font-family="Impact,Arial Black">ROCK</text>
<path d="M700 440 l40 -80 l40 80 z" fill="#ffd23f" transform="rotate(4 735 360)"/>
<rect x="860" y="300" width="150" height="150" rx="6" fill="#f2e8cf" transform="rotate(-6 935 375)"/>
<text x="935" y="390" font-size="70" text-anchor="middle" transform="rotate(-6 935 375)">🎸</text>
<rect x="0" y="1180" width="{W}" height="740" fill="#3a2a22"/>
<rect x="0" y="1180" width="{W}" height="18" fill="#2a1d17"/>
<g opacity=".25">{"".join(f'<line x1="0" y1="{1240+i*90}" x2="{W}" y2="{1240+i*90}" stroke="#1d130e" stroke-width="5"/>' for i in range(8))}</g>
<rect x="690" y="880" width="390" height="340" rx="20" fill="#5b6bb5"/>
<rect x="690" y="860" width="390" height="70" rx="20" fill="#e8e8f0"/>
<rect x="700" y="940" width="380" height="200" rx="18" fill="#8492d6"/>
<rect x="20" y="900" width="330" height="40" rx="6" fill="#6b4a33"/>
<rect x="40" y="940" width="20" height="260" fill="#4f3624"/><rect x="310" y="940" width="20" height="260" fill="#4f3624"/>
<rect x="70" y="700" width="230" height="160" rx="10" fill="#111"/>
<rect x="82" y="712" width="206" height="136" rx="6" fill="url(#gmon)" opacity=".9"/>
<rect x="165" y="860" width="40" height="40" fill="#222"/>
<ellipse cx="185" cy="1100" rx="420" ry="260" fill="#5ef0ff" opacity=".05"/>
<g transform="translate(120 1460)"><path d="M0 60 q60 -80 140 -20 q60 -60 130 10 q40 50 -30 60 h-220 q-40 -10 -20 -50z" fill="#6c7a8c"/><path d="M60 40 q40 -40 90 0" stroke="#4b5563" stroke-width="10" fill="none"/></g>
<g transform="translate(820 1500) rotate(-12)"><rect width="200" height="34" rx="4" fill="#d9a35b"/><rect y="34" width="200" height="16" fill="#b9853f"/><text x="100" y="27" font-size="22" text-anchor="middle" font-weight="900" fill="#8a1c1c" font-family="Arial Black">PIZZA</text></g>
'''


def _calle():
    edif = "".join(
        f'<rect x="{x}" y="{y}" width="{w}" height="{1300-y}" fill="{c}"/>' +
        "".join(f'<rect x="{x+20+i*60}" y="{y+40+j*90}" width="34" height="50" fill="{"#ffd166" if (i*7+j*3+x) % 5 < 2 else "#22263d"}"/>'
                for i in range(max(1, (w-30)//60)) for j in range(max(1, (1250-y)//90)))
        for x, y, w, c in [(0, 520, 260, "#2b2f4f"), (250, 380, 300, "#353a60"), (540, 600, 240, "#2b2f4f"), (770, 300, 320, "#3a3f69")])
    return f'''
<defs><linearGradient id="gcielo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1b1f3b"/><stop offset="1" stop-color="#6b3f6e"/></linearGradient></defs>
<rect width="{W}" height="{H}" fill="url(#gcielo)"/>{_estrellas(30, 500)}
<circle cx="860" cy="200" r="70" fill="#f4f1c9"/>
{edif}
<rect y="1300" width="{W}" height="620" fill="#3c3f4a"/><rect y="1300" width="{W}" height="40" fill="#9ca3af"/>
{"".join(f'<rect x="{i*240+40}" y="1640" width="140" height="20" fill="#e5e7eb"/>' for i in range(5))}
<rect x="900" y="700" width="18" height="620" fill="#1f2937"/><rect x="840" y="690" width="120" height="30" rx="10" fill="#1f2937"/>
<ellipse cx="900" cy="1300" rx="260" ry="60" fill="#ffd166" opacity=".18"/>
<polygon points="860,720 940,720 1060,1300 740,1300" fill="#ffd166" opacity=".08"/>
'''


def _bar():
    return f'''
<rect width="{W}" height="{H}" fill="#1a0f0f"/>
{"".join(f'<rect x="{(j%2)*60 + i*120 - 60}" y="{j*55}" width="112" height="48" rx="3" fill="#5a2a22" opacity="{.5 + ((i*j) % 3)*.12:.2f}"/>' for i in range(10) for j in range(22))}
<rect x="190" y="160" width="700" height="170" rx="24" fill="#120808" stroke="#ff4d6d" stroke-width="10"/>
<text x="540" y="275" font-size="96" text-anchor="middle" fill="#ff4d6d" font-family="Impact,Arial Black" letter-spacing="6">LA CUERDA</text>
<polygon points="380,0 700,0 900,1500 180,1500" fill="#fff6c7" opacity=".10"/>
<rect y="1300" width="{W}" height="620" fill="#2b1a12"/><rect y="1300" width="{W}" height="36" fill="#4a2c1d"/>
<ellipse cx="540" cy="1330" rx="380" ry="50" fill="#fff6c7" opacity=".18"/>
<line x1="760" y1="900" x2="760" y2="1320" stroke="#999" stroke-width="10"/><line x1="700" y1="1320" x2="820" y2="1320" stroke="#999" stroke-width="10"/>
<rect x="742" y="860" width="36" height="60" rx="18" fill="#333"/>
'''


def _negro():
    return f'''<defs><radialGradient id="gneg" cx=".5" cy=".45" r=".6"><stop offset="0" stop-color="#2a2140"/><stop offset="1" stop-color="#05040a"/></radialGradient></defs>
<rect width="{W}" height="{H}" fill="url(#gneg)"/>'''


def _amanecer():
    return f'''<defs><linearGradient id="gam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff9a5a"/><stop offset=".55" stop-color="#ffd59a"/><stop offset="1" stop-color="#7cc4a0"/></linearGradient></defs>
<rect width="{W}" height="{H}" fill="url(#gam)"/><circle cx="540" cy="1150" r="220" fill="#fff3c4"/>
<path d="M0 1200 q270 -120 540 0 t540 0 v720 h-1080z" fill="#4f9a76"/><path d="M0 1380 q300 -90 600 10 t480 -10 v540 h-1080z" fill="#3b7d5d"/>'''


FONDOS = {"cuarto": _cuarto, "calle": _calle, "bar": _bar, "negro": _negro, "amanecer": _amanecer}


# ---------------- PERSONAJES ----------------
def personaje_leo(cara="triste", extras=("ojeras", "barba"), ropa="#56607a"):
    """Leo: 24 años, sudadera, pelo revuelto. cara: triste | normal | feliz | sorpresa | miedo."""
    ojos = {
        "triste": '<path d="M150 255 q20 12 40 0" stroke="#1b1b1b" stroke-width="9" fill="none" stroke-linecap="round"/><path d="M230 255 q20 12 40 0" stroke="#1b1b1b" stroke-width="9" fill="none" stroke-linecap="round"/><path d="M140 222 l45 14 M280 222 l-45 14" stroke="#3a2416" stroke-width="10" stroke-linecap="round"/>',
        "normal": '<circle cx="170" cy="255" r="14" fill="#1b1b1b"/><circle cx="250" cy="255" r="14" fill="#1b1b1b"/><circle cx="175" cy="250" r="4" fill="#fff"/><circle cx="255" cy="250" r="4" fill="#fff"/><path d="M145 222 h45 M230 222 h45" stroke="#3a2416" stroke-width="10" stroke-linecap="round"/>',
        "feliz": '<path d="M150 262 q20 -22 40 0" stroke="#1b1b1b" stroke-width="10" fill="none" stroke-linecap="round"/><path d="M230 262 q20 -22 40 0" stroke="#1b1b1b" stroke-width="10" fill="none" stroke-linecap="round"/><path d="M145 215 q22 -10 45 0 M230 215 q22 -10 45 0" stroke="#3a2416" stroke-width="10" fill="none" stroke-linecap="round"/>',
        "sorpresa": '<circle cx="170" cy="255" r="20" fill="#fff" stroke="#1b1b1b" stroke-width="6"/><circle cx="250" cy="255" r="20" fill="#fff" stroke="#1b1b1b" stroke-width="6"/><circle cx="170" cy="257" r="8" fill="#1b1b1b"/><circle cx="250" cy="257" r="8" fill="#1b1b1b"/><path d="M145 208 q22 -16 45 0 M230 208 q22 -16 45 0" stroke="#3a2416" stroke-width="10" fill="none" stroke-linecap="round"/>',
        "miedo": '<circle cx="170" cy="255" r="18" fill="#fff" stroke="#1b1b1b" stroke-width="6"/><circle cx="250" cy="255" r="18" fill="#fff" stroke="#1b1b1b" stroke-width="6"/><circle cx="172" cy="260" r="6" fill="#1b1b1b"/><circle cx="248" cy="260" r="6" fill="#1b1b1b"/><path d="M140 225 l45 -14 M280 225 l-45 -14" stroke="#3a2416" stroke-width="10" stroke-linecap="round"/>',
    }[cara]
    boca = {
        "triste": '<path d="M180 345 q30 -22 60 0" stroke="#5a2a1a" stroke-width="9" fill="none" stroke-linecap="round"/>',
        "normal": '<path d="M185 338 h50" stroke="#5a2a1a" stroke-width="9" stroke-linecap="round"/>',
        "feliz": '<path d="M170 325 q40 50 80 0 z" fill="#5a2a1a"/><path d="M180 328 h60 v10 h-60z" fill="#fff"/>',
        "sorpresa": '<ellipse cx="210" cy="345" rx="22" ry="28" fill="#5a2a1a"/>',
        "miedo": '<path d="M178 350 q8 -14 16 0 q8 -14 16 0 q8 -14 16 0 q8 -14 16 0" stroke="#5a2a1a" stroke-width="8" fill="none" stroke-linecap="round"/>',
    }[cara]
    ex = ""
    if "ojeras" in extras:
        ex += '<path d="M150 282 q20 12 40 0 M230 282 q20 12 40 0" stroke="#8a6a9a" stroke-width="7" fill="none" opacity=".7" stroke-linecap="round"/>'
    if "barba" in extras:
        ex += "".join(f'<circle cx="{150 + (i*37) % 130}" cy="{345 + (i*23) % 60}" r="4" fill="#3a2416" opacity=".55"/>' for i in range(26))
    if "sudor" in extras:
        ex += '<path d="M310 190 q12 25 0 35 q-12 -10 0 -35z" fill="#7dd3fc"/><path d="M110 230 q10 20 0 28 q-10 -8 0 -28z" fill="#7dd3fc"/>'
    if "lagrima" in extras:
        ex += '<path d="M168 285 q10 30 0 45 q-10 -15 0 -45z" fill="#7dd3fc"/>'
    if "rubor" in extras:
        ex += '<ellipse cx="140" cy="310" rx="22" ry="12" fill="#ff7b7b" opacity=".5"/><ellipse cx="280" cy="310" rx="22" ry="12" fill="#ff7b7b" opacity=".5"/>'
    return f'''<svg class="personaje" viewBox="0 0 420 900">
<ellipse cx="210" cy="880" rx="170" ry="22" fill="#000" opacity=".3"/>
<rect x="125" y="640" width="70" height="230" rx="30" fill="#2f3650"/><rect x="225" y="640" width="70" height="230" rx="30" fill="#2f3650"/>
<rect x="110" y="845" width="95" height="38" rx="18" fill="#e5e7eb"/><rect x="215" y="845" width="95" height="38" rx="18" fill="#e5e7eb"/>
<g class="brazos"><rect x="40" y="440" width="70" height="230" rx="35" fill="{ropa}"/><rect x="310" y="440" width="70" height="230" rx="35" fill="{ropa}"/>
<circle cx="75" cy="680" r="34" fill="#f1c7a3"/><circle cx="345" cy="680" r="34" fill="#f1c7a3"/></g>
<path d="M80 470 q0 -60 70 -70 h120 q70 10 70 70 v210 q0 20 -20 20 h-220 q-20 0 -20 -20z" fill="{ropa}"/>
<path d="M150 400 q60 70 120 0" fill="#454d66"/><rect x="185" y="560" width="50" height="70" rx="10" fill="#454d66" opacity=".6"/>
<line x1="180" y1="420" x2="175" y2="500" stroke="#e5e7eb" stroke-width="6"/><line x1="240" y1="420" x2="245" y2="500" stroke="#e5e7eb" stroke-width="6"/>
<rect x="180" y="370" width="60" height="50" fill="#e8b48f"/>
<ellipse cx="210" cy="270" rx="125" ry="135" fill="#f1c7a3"/>
<ellipse cx="85" cy="280" rx="20" ry="30" fill="#e8b48f"/><ellipse cx="335" cy="280" rx="20" ry="30" fill="#e8b48f"/>
<path d="M85 240 q-20 -130 110 -150 q40 -30 80 0 q90 10 85 140 q-30 -50 -60 -55 q10 30 -10 40 q-20 -45 -60 -45 q0 30 -30 35 q-10 -30 -40 -30 q-20 40 -75 65z" fill="#3a2416"/>
<path d="M160 120 q-30 -40 10 -60 M250 105 q20 -45 50 -30" stroke="#3a2416" stroke-width="18" fill="none" stroke-linecap="round"/>
<path d="M210 285 q-14 30 6 34" stroke="#c98f6b" stroke-width="7" fill="none" stroke-linecap="round"/>
{ojos}{boca}{ex}
</svg>'''


def personaje_voz():
    """LA VOZ: la ansiedad de Leo, una sombra con ojos."""
    return '''<svg class="personaje voz" viewBox="0 0 420 900">
<defs><radialGradient id="gvoz" cx=".5" cy=".4" r=".6"><stop offset="0" stop-color="#3b2a5a"/><stop offset="1" stop-color="#0b0614"/></radialGradient></defs>
<path d="M60 880 q-30 -300 30 -520 q40 -200 120 -230 q80 30 120 230 q60 220 30 520 q-30 -40 -50 0 q-25 -40 -50 0 q-25 -40 -50 0 q-25 -40 -50 0 q-25 -40 -50 0z" fill="url(#gvoz)"/>
<ellipse cx="160" cy="330" rx="34" ry="20" fill="#ff3b5c"/><ellipse cx="260" cy="330" rx="34" ry="20" fill="#ff3b5c"/>
<ellipse cx="160" cy="330" rx="10" ry="16" fill="#1a0010"/><ellipse cx="260" cy="330" rx="10" ry="16" fill="#1a0010"/>
<path d="M150 430 q60 40 120 0" stroke="#ff3b5c" stroke-width="8" fill="none" stroke-linecap="round"/>
</svg>'''


def avatar_sara():
    return '''<svg viewBox="0 0 200 200"><rect width="200" height="200" fill="#ffd6e0"/>
<path d="M30 200 q0 -70 70 -75 q70 5 70 75z" fill="#7c3aed"/>
<path d="M40 110 q-10 -90 60 -90 q70 0 60 90 q-10 40 -20 60 h-80 q-10 -20 -20 -60z" fill="#7a3e1d"/>
<ellipse cx="100" cy="95" rx="45" ry="52" fill="#f6cfae"/>
<path d="M58 80 q40 -50 85 -5 q-30 -10 -85 5z" fill="#7a3e1d"/>
<circle cx="83" cy="98" r="6" fill="#222"/><circle cx="117" cy="98" r="6" fill="#222"/>
<path d="M85 122 q15 12 30 0" stroke="#c2410c" stroke-width="5" fill="none" stroke-linecap="round"/>
<ellipse cx="72" cy="114" rx="9" ry="5" fill="#ff8fa3" opacity=".6"/><ellipse cx="128" cy="114" rx="9" ry="5" fill="#ff8fa3" opacity=".6"/></svg>'''


def guitarra():
    return '''<svg class="prop" viewBox="0 0 300 700"><g transform="rotate(-18 150 350)">
<rect x="135" y="30" width="30" height="330" fill="#6b4226"/><rect x="125" y="0" width="50" height="70" rx="8" fill="#3b2414"/>
<path d="M150 330 c-120 0 -130 110 -70 150 c-70 60 -40 200 70 200 c110 0 140 -140 70 -200 c60 -40 50 -150 -70 -150z" fill="#d97706"/>
<circle cx="150" cy="500" r="42" fill="#3b2414"/><rect x="110" y="600" width="80" height="18" rx="4" fill="#3b2414"/>
<line x1="143" y1="40" x2="143" y2="610" stroke="#eee" stroke-width="2"/><line x1="157" y1="40" x2="157" y2="610" stroke="#eee" stroke-width="2"/></g></svg>'''


PERSONAJES = {"leo": personaje_leo, "voz": lambda **k: personaje_voz()}
PROPS = {"guitarra": guitarra}


def _foco(color):
    """Fondo oscuro con foco cenital de color (estilo reels 'Comenta la palabra')."""
    def f():
        return (f'<defs><radialGradient id="gf{color[1:]}" cx=".5" cy=".42" r=".62"><stop offset="0" stop-color="{color}" stop-opacity=".55"/>'
                f'<stop offset=".55" stop-color="{color}" stop-opacity=".12"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>'
                f'<linearGradient id="hz{color[1:]}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{color}" stop-opacity=".35"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></linearGradient></defs>'
                f'<rect width="{W}" height="{H}" fill="#07070a"/><rect width="{W}" height="{H}" fill="url(#gf{color[1:]})"/>'
                f'<polygon points="{W*.38},0 {W*.62},0 {W*.86},{H*.78} {W*.14},{H*.78}" fill="url(#hz{color[1:]})"/>')
    return f


FONDOS.update({"foco_rojo": _foco("#c8102e"), "foco_ambar": _foco("#d99a2b"), "foco_verde": _foco("#1fbf5a"), "foco_azul": _foco("#2b6fd9")})
