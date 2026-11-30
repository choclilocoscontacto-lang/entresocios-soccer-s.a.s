"""Kit ampliado: persona paramétrica por capas (serie), más fondos y piezas estilo referencias (pilas, emojis).
Se registra sobre reels_assets al importarse."""
import reels_assets as A
from reels_assets import W, H, _estrellas

OJOS = {
    "normal": '<circle cx="170" cy="255" r="14" fill="#1b1b1b"/><circle cx="250" cy="255" r="14" fill="#1b1b1b"/><circle cx="175" cy="250" r="4" fill="#fff"/><circle cx="255" cy="250" r="4" fill="#fff"/>',
    "cansado": '<path d="M150 252 h40 q-20 18 -40 0z M230 252 h40 q-20 18 -40 0z" fill="#1b1b1b"/><path d="M146 252 h48 M226 252 h48" stroke="#1b1b1b" stroke-width="6" stroke-linecap="round"/>',
    "triste": '<path d="M150 255 q20 12 40 0 M230 255 q20 12 40 0" stroke="#1b1b1b" stroke-width="9" fill="none" stroke-linecap="round"/>',
    "feliz": '<path d="M150 262 q20 -22 40 0 M230 262 q20 -22 40 0" stroke="#1b1b1b" stroke-width="10" fill="none" stroke-linecap="round"/>',
    "sorpresa": '<circle cx="170" cy="255" r="20" fill="#fff" stroke="#1b1b1b" stroke-width="6"/><circle cx="250" cy="255" r="20" fill="#fff" stroke="#1b1b1b" stroke-width="6"/><circle cx="170" cy="257" r="8" fill="#1b1b1b"/><circle cx="250" cy="257" r="8" fill="#1b1b1b"/>',
    "miedo": '<circle cx="170" cy="255" r="18" fill="#fff" stroke="#1b1b1b" stroke-width="6"/><circle cx="250" cy="255" r="18" fill="#fff" stroke="#1b1b1b" stroke-width="6"/><circle cx="172" cy="261" r="6" fill="#1b1b1b"/><circle cx="248" cy="261" r="6" fill="#1b1b1b"/>',
    "enfadado": '<circle cx="170" cy="260" r="12" fill="#1b1b1b"/><circle cx="250" cy="260" r="12" fill="#1b1b1b"/>',
    "decidido": '<path d="M152 258 h36 M232 258 h36" stroke="#1b1b1b" stroke-width="12" stroke-linecap="round"/>',
    "enamorado": '<path d="M170 272 l-18 -18 a10 10 0 0 1 18 -12 a10 10 0 0 1 18 12z M250 272 l-18 -18 a10 10 0 0 1 18 -12 a10 10 0 0 1 18 12z" fill="#ff3b6b"/>',
}
OJOS["mueca"] = OJOS["cansado"]
CEJAS = {
    "triste": "M140 222 l45 14 M280 222 l-45 14", "miedo": "M140 225 l45 -14 M280 225 l-45 -14", "enfadado": "M142 218 l45 22 M278 218 l-45 22",
    "decidido": "M142 224 l45 10 M278 224 l-45 10", "sorpresa": "M145 205 q22 -16 45 0 M230 205 q22 -16 45 0", "feliz": "M145 215 q22 -10 45 0 M230 215 q22 -10 45 0",
}
DIENTES = {"podridos": ("#a08a2a", True), "amarillos": ("#e8cf5a", False), "blancos": ("#ffffff", False)}


def _boca(cara, dientes):
    col, huecos = DIENTES.get(dientes, DIENTES["blancos"])
    if cara in ("feliz", "mueca", "enamorado"):
        h = "".join(f'<rect x="{x}" y="327" width="13" height="16" fill="#2a0f0a"/>' for x in (190, 224)) if huecos else ""
        lin = "".join(f'<line x1="{x}" y1="326" x2="{x}" y2="344" stroke="#6b4f12" stroke-width="2" opacity=".7"/>' for x in range(180, 250, 12)) if dientes != "blancos" else ""
        return (f'<path d="M165 320 q45 60 90 0z" fill="#5a1a14"/><path d="M170 321 h80 v22 q-40 6 -80 0z" fill="{col}"/>{lin}{h}')
    return {
        "triste": '<path d="M180 345 q30 -22 60 0" stroke="#5a2a1a" stroke-width="9" fill="none" stroke-linecap="round"/>',
        "cansado": '<path d="M182 342 q28 -8 56 4" stroke="#5a2a1a" stroke-width="9" fill="none" stroke-linecap="round"/>',
        "sorpresa": '<ellipse cx="210" cy="345" rx="22" ry="28" fill="#5a1a14"/>',
        "miedo": '<path d="M178 350 q8 -14 16 0 q8 -14 16 0 q8 -14 16 0 q8 -14 16 0" stroke="#5a2a1a" stroke-width="8" fill="none" stroke-linecap="round"/>',
        "enfadado": '<path d="M178 350 q32 -26 64 0z" fill="#5a1a14"/>',
        "decidido": '<path d="M185 340 q30 10 55 -8" stroke="#5a2a1a" stroke-width="9" fill="none" stroke-linecap="round"/>',
    }.get(cara, '<path d="M185 338 h50" stroke="#5a2a1a" stroke-width="9" stroke-linecap="round"/>')


def _pelo(tipo, col):
    if tipo == "grasa":
        return (f'<path d="M82 250 q-12 -150 128 -160 q140 10 128 160 q-14 -40 -24 -50 l-6 110 q-14 -60 -22 -100 l-14 70 q-10 -50 -16 -80 l-20 60 q-8 -40 -12 -70 l-22 70 q-6 -40 -10 -70 l-24 80 q-6 -50 -12 -90 l-20 100 q-8 -40 -14 -60z" fill="{col}"/>'
                '<path d="M150 110 q40 -14 90 0" stroke="#fff" stroke-width="8" opacity=".35" fill="none" stroke-linecap="round"/>')
    if tipo == "corto":
        return f'<path d="M88 230 q-6 -140 122 -142 q128 2 122 142 q-10 -55 -40 -70 q-82 -26 -164 0 q-30 15 -40 70z" fill="{col}"/>'
    if tipo == "largo":
        return f'<path d="M78 300 q-30 -220 132 -215 q162 -5 132 215 q10 120 -10 260 h-60 q20 -150 0 -330 q-62 -50 -124 0 q-20 180 0 330 h-60 q-20 -140 -10 -260z" fill="{col}"/>'
    if tipo == "calvo":
        return f'<path d="M88 260 q-10 -60 10 -80 v60z M332 260 q10 -60 -10 -80 v60z" fill="{col}"/>'
    return (f'<path d="M85 240 q-20 -130 110 -150 q40 -30 80 0 q90 10 85 140 q-30 -50 -60 -55 q10 30 -10 40 q-20 -45 -60 -45 q0 30 -30 35 q-10 -30 -40 -30 q-20 40 -75 65z" fill="{col}"/>'
            f'<path d="M160 120 q-30 -40 10 -60 M250 105 q20 -45 50 -30" stroke="{col}" stroke-width="18" fill="none" stroke-linecap="round"/>')


def persona(cara="normal", pelo="revuelto", color_pelo="#3a2416", piel="#f1c7a3", palido=False, barba=0, dientes="blancos",
            granos=0, ojeras=0, suciedad=0, barriga=0, ropa="#56607a", tipo_ropa="sudadera", texto_ropa="", gafas=False,
            moscas=False, olor=False, sudor=False, lagrima=False, rubor=False, brillo=False, **_):
    """Persona por capas. La serie empieza con todo al máximo y cada día se quita una capa."""
    if palido:
        piel = "#d8cfa4"
    piel2 = "#c4b98c" if palido else "#e0a98a"
    ancho = 250 + barriga * 55
    x0 = 210 - ancho / 2
    alto = 190 + barriga * 10
    torso = (f'M{x0:.0f} 480 q0 -70 {ancho*.28:.0f} -80 h{ancho*.44:.0f} q{ancho*.28:.0f} 10 {ancho*.28:.0f} 80 '
             f'v{alto} q0 22 -22 22 h-{ancho-44:.0f} q-22 0 -22 -22z')
    c = [f'<ellipse cx="210" cy="880" rx="{150+barriga*30}" ry="22" fill="#000" opacity=".3"/>',
         '<rect x="125" y="640" width="70" height="230" rx="30" fill="#2f3650"/><rect x="225" y="640" width="70" height="230" rx="30" fill="#2f3650"/>',
         '<rect x="110" y="845" width="95" height="38" rx="18" fill="#e5e7eb"/><rect x="215" y="845" width="95" height="38" rx="18" fill="#e5e7eb"/>']
    for bx in (x0 - 52, x0 + ancho - 18):
        manga = ropa if tipo_ropa != "camiseta" else piel
        c.append(f'<rect x="{bx:.0f}" y="440" width="70" height="230" rx="35" fill="{manga}"/><rect x="{bx:.0f}" y="440" width="70" height="90" rx="35" fill="{ropa}"/>'
                 f'<circle cx="{bx+35:.0f}" cy="680" r="34" fill="{piel}"/>')
    c.append(f'<path d="{torso}" fill="{ropa}"/>')
    if barriga:
        c.append(f'<ellipse cx="210" cy="600" rx="{60+barriga*35}" ry="{55+barriga*20}" fill="#000" opacity=".08"/>')
    if tipo_ropa == "camisa":
        c.append('<path d="M170 405 l40 60 l40 -60" fill="#fff"/><line x1="210" y1="465" x2="210" y2="690" stroke="#1f2937" stroke-width="4"/>'
                 + "".join(f'<circle cx="210" cy="{500+i*45}" r="5" fill="#1f2937"/>' for i in range(4)))
    elif tipo_ropa == "sudadera":
        c.append('<path d="M150 400 q60 70 120 0" fill="#000" opacity=".18"/><line x1="180" y1="420" x2="175" y2="500" stroke="#e5e7eb" stroke-width="6"/><line x1="240" y1="420" x2="245" y2="500" stroke="#e5e7eb" stroke-width="6"/>')
    else:
        c.append('<path d="M160 400 q50 40 100 0" fill="none" stroke="#000" stroke-width="6" opacity=".25"/>')
    if texto_ropa:
        c.append(f'<text x="210" y="610" font-size="96" font-weight="900" text-anchor="middle" fill="#fff" font-family="Arial Black">{texto_ropa}</text>')
    for i in range(suciedad * 4):
        c.append(f'<ellipse cx="{x0 + 30 + (i*67) % (ancho-60):.0f}" cy="{470 + (i*53) % 190}" rx="{14 + (i*7) % 16}" ry="{10 + (i*5) % 10}" fill="#7a5a2a" opacity=".55"/>')
    if suciedad >= 3:
        c.append('<path d="M175 520 q20 -30 50 -5 q30 20 5 50 q-30 20 -55 0 q-20 -20 0 -45z" fill="#c2410c" opacity=".55"/>'
                 '<circle cx="250" cy="600" r="7" fill="#d4a24c"/><circle cx="170" cy="640" r="6" fill="#d4a24c"/><circle cx="230" cy="560" r="5" fill="#d4a24c"/>')
    c.append(f'<rect x="180" y="370" width="60" height="50" fill="{piel2}"/>')
    if pelo == "largo":
        c.append(_pelo("largo", color_pelo))
    c.append(f'<ellipse cx="210" cy="270" rx="{125 + barriga*8}" ry="135" fill="{piel}"/>'
             f'<ellipse cx="{82 - barriga*8}" cy="280" rx="20" ry="30" fill="{piel2}"/><ellipse cx="{338 + barriga*8}" cy="280" rx="20" ry="30" fill="{piel2}"/>')
    if barriga >= 2:
        c.append(f'<path d="M120 360 q90 70 180 0 q-10 40 -90 50 q-80 -10 -90 -50z" fill="{piel2}" opacity=".7"/>')
    c.append(_pelo(pelo, color_pelo) if pelo != "largo" else f'<path d="M95 220 q40 -130 230 -40 q-90 -40 -230 40z" fill="{color_pelo}"/>')
    c.append(f'<path d="M210 285 q-14 30 6 34" stroke="{piel2}" stroke-width="8" fill="none" stroke-linecap="round"/>')
    c.append(OJOS.get(cara, OJOS["normal"]))
    if cara in CEJAS:
        c.append(f'<path d="{CEJAS[cara]}" stroke="{color_pelo}" stroke-width="10" fill="none" stroke-linecap="round"/>')
    if ojeras:
        c.append(f'<path d="M148 284 q22 {10+ojeras*6} 44 0 M228 284 q22 {10+ojeras*6} 44 0" stroke="#7a5a8a" stroke-width="{5+ojeras*3}" fill="none" opacity=".75" stroke-linecap="round"/>')
    if gafas:
        c.append('<g fill="none" stroke="#111" stroke-width="9"><rect x="132" y="225" width="78" height="62" rx="12"/><rect x="214" y="225" width="78" height="62" rx="12"/><path d="M210 250 h4 M132 245 l-40 -10 M292 245 l40 -10"/></g>'
                 + ('<path d="M150 235 l40 40 M240 232 l30 30" stroke="#fff" stroke-width="4" opacity=".7"/>' if suciedad else ""))
    c.append(_boca(cara, dientes))
    if barba:
        c.append("".join(f'<circle cx="{142 + (i*37) % 140}" cy="{335 + (i*23) % (40 + barba*25)}" r="{3+barba}" fill="{color_pelo}" opacity=".6"/>' for i in range(18 + barba*16)))
    for i in range(granos * 5):
        c.append(f'<circle cx="{120 + (i*61) % 180}" cy="{190 + (i*43) % 170}" r="{6 + (i % 3)*2}" fill="#e2525c"/><circle cx="{119 + (i*61) % 180}" cy="{188 + (i*43) % 170}" r="2.5" fill="#fff3c4"/>')
    for i in range(suciedad * 3):
        c.append(f'<ellipse cx="{130 + (i*71) % 160}" cy="{200 + (i*37) % 160}" rx="12" ry="7" fill="#6b4a2a" opacity=".4"/>')
    if sudor:
        c.append('<path d="M320 190 q12 25 0 35 q-12 -10 0 -35z M100 230 q10 20 0 28 q-10 -8 0 -28z" fill="#7dd3fc"/>')
    if lagrima:
        c.append('<path d="M168 285 q10 30 0 45 q-10 -15 0 -45z" fill="#7dd3fc"/>')
    if rubor:
        c.append('<ellipse cx="140" cy="310" rx="22" ry="12" fill="#ff7b7b" opacity=".55"/><ellipse cx="280" cy="310" rx="22" ry="12" fill="#ff7b7b" opacity=".55"/>')
    if olor:
        c.append('<g class="olor" fill="none" stroke="#7bc96f" stroke-width="10" stroke-linecap="round" opacity=".8">'
                 '<path d="M10 420 q-25 -30 0 -60 q25 -30 0 -60"/><path d="M410 430 q25 -30 0 -60 q-25 -30 0 -60"/><path d="M30 650 q-25 -30 0 -60"/><path d="M400 660 q25 -30 0 -60"/></g>')
    if moscas:
        c.append("".join(f'<g class="mosca" transform="translate({x} {y})"><ellipse rx="10" ry="8" fill="#111"/><ellipse cx="-7" cy="-9" rx="8" ry="5" fill="#cbd5e1" opacity=".85"/><ellipse cx="7" cy="-9" rx="8" ry="5" fill="#cbd5e1" opacity=".85"/></g>'
                         for x, y in ((60, 120), (360, 90), (400, 300), (30, 330))))
    if brillo:
        c.append('<g fill="#fff8b0">' + "".join(f'<path transform="translate({x} {y})" d="M0 -22 L6 -6 L22 0 L6 6 L0 22 L-6 6 L-22 0 L-6 -6z"/>' for x, y in ((30, 160), (390, 140), (410, 420), (10, 460))) + '</g>')
    return f'<svg class="personaje" viewBox="-40 0 500 900" overflow="visible">{"".join(c)}</svg>'


LEO_D0 = dict(cara="cansado", pelo="grasa", palido=True, barba=2, dientes="podridos", granos=2, ojeras=2, suciedad=3, barriga=2,
              ropa="#9aa0a6", tipo_ropa="camiseta", gafas=True, moscas=True, olor=True)


def _escenario():
    return f'''<defs><radialGradient id="gesc" cx=".5" cy=".35" r=".8"><stop offset="0" stop-color="#1d2340"/><stop offset="1" stop-color="#05060d"/></radialGradient></defs>
<rect width="{W}" height="{H}" fill="url(#gesc)"/>{_estrellas(50, 1100, 11)}
<polygon points="250,0 330,0 600,1500 80,1500" fill="#fff8d6" opacity=".07"/><polygon points="750,0 830,0 1000,1500 480,1500" fill="#fff8d6" opacity=".07"/>
<ellipse cx="540" cy="1520" rx="520" ry="110" fill="#2a2f55"/><ellipse cx="540" cy="1505" rx="470" ry="80" fill="#3a4170"/>'''


def _cancha():
    gente = "".join(f'<circle cx="{20+i*36}" cy="{740+(i%3)*40}" r="12" fill="#{["3b4a8a","7a8bd6","c94f4f"][i%3]}"/>' for i in range(30))
    tablas = "".join(f'<rect x="0" y="{900+i*80}" width="{W}" height="4" fill="#a8703a" opacity=".5"/>' for i in range(13))
    return f'''<rect width="{W}" height="{H}" fill="#0f1530"/>{_estrellas(30, 700, 5)}<rect y="700" width="{W}" height="200" fill="#1b2350"/>{gente}
<rect y="900" width="{W}" height="1020" fill="#c98a4b"/>{tablas}
<path d="M90 1920 v-500 q450 -260 900 0 v500" fill="none" stroke="#fff" stroke-width="10"/>
<g transform="translate(0 260)"><rect x="500" y="420" width="80" height="300" fill="#555"/><rect x="380" y="300" width="320" height="200" fill="#fff" stroke="#333" stroke-width="8"/>
<rect x="480" y="400" width="120" height="80" fill="none" stroke="#e11" stroke-width="6"/><ellipse cx="540" cy="510" rx="70" ry="14" fill="none" stroke="#f97316" stroke-width="10"/></g>'''


def _gimnasio():
    bandas = "".join(f'<rect x="{i*180}" y="1250" width="170" height="670" fill="#262b31"/>' for i in range(0, 7, 2))
    return f'''<rect width="{W}" height="{H}" fill="#3a404a"/><rect x="80" y="200" width="920" height="420" rx="10" fill="#cfd8e3" opacity=".25"/>
<text x="540" y="470" font-size="150" text-anchor="middle" fill="#ffd23f" font-family="Impact,Arial Black" opacity=".85">GYM</text>
<rect y="1250" width="{W}" height="670" fill="#1f2328"/>{bandas}
<g transform="translate(700 980)"><rect x="0" y="80" width="300" height="20" fill="#888"/><rect x="-20" y="30" width="40" height="120" rx="8" fill="#111"/><rect x="280" y="30" width="40" height="120" rx="8" fill="#111"/></g>'''


def _oficina():
    edif = "".join(f'<rect x="{80+i*190}" y="{420-(i%3)*90}" width="150" height="{340+(i%3)*90}" fill="#6b8fb3"/>' for i in range(5))
    return f'''<rect width="{W}" height="{H}" fill="#e8edf3"/><rect x="60" y="200" width="960" height="560" fill="#9fc5e8"/>{edif}
<rect x="60" y="200" width="960" height="560" fill="none" stroke="#cbd5e1" stroke-width="22"/><line x1="540" y1="200" x2="540" y2="760" stroke="#cbd5e1" stroke-width="14"/>
<rect y="1250" width="{W}" height="670" fill="#b9a38a"/><rect x="560" y="1050" width="460" height="40" fill="#8b6b4a"/><rect x="640" y="900" width="260" height="160" rx="10" fill="#222"/>'''


def _clase():
    return f'''<rect width="{W}" height="{H}" fill="#f3e9d2"/><rect x="90" y="220" width="900" height="520" fill="#2f4f3f" stroke="#8b5a2b" stroke-width="22"/>
<rect y="1250" width="{W}" height="670" fill="#c9a77c"/>'''


def _bano():
    az = "".join(f'<rect x="{(i%9)*120}" y="{(i//9)*120}" width="116" height="116" fill="#dbeafe"/>' for i in range(9 * 11))
    return f'''<rect width="{W}" height="{H}" fill="#bfdbfe"/>{az}<rect x="300" y="250" width="480" height="560" rx="30" fill="#e0f2fe" stroke="#94a3b8" stroke-width="16"/>
<rect y="1300" width="{W}" height="620" fill="#e5e7eb"/>{"".join(f'<rect x="{i*120}" y="1300" width="60" height="620" fill="#d1d5db"/>' for i in range(9))}'''


def _tienda():
    est = "".join(f'<rect x="{80 + (i%8)*115}" y="{260 + (i//8)*170}" width="90" height="130" rx="8" fill="{["#ef4444","#22c55e","#3b82f6","#eab308","#a855f7"][i%5]}"/>' for i in range(32))
    return f'''<rect width="{W}" height="{H}" fill="#fef3c7"/>{"".join(f'<rect x="60" y="{390+j*170}" width="960" height="14" fill="#a16207"/>' for j in range(4))}{est}
<rect y="1300" width="{W}" height="620" fill="#e7e5e4"/>{"".join(f'<rect x="{(i%9)*120 + ((i//9)%2)*60}" y="{1300+(i//9)*60}" width="60" height="60" fill="#d6d3d1"/>' for i in range(9*11))}'''


A.FONDOS.update({"escenario": _escenario, "cancha": _cancha, "gimnasio": _gimnasio, "oficina": _oficina, "clase": _clase, "bano": _bano, "tienda": _tienda})
A.PERSONAJES.update({"leo": lambda **k: persona(**{**LEO_D0, **k}), "persona": lambda **k: persona(**k)})


def pila(e, n, ancho=10):
    """Montaña de emojis (como las pilas de balones de la referencia)."""
    filas, quedan, f = [], n, 0
    while quedan > 0:
        k = max(1, ancho - f // 2)
        filas.append(min(k, quedan)); quedan -= k; f += 1
    return "".join(f'<div class="fila">{e * k}</div>' for k in reversed(filas))
