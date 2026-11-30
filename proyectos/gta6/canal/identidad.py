"""Foto de perfil y banner de Noches de Vice City (gráficas propias, sin IA).
python identidad.py  -> avatar.png (800x800) y banner.png (2560x1440)"""
import random, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
F = "C:/Windows/Fonts/"
SKY = [(0, (14, 4, 30)), (.45, (70, 14, 86)), (.75, (214, 52, 120)), (1, (255, 150, 90))]

def grad(w, h, stops):
    y = np.linspace(0, 1, h)[:, None]
    out = np.zeros((h, 1, 3))
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        m = (y >= a) & (y <= b)
        t = np.clip((y - a) / max(b - a, 1e-6), 0, 1)
        for i in range(3):
            out[..., i] = np.where(m, ca[i] + (cb[i] - ca[i]) * t, out[..., i])
    return Image.fromarray(np.repeat(out, w, 1).astype("uint8"))

def sol(img, cx, cy, r):
    w, h = img.size
    s = grad(2 * r, 2 * r, [(0, (255, 236, 120)), (.55, (255, 120, 110)), (1, (255, 40, 140))])
    m = Image.new("L", (2 * r, 2 * r), 0); d = ImageDraw.Draw(m)
    d.ellipse((0, 0, 2 * r - 1, 2 * r - 1), 255)
    gap, y = 4, int(r * 1.05)
    while y < 2 * r:  # franjas retro
        d.rectangle((0, y, 2 * r, y + gap), 0); y += gap + int(r * .09); gap += 3
    glow = Image.new("RGB", img.size, 0); ImageDraw.Draw(glow).ellipse((cx - r * 1.25, cy - r * 1.25, cx + r * 1.25, cy + r * 1.25), (255, 70, 140))
    img.paste(ImageChops.screen(img, glow.filter(ImageFilter.GaussianBlur(r * .45))), (0, 0))
    img.paste(s, (cx - r, cy - r), m)

def ciudad(w, base, alto, seed, esc=1.0):
    random.seed(seed)
    capa = Image.new("RGBA", (w, base + 10), 0); d = ImageDraw.Draw(capa)
    x = 0
    while x < w:
        bw = int(random.randint(40, 110) * esc); bh = int(random.uniform(.25, 1) * alto)
        if random.random() < .12: bh = int(alto * 1.25)
        top = base - bh
        d.rectangle((x, top, x + bw, base + 10), (20, 8, 32, 255))
        if bh > alto * .9: d.rectangle((x + bw // 2 - 2, top - int(40 * esc), x + bw // 2 + 2, top), (20, 8, 32, 255))
        for wy in range(top + int(12 * esc), base - 8, int(16 * esc)):
            for wx in range(x + int(8 * esc), x + bw - int(8 * esc), int(14 * esc)):
                if random.random() < .22:
                    c = random.choice([(255, 90, 170), (60, 230, 230), (255, 200, 120)])
                    d.rectangle((wx, wy, wx + int(5 * esc), wy + int(7 * esc)), c + (230,))
        x += bw + int(random.randint(0, 8) * esc)
    return capa

def palmera(d, x, y, h, lado, c=(12, 4, 20)):
    pts = [(x + lado * (h * .08) * (t / 10) ** 2, y - h * t / 10) for t in range(11)]
    for i in range(10):
        d.line([pts[i], pts[i + 1]], c, int(h * .05 * (1 - i / 14)))
    tx, ty = pts[-1]
    for ang, ln in [(-160, 1), (-130, .9), (-100, .7), (-60, .8), (-25, 1), (5, .85), (190, .8)]:
        a = np.radians(ang); L = h * .42 * ln
        hoja = []
        for k in range(13):
            t = k / 12
            px = tx + np.cos(a) * L * t; py = ty + np.sin(a) * L * t + (L * .35) * t * t
            hoja.append((px, py))
        ancho = h * .045
        arriba = [(px, py - ancho * np.sin(np.pi * k / 12)) for k, (px, py) in enumerate(hoja)]
        d.polygon(arriba + hoja[::-1], c)

def agua(img, y0):
    w, h = img.size
    arriba = img.crop((0, 0, w, y0)).transpose(Image.FLIP_TOP_BOTTOM).resize((w, h - y0))
    ref = arriba.filter(ImageFilter.GaussianBlur(6))
    ref = Image.blend(ref, Image.new("RGB", ref.size, (10, 4, 24)), .5)
    d = ImageDraw.Draw(ref)
    random.seed(3)
    for yy in range(0, h - y0, 7):
        d.line((0, yy, w, yy), (10, 4, 24), 2)
    img.paste(ref, (0, y0))
    ImageDraw.Draw(img).line((0, y0, w, y0), (255, 120, 180), 2)

def neon(img, xy, txt, font, color, glow, anchor="mm", borde=0):
    capa = Image.new("RGBA", img.size, 0); d = ImageDraw.Draw(capa)
    d.text(xy, txt, font=font, fill=glow, anchor=anchor, stroke_width=borde + 6, stroke_fill=glow)
    g = capa.filter(ImageFilter.GaussianBlur(font.size * .18))
    img.alpha_composite(g); img.alpha_composite(g)
    d2 = ImageDraw.Draw(img)
    d2.text(xy, txt, font=font, fill=color, anchor=anchor, stroke_width=borde, stroke_fill=(20, 6, 34))

def titulo_grad(img, xy, txt, font, borde):
    """VICE CITY con degradado turquesa→rosa, borde oscuro y brillo."""
    m = Image.new("L", img.size, 0); ImageDraw.Draw(m).text(xy, txt, font=font, fill=255, anchor="mm")
    sombra = Image.new("RGBA", img.size, 0)
    ImageDraw.Draw(sombra).text(xy, txt, font=font, fill=(255, 40, 150, 255), anchor="mm", stroke_width=borde * 3, stroke_fill=(255, 40, 150, 255))
    img.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(font.size * .12)))
    ImageDraw.Draw(img).text(xy, txt, font=font, fill=(20, 6, 34), anchor="mm", stroke_width=borde, stroke_fill=(20, 6, 34))
    bb = m.getbbox()
    g = grad(img.width, bb[3] - bb[1], [(0, (120, 255, 250)), (.5, (255, 255, 255)), (.52, (255, 120, 200)), (1, (255, 40, 140))])
    lienzo = Image.new("RGB", img.size, 0); lienzo.paste(g, (0, bb[1]))
    img.paste(lienzo, (0, 0), m)

def escena(w, h, sol_c, sol_r, base, alto, esc, palmas):
    img = grad(w, h, SKY)
    d = ImageDraw.Draw(img); random.seed(9)
    for _ in range(int(w * h / 9000)):  # estrellas
        x, y = random.randrange(w), random.randrange(int(h * .45))
        d.point((x, y), (255, 255, 255) if random.random() < .5 else (255, 170, 220))
    sol(img, *sol_c, sol_r)
    img = img.convert("RGBA")
    img.alpha_composite(ciudad(w, base, alto * .7, 5, esc * .8).point(lambda v: v * .75), (0, 0))
    img.alpha_composite(ciudad(w, base, alto, 11, esc), (0, 0))
    d = ImageDraw.Draw(img)
    for x, y, hh, lado in palmas: palmera(d, x, y, hh, lado)
    rgb = img.convert("RGB"); agua(rgb, base)
    return rgb.convert("RGBA")

# ---- BANNER 2560x1440 (zona segura central 1546x423: y 508-931)
W, H = 2560, 1440
b = escena(W, H, (1280, 760), 320, 935, 210, 1.3,
           [(330, 1000, 620, 1), (520, 1000, 420, -1), (2230, 1000, 620, -1), (2050, 1000, 430, 1)])
neon(b, (1280, 585), "Noches de", ImageFont.truetype(F + "segoescb.ttf", 110), (255, 235, 250), (255, 60, 170), borde=4)
titulo_grad(b, (1280, 720), "VICE CITY", ImageFont.truetype(F + "impact.ttf", 230), 10)
neon(b, (1280, 865), "GTA 6 TODOS LOS DÍAS", ImageFont.truetype(F + "ariblk.ttf", 44), (255, 255, 255), (40, 220, 230), borde=3)
b.convert("RGB").save("banner.png")

# ---- AVATAR 800x800 (círculo)
A = 800
a = escena(A, A, (400, 520), 230, 600, 150, .9, [(120, 760, 470, 1), (690, 760, 420, -1)])
titulo_grad(a, (400, 380), "VC", ImageFont.truetype(F + "impact.ttf", 330), 12)
neon(a, (400, 175), "Noches de", ImageFont.truetype(F + "segoescb.ttf", 84), (255, 235, 250), (255, 60, 170), borde=4)
a.convert("RGB").save("avatar.png")
print("ok")
