"""Synthwave original (sin samples de terceros): python musica_vice.py salida.wav
Secciones (a 100 BPM, 2,4 s por compás): 0-38 intro/intensa · 38-77 tranquila · 77-134 media · 134-192 clímax · 192-211 cierre."""
import sys
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile

SR, BPM = 48000, 100
NEGRA = 60 / BPM
COMP = 4 * NEGRA
rng = np.random.default_rng(7)
NC = 88
N = int(NC * COMP * SR) + SR * 3
hz = lambda m: 440 * 2 ** ((m - 69) / 12)


def filtro(x, f, tipo="low", o=2):
    return sosfilt(butter(o, np.array(f) / (SR / 2) if not np.isscalar(f) else f / (SR / 2), tipo, output="sos"), x)


def sierra(f, n, det=0.0, fase=0.0):
    t = np.arange(n) / SR
    ph = (f * (1 + det) * t + fase) % 1
    y = 2 * ph - 1
    dt = f * (1 + det) / SR  # polyBLEP: sin aliasing áspero
    m = ph < dt
    y[m] -= (2 * (ph[m] / dt) - (ph[m] / dt) ** 2 - 1)
    m = ph > 1 - dt
    z = (ph[m] - 1) / dt
    y[m] -= z ** 2 + 2 * z + 1
    return y


def env(n, a, d, s, r):
    e = np.full(n, s, float)
    a, d, r = [max(1, int(v * SR)) for v in (a, d, r)]
    a = min(a, n)
    e[:a] = np.linspace(0, 1, a)
    k = min(n, a + d)
    e[a:k] = np.linspace(1, s, d)[:k - a]
    r = min(r, n)
    e[-r:] *= np.linspace(1, 0, r)
    return e


def pon(bus, t, y, g=1.0, pan=0.0):
    i = int(t * SR)
    y = y[:max(0, N - i)]
    bus[0, i:i + len(y)] += y * g * np.cos((pan + 1) * np.pi / 4)
    bus[1, i:i + len(y)] += y * g * np.sin((pan + 1) * np.pi / 4)


# Progresión propia en Fa# menor: F#m9 · Dmaj7 · Aadd9 · E6 (y variante con Bm7 en el 8.º compás)
AC = [(42, [57, 61, 64, 68]), (38, [57, 61, 62, 66]), (45, [57, 59, 61, 64]), (40, [56, 59, 61, 64]),
      (42, [57, 61, 64, 68]), (38, [57, 61, 62, 66]), (35, [57, 59, 62, 66]), (40, [56, 59, 61, 64])]
SEC = lambda c: "intro" if c < 4 else "fuerte" if c < 16 else "calma" if c < 32 else "media" if c < 56 else "climax" if c < 80 else "fin"

pad, bajo, arp, lead, bat, caja_rev = (np.zeros((2, N)) for _ in range(6))
n_bombo = int(.35 * SR)
tt = np.arange(n_bombo) / SR
BOMBO = np.sin(2 * np.pi * (48 * tt + 110 / 28 * (1 - np.exp(-28 * tt)))) * np.exp(-9 * tt) + .25 * np.exp(-400 * tt)
n_c = int(.3 * SR)
tc = np.arange(n_c) / SR
CAJA = filtro(rng.standard_normal(n_c), [900, 7500], "band") * np.exp(-13 * tc) * .8 + np.sin(2 * np.pi * 190 * tc) * np.exp(-22 * tc) * .6
n_g = int(.34 * SR)
GATE = filtro(rng.standard_normal(n_g), [500, 5000], "band") * np.linspace(1, .55, n_g) * env(n_g, .004, .02, .9, .03)
HH = filtro(rng.standard_normal(int(.06 * SR)), 8000, "high") * np.exp(-70 * np.arange(int(.06 * SR)) / SR)
OH = filtro(rng.standard_normal(int(.22 * SR)), 7000, "high") * np.exp(-14 * np.arange(int(.22 * SR)) / SR)
golpes = []
MEL = [(0, 73, 1.5), (1.5, 71, .5), (2, 69, 1), (3, 68, 1), (4, 69, 1.5), (5.5, 66, .5), (6, 64, 2),
       (8, 66, 1), (9, 69, 1), (10, 71, 1), (11, 73, 1), (12, 71, 2.5), (14.5, 68, 1.5)]

for c in range(NC):
    s, t0 = SEC(c), c * COMP
    raiz, notas = AC[c % 8]
    n = int((COMP + .5) * SR)
    y = np.zeros(n)
    for m in notas:
        for d in (-.004, 0, .0045):
            y += sierra(hz(m), n, d, rng.random())
    corte = {"intro": 900, "fuerte": 1900, "calma": 800, "media": 1400, "climax": 2400, "fin": 900}[s]
    y = filtro(y, corte) * env(n, .25, .3, .85, .5)
    pon(pad, t0, y, .030, -.25); pon(pad, t0 + .013, y, .030, .25)
    if s != "intro":  # bajo en corcheas/semicorcheas con octava
        pasos = 8 if s in ("calma", "fin") else 16
        for k in range(pasos):
            m = raiz + (12 if pasos == 16 and k % 4 == 2 else 0)
            n2 = int(COMP / pasos * .92 * SR)
            b = sierra(hz(m - 0), n2) + .6 * np.sign(np.sin(2 * np.pi * hz(m) * np.arange(n2) / SR)) * .6 + .6 * sierra(hz(m), n2, .006)
            b = filtro(b, 620 if s != "climax" else 900) * env(n2, .004, .09, .55, .02)
            pon(bajo, t0 + k * COMP / pasos, b, .15)
    if s in ("intro", "fuerte", "media", "climax"):  # arpegio
        esc = [notas[0], notas[2], notas[1] + 12, notas[3], notas[2], notas[0] + 12, notas[3], notas[1] + 12]
        for k in range(16):
            n3 = int(.2 * SR)
            a = sierra(hz(esc[k % 8] + 12), n3) * np.exp(-14 * np.arange(n3) / SR)
            pon(arp, t0 + k * COMP / 16, filtro(a, 3000), .055 if s != "intro" else .04, .5 * np.sin(k))
    if s == "climax" or (s == "fuerte" and c >= 8):  # melodía (4 compases = 16 negras)
        for b0, m, d in MEL:
            if int(b0 // 4) == c % 4:
                n4 = int(d * NEGRA * .95 * SR)
                vib = np.sin(2 * np.pi * 5.2 * np.arange(n4) / SR) * .0028 * np.clip(np.arange(n4) / (.3 * SR), 0, 1)
                ph = np.cumsum(hz(m) * (1 + vib)) / SR
                l = (2 * (ph % 1) - 1) * .6 + np.sin(2 * np.pi * ph) * .5
                pon(lead, t0 + (b0 % 4) * NEGRA, filtro(l, 3200) * env(n4, .02, .15, .75, .08), .075, .08)
    if s in ("fuerte", "media", "climax"):
        for k in range(4):
            pon(bat, t0 + k * NEGRA, BOMBO, .62); golpes.append(t0 + k * NEGRA)
            if k % 2:
                pon(bat, t0 + k * NEGRA, CAJA, .34); pon(caja_rev, t0 + k * NEGRA, GATE, .16, -.2); pon(caja_rev, t0 + k * NEGRA + .011, GATE, .16, .2)
            for q in range(4 if s == "climax" else 2):
                pon(bat, t0 + (k + q / (4 if s == "climax" else 2)) * NEGRA, HH, .10 if q % 2 else .06, .25)
            if s == "climax":
                pon(bat, t0 + (k + .5) * NEGRA, OH, .07, -.25)
        if c % 8 == 7:  # redoble de toms
            for q in range(4):
                nt = int(.3 * SR); ttt = np.arange(nt) / SR
                tom = np.sin(2 * np.pi * (150 - 22 * q) * ttt * (1 - .25 * ttt)) * np.exp(-9 * ttt)
                pon(bat, t0 + (3 + q / 4) * NEGRA, tom, .38, -.6 + .4 * q)
    elif s == "calma" and c % 2 == 0:
        pon(bat, t0, BOMBO, .3)


def eco(bus, t, fb, g):
    out = bus.copy(); d = int(t * SR)
    tap = bus.copy()
    for k in range(1, 5):
        tap = np.roll(tap, d, axis=1)[::-1]; tap[:, :d] = 0
        out += tap * g * fb ** (k - 1)
    return out


def reverb(bus, g, seg=2.2):
    from scipy.signal import fftconvolve
    n = int(seg * SR)
    ir = rng.standard_normal((2, n)) * np.exp(-3.2 * np.arange(n) / SR / seg * 2)
    ir = np.stack([filtro(filtro(i, 5200), 250, "high") for i in ir])
    ir /= np.sqrt((ir ** 2).sum())
    w = np.stack([fftconvolve(bus[k], ir[k])[:N] for k in (0, 1)])
    return bus + w * g


duck = np.ones(N)
n_d = int(.28 * SR); curva = 1 - .6 * (1 - np.linspace(0, 1, n_d) ** .6)
for g in golpes:
    i = int(g * SR); duck[i:i + n_d] = np.minimum(duck[i:i + n_d], curva[:max(0, N - i)])
mez = reverb(pad, .5) * duck + bajo * (.35 + .65 * duck) + reverb(eco(arp, NEGRA * .75, .45, .4), .3) * duck + reverb(eco(lead, NEGRA * .75, .4, .35), .4) + bat + caja_rev
mez = np.stack([filtro(x, 28, "high") for x in mez])
mez = np.tanh(mez / np.percentile(np.abs(mez), 99.7) * .9)
f = int(3 * SR); mez[:, -f:] *= np.linspace(1, 0, f); mez[:, :int(.05 * SR)] *= np.linspace(0, 1, int(.05 * SR))
wavfile.write(sys.argv[1], SR, (mez.T / np.abs(mez).max() * .89 * 32767).astype(np.int16))
print(f"{N / SR:.1f} s")
