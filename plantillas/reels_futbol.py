"""Piezas de fútbol para reels "Comenta la palabra": futbolista/entrenador 2D plano y fondos de estadio.
Se registra en reels_assets (PERSONAJES: futbolista, entrenador · FONDOS: estadio, estadio_rojo, cesped)."""
import base64
from pathlib import Path
import reels_assets as A

ESC = Path(__file__).resolve().parent.parent / "escudos"


def escudo_uri(k):
    f = ESC / f"{k}.png"
    return "data:image/png;base64," + base64.b64encode(f.read_bytes()).decode() if f.exists() else ""

W, H = A.W, A.H

KITS = {  # camiseta, detalle, short, medias
    "mun": ("#da291c", "#111", "#fff", "#111"), "mci": ("#6cabdd", "#fff", "#fff", "#6cabdd"),
    "liv": ("#c8102e", "#f6eb61", "#c8102e", "#c8102e"), "new": ("#111", "#fff", "#111", "#111"),
    "bre": ("#e30613", "#fff", "#111", "#e30613"), "lee": ("#fff", "#1d428a", "#fff", "#fff"),
    "ars": ("#ef0107", "#fff", "#fff", "#ef0107"), "che": ("#034694", "#fff", "#034694", "#fff"),
    "bar": ("#a50044", "#004d98", "#004d98", "#a50044"), "rma": ("#fff", "#febe10", "#fff", "#fff"),
}

CARAS = {
    "normal": '<circle cx="180" cy="200" r="9"/><circle cx="240" cy="200" r="9"/><path d="M185 250 q25 14 50 0" stroke="#5a2d1c" stroke-width="7" fill="none" stroke-linecap="round"/>',
    "triste": '<circle cx="180" cy="205" r="9"/><circle cx="240" cy="205" r="9"/><path d="M165 180 l28 10 M255 180 l-28 10" stroke="#3a2416" stroke-width="7" stroke-linecap="round"/><path d="M185 262 q25 -16 50 0" stroke="#5a2d1c" stroke-width="7" fill="none" stroke-linecap="round"/>',
    "serio": '<circle cx="180" cy="202" r="9"/><circle cx="240" cy="202" r="9"/><path d="M162 182 h34 M224 182 h34" stroke="#3a2416" stroke-width="8" stroke-linecap="round"/><path d="M190 255 h40" stroke="#5a2d1c" stroke-width="7" stroke-linecap="round"/>',
    "feliz": '<path d="M168 202 q12 -14 24 0 M228 202 q12 -14 24 0" stroke="#111" stroke-width="7" fill="none" stroke-linecap="round"/><path d="M180 240 q30 34 60 0z" fill="#5a2d1c"/>',
    "shock": '<circle cx="180" cy="200" r="12" fill="#fff" stroke="#111" stroke-width="5"/><circle cx="240" cy="200" r="12" fill="#fff" stroke="#111" stroke-width="5"/><ellipse cx="210" cy="258" rx="14" ry="18" fill="#5a2d1c"/>',
}


def _cabeza(piel, pelo, color_pelo, cara, barba):
    p = {"corto": f'<path d="M130 175 q0 -95 80 -95 q80 0 80 95 q-20 -55 -80 -55 q-60 0 -80 55z" fill="{color_pelo}"/>',
         "rapado": f'<path d="M135 165 q5 -80 75 -80 q70 0 75 80 q-25 -40 -75 -40 q-50 0 -75 40z" fill="{color_pelo}" opacity=".55"/>',
         "largo": f'<path d="M125 260 q-20 -180 85 -180 q105 0 85 180 q-10 -110 -85 -120 q-75 10 -85 120z" fill="{color_pelo}"/>',
         "calvo": "", "canoso": f'<path d="M132 190 q-4 -40 14 -60 M288 190 q4 -40 -14 -60" stroke="#ddd" stroke-width="22" fill="none" stroke-linecap="round"/>'}[pelo]
    b = f'<path d="M140 230 q10 80 70 85 q60 -5 70 -85 q-10 40 -70 45 q-60 -5 -70 -45z" fill="{color_pelo}" opacity=".85"/>' if barba else ""
    return (f'<rect x="185" y="285" width="50" height="45" fill="{piel}"/><ellipse cx="210" cy="210" rx="82" ry="98" fill="{piel}"/>'
            f'<ellipse cx="128" cy="215" rx="13" ry="20" fill="{piel}"/><ellipse cx="292" cy="215" rx="13" ry="20" fill="{piel}"/>{b}{p}'
            f'<g fill="#111">{CARAS.get(cara, CARAS["normal"])}</g>')


def futbolista(kit="mun", numero="", piel="#e0ac84", pelo="corto", color_pelo="#3a2416", cara="normal", barba=False,
               balon=False, **_):
    cam, det, sho, med = KITS.get(kit, KITS["mun"])
    c = ['<ellipse cx="210" cy="885" rx="150" ry="20" fill="#000" opacity=".35"/>',
         # piernas, medias y botas
         f'<rect x="150" y="610" width="48" height="250" rx="20" fill="{piel}"/><rect x="222" y="610" width="48" height="250" rx="20" fill="{piel}"/>',
         f'<rect x="146" y="720" width="56" height="140" rx="14" fill="{med}"/><rect x="218" y="720" width="56" height="140" rx="14" fill="{med}"/>',
         '<path d="M140 850 h70 v28 h-82 q0 -28 12 -28z M216 850 h70 q12 0 12 28 h-82z" fill="#111"/>',
         # short
         f'<path d="M135 560 h150 l12 120 h-72 l-15 -40 l-15 40 h-72z" fill="{sho}"/>',
         # brazos
         f'<rect x="78" y="350" width="52" height="250" rx="24" fill="{piel}"/><rect x="290" y="350" width="52" height="250" rx="24" fill="{piel}"/>',
         f'<path d="M70 345 q20 -15 70 -10 l-6 110 h-66z M350 345 q-20 -15 -70 -10 l6 110 h66z" fill="{cam}"/>',
         # camiseta
         f'<path d="M120 330 q90 -30 180 0 l12 260 h-204z" fill="{cam}"/>',
         f'<path d="M180 322 l30 34 l30 -34" fill="none" stroke="{det}" stroke-width="10" stroke-linejoin="round"/>',
         f'<path d="M70 445 h66 M284 445 h66" stroke="{det}" stroke-width="8"/>']
    if kit in ("mun", "mci", "liv", "new", "bre", "lee", "ars", "che", "bar"):
        c.append(f'<image href="{escudo_uri(kit)}" x="232" y="368" width="48" height="48"/>')
    if numero:
        c.append(f'<text x="210" y="520" font-size="110" font-weight="900" text-anchor="middle" fill="{det}" font-family="Arial Black">{numero}</text>')
    c.append(_cabeza(piel, pelo, color_pelo, cara, barba))
    if balon:
        c.append('<g transform="translate(330 820)"><circle r="45" fill="#fff" stroke="#111" stroke-width="5"/>'
                 '<path d="M0 -16 l15 11 l-6 18 h-18 l-6 -18z" fill="#111"/></g>')
    return f'<svg class="personaje" viewBox="-40 0 500 900" overflow="visible">{"".join(c)}</svg>'


def entrenador(abrigo="#1b1f2a", piel="#e8b896", pelo="corto", color_pelo="#4a3626", cara="serio", barba=False, **_):
    c = ['<ellipse cx="210" cy="885" rx="150" ry="20" fill="#000" opacity=".35"/>',
         '<rect x="150" y="600" width="50" height="260" rx="18" fill="#22252e"/><rect x="220" y="600" width="50" height="260" rx="18" fill="#22252e"/>',
         '<path d="M140 850 h70 v28 h-82 q0 -28 12 -28z M216 850 h70 q12 0 12 28 h-82z" fill="#0b0b0b"/>',
         f'<rect x="72" y="345" width="60" height="280" rx="26" fill="{abrigo}"/><rect x="288" y="345" width="60" height="280" rx="26" fill="{abrigo}"/>',
         f'<circle cx="102" cy="630" r="26" fill="{piel}"/><circle cx="318" cy="630" r="26" fill="{piel}"/>',
         f'<path d="M115 330 q95 -30 190 0 l20 360 h-230z" fill="{abrigo}"/>',
         '<path d="M185 322 l25 60 l25 -60z" fill="#fff"/><path d="M205 340 l5 60 l5 -60z" fill="#c8102e"/>',
         '<path d="M210 382 v300" stroke="#000" stroke-width="4" opacity=".4"/>',
         _cabeza(piel, pelo, color_pelo, cara, barba)]
    return f'<svg class="personaje" viewBox="-40 0 500 900" overflow="visible">{"".join(c)}</svg>'


def _estadio(tinte="#1fbf5a", noche=True):
    def f():
        gradas = "".join(
            f'<rect x="0" y="{560 + i * 46}" width="{W}" height="40" fill="#{"1a1d26" if i % 2 else "151821"}"/>'
            + "".join(f'<circle cx="{(j * 37 + i * 19) % W}" cy="{580 + i * 46}" r="9" fill="#{["2b3040", "3a2f3a", "2a3a46"][(i + j) % 3]}"/>' for j in range(30))
            for i in range(8))
        focos = "".join(
            f'<g transform="translate({x} 300)"><rect x="-6" y="0" width="12" height="260" fill="#333"/>'
            f'<rect x="-60" y="-50" width="120" height="60" rx="6" fill="#ddd"/>'
            f'<g fill="#fffbe6">' + "".join(f'<circle cx="{-42 + k * 28}" cy="-20" r="10"/>' for k in range(4)) + '</g></g>'
            f'<polygon points="{x - 60},260 {x + 60},260 {x + 380 * (1 if x < 540 else -1) + 200},1500 {x + 380 * (1 if x < 540 else -1) - 200},1500" fill="#fffbe6" opacity=".06"/>'
            for x in (140, 940))
        lineas = ('<g fill="none" stroke="#fff" stroke-width="6" opacity=".55">'
                  f'<path d="M-200 1920 L330 930 H750 L1280 1920"/><path d="M90 1380 H990"/><ellipse cx="540" cy="1380" rx="230" ry="70"/>'
                  f'<path d="M380 930 v60 h320 v-60"/></g>')
        return (f'<defs><linearGradient id="cielo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#05070d"/><stop offset="1" stop-color="#121826"/></linearGradient>'
                f'<linearGradient id="pasto" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1d6b34"/><stop offset="1" stop-color="#0d3a1c"/></linearGradient>'
                f'<radialGradient id="tin{tinte[1:]}" cx=".5" cy=".55" r=".6"><stop offset="0" stop-color="{tinte}" stop-opacity=".28"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>'
                f'<radialGradient id="vin" cx=".5" cy=".5" r=".75"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".85"/></radialGradient></defs>'
                f'<rect width="{W}" height="{H}" fill="url(#cielo)"/>{gradas}{focos}'
                f'<rect y="930" width="{W}" height="{H - 930}" fill="url(#pasto)"/>'
                + "".join(f'<polygon points="{-400 + i * 260},{H} {200 + i * 70},930 {235 + i * 70},930 {-270 + i * 260},{H}" fill="#fff" opacity=".035"/>' for i in range(0, 12, 2))
                + f'{lineas}<rect width="{W}" height="{H}" fill="url(#tin{tinte[1:]})"/><rect width="{W}" height="{H}" fill="url(#vin)"/>')
    return f


def _cesped():
    rayas = "".join(f'<rect x="0" y="{i * 160}" width="{W}" height="80" fill="#fff" opacity=".04"/>' for i in range(13))
    return (f'<defs><radialGradient id="cfoco" cx=".5" cy=".45" r=".7"><stop offset="0" stop-color="#2f8f4a"/><stop offset="1" stop-color="#06180c"/></radialGradient></defs>'
            f'<rect width="{W}" height="{H}" fill="url(#cfoco)"/>{rayas}'
            '<g fill="none" stroke="#fff" stroke-width="6" opacity=".25"><circle cx="540" cy="960" r="230"/><path d="M0 960 H1080"/></g>')


A.FONDOS.update({"estadio": _estadio("#1fbf5a"), "estadio_rojo": _estadio("#e0102e"), "estadio_ambar": _estadio("#e0a020"), "cesped": _cesped})
A.PERSONAJES.update({"futbolista": futbolista, "entrenador": entrenador})
