"""Reels verticales animados por código (cuenta de motivación).

  python reels.py hacer motivacion/NOMBRE [--solo-html]
  python reels.py juntar AAAA-MM-DD motivacion/A ...   (copia a salida/motivacion/Dia NN - AAAA-MM-DD/ + _pies_de_post.txt)
  python reels.py lote motivacion/A motivacion/B ...   (varios seguidos; si uno falla, sigue con el resto)

Lee proyectos/motivacion/NOMBRE/guion.json y produce salida/NOMBRE.mp4 (1080x1920, 30 fps) + salida/hoja.jpg.
Pasos: voz edge-tts por escena (tiempos de palabra exactos) -> HTML HyperFrames (fondo, personajes, props,
tarjetas, HUD, subtítulos 1-3 palabras con palabra clave en color) -> render -> mezcla voz + música + efectos.

guion.json:
{
  "voz": "es-ES-AlvaroNeural", "rate": "+10%", "musica": "ruta.mp3" (opcional), "volumen_musica": 0.10,
  "hud": {"desde_escena": 6, "dias": 30, "etiqueta": "ÁNIMO", "pct": 3, "pct_fin": 3},
  "pie": "texto del post",
  "escenas": [{
     "texto": "Este es Leo.",                     # lo que dice la voz
     "fondo": "cuarto|calle|bar|negro|amanecer",
     "personajes": [{"id": "leo", "cara": "triste", "extras": ["ojeras", "barba"], "x": 540, "esc": 1, "entra": false}],
     "props": [{"id": "guitarra", "x": 820, "y": 1250, "w": 260, "en": "guitarra"}],
     "camara": "zoom_in|zoom_out|pan_izq|pan_der|sacudida|fija",
     "sfx": "whoosh",                              # al empezar la escena (sonidos/*.wav)
     "resalta": ["Leo"], "rojo": ["Voz"],          # palabras en amarillo / rojo
     "tarjetas": [{"tipo": "notif|foto|cartel|vs|burst|bocadillo|contador", "en": "palabra" | "t": 0.5, ...}]
  }]
}
"""
import argparse, asyncio, html, json, re, subprocess, sys, unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "plantillas"))
import reels_assets as A  # noqa: E402
import reels_kit as K  # noqa: E402  (registra persona, fondos y pilas)

SONIDOS = RAIZ / "sonidos"
MUSICA_DEF = RAIZ / "proyectos/futbol/barca-villa-raphinha/musica/musica.mp3"
AMARILLO, ROJO = "#ffd23f", "#ff4d6d"


def esc(t):
    return html.escape(str(t), quote=True)


def norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    return re.sub(r"[^a-z0-9ñ]", "", "".join(c for c in w if unicodedata.category(c) != "Mn"))


def run(cmd, **k):
    subprocess.run([str(c) for c in cmd], check=True, **k)


def dur(f):
    return float(subprocess.run(["ffprobe", "-v", "quiet", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                capture_output=True, text=True).stdout)


# ---------------- VOZ ----------------
async def _tts(texto, voz, rate, destino):
    import edge_tts
    com = edge_tts.Communicate(texto, voz, rate=rate, boundary="WordBoundary")
    palabras, audio = [], bytearray()
    async for ch in com.stream():
        if ch["type"] == "audio":
            audio += ch["data"]
        elif ch["type"] == "WordBoundary":
            ini = ch["offset"] / 1e7
            palabras.append([ini, ini + ch["duration"] / 1e7, ch["text"]])
    destino.write_bytes(bytes(audio))
    return palabras


def voz_escenas(g, trab):
    """Una pista por escena recortada al habla (ritmo apretado). Devuelve [(inicio, dur, palabras_abs)]."""
    trab.mkdir(parents=True, exist_ok=True)
    cache = trab / "voz_cache.json"
    previo = json.loads(cache.read_text(encoding="utf-8")) if cache.exists() else {}
    voz, rate = g.get("voz", "es-ES-AlvaroNeural"), g.get("rate", "+10%")
    res, wavs, t = [], [], 0.0
    for i, e in enumerate(g["escenas"]):
        clave = f"{voz}|{rate}|{e['texto']}"
        mp3, wav = trab / f"v{i:02d}.mp3", trab / f"v{i:02d}.wav"
        if previo.get(str(i), {}).get("clave") == clave and wav.exists():
            pal = previo[str(i)]["palabras"]
        else:
            pal = asyncio.run(_tts(e["texto"], voz, rate, mp3))
            a = max(0.0, pal[0][0] - 0.04)
            b = pal[-1][1] + float(e.get("pausa", 0.12))
            run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-ar", "48000", "-ac", "1", wav])
            pal = [[p0 - a, p1 - a, w] for p0, p1, w in pal]
            previo[str(i)] = {"clave": clave, "palabras": pal}
        d = dur(wav)
        res.append((t, d, [[t + p0, t + p1, w] for p0, p1, w in pal]))
        wavs.append(wav)
        t += d
    cache.write_text(json.dumps(previo, ensure_ascii=False), encoding="utf-8")
    lst = trab / "voz.txt"
    lst.write_text("".join(f"file '{w.name}'\n" for w in wavs), encoding="utf-8")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, trab / "voz.wav"])
    return res, t


def tiempo_palabra(palabras, objetivo, defecto):
    o = norm(objetivo)
    for p0, _, w in palabras:
        if norm(w) == o or (o and norm(w).startswith(o)):
            return p0
    return defecto


# ---------------- HTML ----------------
CSS = """
html,body{margin:0;background:#000}
#stage{position:relative;width:1080px;height:1920px;overflow:hidden;background:#000;font-family:"Arial Black","Segoe UI",Arial,sans-serif}
.escena{position:absolute;inset:0;overflow:hidden}
.cam{position:absolute;inset:0;transform-origin:50% 60%}
.fondo{position:absolute;inset:0;width:100%;height:100%}
.pj{position:absolute;transform-origin:50% 100%}
.pj svg,.prop svg{width:100%;height:auto;display:block}
.prop{position:absolute}
.sub{position:absolute;left:40px;right:40px;top:1330px;text-align:center;font-size:104px;line-height:1.05;color:#fff;
     text-transform:uppercase;letter-spacing:-1px;-webkit-text-stroke:14px #111;paint-order:stroke fill;
     text-shadow:0 10px 0 rgba(0,0,0,.45)}
.sub span{display:inline-block;margin:0 10px}
.notif{position:absolute;left:70px;right:70px;background:rgba(255,255,255,.96);border-radius:38px;padding:28px 34px;
       display:flex;gap:26px;align-items:center;box-shadow:0 18px 40px rgba(0,0,0,.45);font-family:"Segoe UI",Arial}
.notif .ico{width:96px;height:96px;border-radius:24px;display:flex;align-items:center;justify-content:center;font-size:58px;flex:none}
.notif b{display:block;font-size:40px;color:#111}.notif span{font-size:38px;color:#444}
.foto{position:absolute;width:330px;background:#fff;padding:18px 18px 70px;box-shadow:0 18px 40px rgba(0,0,0,.5)}
.foto svg{width:100%;display:block}.foto div{position:absolute;left:0;right:0;bottom:12px;text-align:center;font-size:40px;color:#c2185b;font-family:"Segoe Print","Comic Sans MS",cursive;font-weight:700}
.cartel{position:absolute;left:110px;right:110px;top:430px;background:#120a1f;border:10px solid #ff4d6d;border-radius:30px;padding:40px 30px;text-align:center;
        box-shadow:0 0 50px rgba(255,77,109,.6)}
.cartel b{display:block;font-size:92px;color:#ff4d6d;font-family:Impact,"Arial Black";letter-spacing:4px;text-shadow:0 0 22px #ff4d6d}
.cartel span{display:block;font-size:52px;color:#fff;margin-top:14px}
.vs{position:absolute;left:60px;right:60px;top:450px;display:flex;justify-content:space-between;align-items:center}
.vs .op{width:370px;height:400px;border-radius:40px;display:flex;flex-direction:column;align-items:center;justify-content:center;box-shadow:0 18px 40px rgba(0,0,0,.45);border:8px solid #fff}
.vs .op i{font-style:normal;font-size:170px}.vs .op b{font-size:56px;color:#fff;margin-top:10px;text-align:center}.vs .op small{font-size:34px;color:#fff;opacity:.85;font-family:"Segoe UI"}
.vs .x{font-size:90px;color:#fff;-webkit-text-stroke:10px #111;paint-order:stroke fill}
.burst{position:absolute;font-size:130px;color:#fff;font-family:Impact,"Arial Black";-webkit-text-stroke:16px #111;paint-order:stroke fill;transform:rotate(-8deg)}
.burst::before{content:"";position:absolute;inset:-60px -80px;background:#ffd23f;z-index:-1;
  clip-path:polygon(50% 0,61% 30%,95% 12%,74% 42%,100% 55%,70% 64%,82% 98%,52% 76%,25% 100%,32% 66%,0 70%,24% 48%,4% 20%,38% 32%)}
.bocadillo{position:absolute;background:#120a1f;color:#ff4d6d;border:6px solid #ff4d6d;border-radius:40px;padding:30px 40px;font-size:62px;max-width:640px;text-align:center}
.contador{position:absolute;left:0;right:0;text-align:center;font-size:150px;color:#ffd23f;-webkit-text-stroke:16px #111;paint-order:stroke fill}
.contador small{display:block;font-size:64px;color:#fff}
#hud{position:absolute;left:40px;right:40px;top:60px;display:flex;flex-direction:column;gap:10px;z-index:20}
#hud .fila1{display:flex;gap:16px}
.pila{position:absolute;transform:translateX(-50%);text-align:center;line-height:1}.pila .fila{white-space:nowrap}
.pila .num{font-size:96px;color:#fff;-webkit-text-stroke:12px #111;paint-order:stroke fill;margin:8px 0}
.pila .eti{display:inline-block;font-size:34px;color:#111;background:#ffd23f;border-radius:12px;padding:6px 16px;font-family:"Segoe UI";font-weight:800}
.etiqueta{position:absolute;transform:translateX(-50%);font-size:52px;color:#111;border-radius:18px;padding:12px 26px;box-shadow:0 10px 24px rgba(0,0,0,.4);white-space:nowrap}
.curva{position:absolute;left:40px;width:1000px;height:800px}
.emoji{line-height:1;text-align:center}
.sub.arriba{top:250px;font-size:66px;text-transform:none;-webkit-text-stroke:0;color:#cfd3dc;font-family:"Segoe UI",Arial;font-weight:600;text-shadow:0 4px 14px rgba(0,0,0,.8)}
.sub.arriba span.k{color:#fff;font-weight:900}
#hud .caja{background:rgba(15,15,25,.85);border:5px solid #fff;border-radius:22px;padding:6px 20px;color:#fff;display:flex;align-items:center;gap:14px}
#hud .dias{font-size:30px}#hud .dias b{font-size:58px;margin-left:6px}
#hud .barra{flex-direction:column;align-items:stretch;gap:4px}
#hud .barra .top{display:flex;justify-content:space-between;font-size:28px}
#hud .barra .tubo{height:20px;background:#333;border-radius:13px;overflow:hidden}
#hud .barra .lleno{height:100%;background:linear-gradient(90deg,#ff4d6d,#ffd23f);border-radius:13px}
#vineta{position:absolute;inset:0;pointer-events:none;background:radial-gradient(ellipse at center,transparent 55%,rgba(0,0,0,.45));z-index:15}
"""


def tarjeta_html(c, tid):
    t = c["tipo"]
    if t == "notif":
        return (f'<div id="{tid}" class="notif" style="top:{c.get("y", 300)}px"><div class="ico" style="background:{c.get("color", "#25d366")}">{c.get("icono", "💬")}</div>'
                f'<div><b>{esc(c.get("titulo", ""))}</b><span>{esc(c.get("texto", ""))}</span></div></div>')
    if t == "foto":
        return (f'<div id="{tid}" class="foto" style="left:{c.get("x", 70)}px;top:{c.get("y", 300)}px;transform:rotate({c.get("giro", -7)}deg)">'
                f'{A.avatar_sara()}<div>{esc(c.get("texto", ""))}</div></div>')
    if t == "cartel":
        return f'<div id="{tid}" class="cartel"><b>{esc(c.get("titulo", ""))}</b><span>{esc(c.get("texto", ""))}</span></div>'
    if t == "vs":
        a, b = c["a"], c["b"]
        op = lambda o, col: f'<div class="op" style="background:{col}"><i>{o["icono"]}</i><b>{esc(o["texto"])}</b><small>¿MAÑANA?</small></div>'
        return f'<div id="{tid}" class="vs">{op(a, "#3b82f6")}<div class="x">VS</div>{op(b, "#ec4899")}</div>'
    if t == "burst":
        return f'<div id="{tid}" class="burst" style="left:{c.get("x", 300)}px;top:{c.get("y", 500)}px">{esc(c["texto"])}</div>'
    if t == "bocadillo":
        return f'<div id="{tid}" class="bocadillo" style="left:{c.get("x", 200)}px;top:{c.get("y", 380)}px">{esc(c["texto"])}</div>'
    if t == "contador":
        return f'<div id="{tid}" class="contador" style="top:{c.get("y", 380)}px"><span class="num" data-n="{c["n"]}">0</span><small>{esc(c.get("texto", ""))}</small></div>'
    if t == "pila":
        return (f'<div id="{tid}" class="pila" style="left:{c.get("x", 540)}px;top:{c.get("y", 1250)}px;font-size:{int(c.get("tam", 44) * 1.6)}px">'
                f'<div class="eti">{esc(c.get("etiqueta", ""))}</div><div class="num">0</div>{K.pila(c["e"], c["n"], c.get("ancho", 10))}</div>')
    if t == "etiqueta":
        return f'<div id="{tid}" class="etiqueta" style="left:{c.get("x", 540)}px;top:{c.get("y", 600)}px;background:{c.get("color", "#ffd23f")}">{esc(c["texto"])}</div>'
    if t == "curva":
        return (f'<svg id="{tid}" class="curva" viewBox="0 0 1000 800" style="top:{c.get("y", 380)}px">'
                f'<line x1="60" y1="700" x2="960" y2="700" stroke="#fff" stroke-width="4" opacity=".4"/>'
                f'<path class="cu" d="M60 600 C 500 590, 800 520, 960 60" stroke="#22c55e" stroke-width="16" fill="none" stroke-linecap="round"/>'
                f'<path class="cd" d="M60 600 C 400 640, 700 690, 960 698" stroke="#ff4d6d" stroke-width="16" fill="none" stroke-linecap="round"/>'
                f'<text x="950" y="40" font-size="64" fill="#22c55e" text-anchor="end" font-family="Arial Black">{esc(c.get("a", ""))}</text>'
                f'<text x="950" y="660" font-size="64" fill="#ff4d6d" text-anchor="end" font-family="Arial Black">{esc(c.get("b", ""))}</text></svg>')
    raise SystemExit(f"Tarjeta desconocida: {t}")


def grupos_sub(palabras, max_pal=3, max_chars=15):
    gs, cur = [], []
    for p in palabras:
        cur.append(p)
        txt = " ".join(w for _, _, w in cur)
        if len(cur) >= max_pal or len(txt) >= max_chars or re.search(r"[.,!?;:…]$", p[2]):
            gs.append(cur); cur = []
    if cur:
        gs.append(cur)
    return gs


def construir_html(g, voz, total):
    nodos, js, sfx = [], [], []
    hud = g.get("hud")
    for i, (e, (t0, d, pal)) in enumerate(zip(g["escenas"], voz)):
        sid = f"e{i}"
        capas = [A.fondo(e.get("fondo", "negro"))]
        for k, pj in enumerate(e.get("personajes", [])):
            f = A.PERSONAJES[pj["id"]]
            svg = f(**{k2: v for k2, v in pj.items() if k2 not in ("id", "x", "y", "esc", "entra")})
            w = int(580 * pj.get("esc", 1))
            x = pj.get("x", 540) - w // 2
            capas.append(f'<div id="{sid}p{k}" class="pj" style="left:{x}px;top:{pj.get("y", 1740) - int(w * 900 / 420)}px;width:{w}px">{svg}</div>')
            js.append(f"tl.to('#{sid}p{k}',{{scaleY:1.025,duration:.55,yoyo:true,repeat:{max(1, int(d / .55))},ease:'sine.inOut'}},{t0:.3f});")
            if 'class="mosca"' in svg:
                js.append(f"gsap.utils.toArray('#{sid}p{k} .mosca').forEach((m,j)=>tl.to(m,{{x:'+='+(18+j*6),y:'-='+(12+j*4),duration:.18+j*.03,yoyo:true,repeat:{max(1, int(d / .2))},ease:'sine.inOut'}},{t0:.3f}));")
            if 'class="olor"' in svg:
                js.append(f"tl.to('#{sid}p{k} .olor',{{y:-25,opacity:.4,duration:.7,yoyo:true,repeat:{max(1, int(d / .7))}}},{t0:.3f});")
            if pj.get("entra"):
                js.append(f"tl.from('#{sid}p{k}',{{y:500,duration:.35,ease:'back.out(1.6)'}},{t0:.3f});")
        for k, pr in enumerate(e.get("props", [])):
            pid = f"{sid}r{k}"
            dentro = A.PROPS[pr["id"]]() if "id" in pr else f'<div class="emoji" style="font-size:{pr.get("tam", 200)}px">{pr["emoji"]}</div>'
            capas.append(f'<div id="{pid}" class="prop" style="left:{pr.get("x", 700)}px;top:{pr.get("y", 1200)}px;width:{pr.get("w", 260)}px">{dentro}</div>')
            tp = tiempo_palabra(pal, pr["en"], t0) if "en" in pr else t0
            if tp > t0:
                js.append(f"tl.from('#{pid}',{{scale:0,opacity:0,duration:.3,ease:'back.out(2)'}},{tp:.3f});")
                sfx.append((tp, "pop", .5))
        tarj = []
        for k, c in enumerate(e.get("tarjetas", [])):
            tid = f"{sid}t{k}"
            tarj.append(tarjeta_html(c, tid))
            tc = tiempo_palabra(pal, c["en"], t0 + .1) if "en" in c else t0 + float(c.get("t", .1))
            anim = {"notif": "y:-260,opacity:0", "vs": "scale:.3,opacity:0", "foto": "scale:0,rotation:25",
                    "burst": "scale:0", "cartel": "scale:.5,opacity:0", "bocadillo": "scale:0,opacity:0", "contador": "scale:.4,opacity:0", "pila": "opacity:0", "etiqueta": "scale:0", "curva": "opacity:0"}[c["tipo"]]
            js.append(f"tl.from('#{tid}',{{{anim},duration:.32,ease:'back.out(2)'}},{tc:.3f});")
            if c["tipo"] == "pila":
                js.append(f"tl.from('#{tid} .fila',{{scaleY:0,opacity:0,transformOrigin:'50% 100%',duration:.12,stagger:{min(.12, d * .5 / max(1, c['n'] // 8)):.3f},ease:'back.out(2)'}},{tc:.3f});")
                js.append(f"(()=>{{const el=document.querySelector('#{tid} .num'),o={{v:0}};tl.to(o,{{v:{c.get('num', c['n'])},duration:{min(1.5, d * .7):.2f},ease:'power1.out',onUpdate:()=>el.textContent=Math.round(o.v).toLocaleString('es-ES')}},{tc:.3f});}})();")
            if c["tipo"] == "curva":
                js.append(f"['cu','cd'].forEach(k=>{{const pth=document.querySelector('#{tid} .'+k),L=pth.getTotalLength();pth.style.strokeDasharray=L;tl.fromTo(pth,{{strokeDashoffset:L}},{{strokeDashoffset:0,duration:{min(2.5, d * .8):.2f},ease:'power1.in'}},{tc:.3f});}});")
            if c["tipo"] == "contador":
                js.append(f"(()=>{{const el=document.querySelector('#{tid} .num'),o={{v:0}};tl.to(o,{{v:{c['n']},duration:{min(1.2, d * .6):.2f},ease:'power2.out',onUpdate:()=>el.textContent=Math.round(o.v).toLocaleString('es-ES')}},{tc:.3f});}})();")
            sfx.append((tc, c.get("sfx", {"burst": "impacto", "contador": "tic", "vs": "boom"}.get(c["tipo"], "pop")), .55))
        cam = e.get("camara", "zoom_in")
        anim = {"zoom_in": "{scale:1},{scale:1.12", "zoom_out": "{scale:1.14},{scale:1", "pan_izq": "{scale:1.12,x:60},{scale:1.12,x:-60",
                "pan_der": "{scale:1.12,x:-60},{scale:1.12,x:60", "fija": "{scale:1.02},{scale:1.02", "sacudida": "{scale:1.06},{scale:1.1"}[cam]
        js.append(f"tl.fromTo('#{sid} .cam',{anim},duration:{d:.3f},ease:'none'}},{t0:.3f});")
        if cam == "sacudida":
            js.append(f"tl.to('#{sid} .cam',{{x:'+=18',duration:.05,yoyo:true,repeat:7}},{t0:.3f});")
        if e.get("sfx"):
            sfx.append((t0, e["sfx"], .45))
        nodos.append(f'<div id="{sid}" class="clip escena" data-start="{t0:.3f}" data-duration="{d:.3f}" data-track-index="0">'
                     f'<div class="cam">{"".join(capas)}</div>{"".join(tarj)}</div>')
        # subtítulos
        amar = {norm(w) for w in e.get("resalta", [])}
        rojo = {norm(w) for w in e.get("rojo", [])}
        arriba = g.get("subs") == "arriba"
        gs = grupos_sub(pal, 4 if arriba else 3, 24 if arriba else 15)
        for k, gr in enumerate(gs):
            a = gr[0][0]
            b = gs[k + 1][0][0] if k + 1 < len(gs) else t0 + d
            if arriba:
                spans = "".join(f'<span class="{"k" if (norm(w) in amar or norm(w) in rojo or re.search(r"[0-9]", w)) else ""}">{esc(w)}</span>' for _, _, w in gr)
            else:
                spans = "".join(
                    f'<span style="color:{ROJO if norm(w) in rojo else AMARILLO if (norm(w) in amar or re.search(r"[0-9]", w)) else "#fff"}">{esc(w)}</span>'
                    for _, _, w in gr)
            cid = f"{sid}s{k}"
            nodos.append(f'<div id="{cid}" class="clip sub{" arriba" if arriba else ""}" data-start="{a:.3f}" data-duration="{max(.05, b - a):.3f}" data-track-index="3">{spans}</div>')
            js.append(f"tl.from('#{cid}',{{scale:.55,opacity:0,duration:.12,ease:'back.out(3)'}},{a:.3f});")
    if hud:
        h0 = voz[hud.get("desde_escena", 0)][0]
        barras = hud.get("barras") or [{"etiqueta": hud.get("etiqueta", "PROGRESO"), "pct": hud.get("pct", 0), "fin": hud.get("pct_fin")}]
        colores = ["linear-gradient(90deg,#ff4d6d,#ffd23f)", "linear-gradient(90deg,#3b82f6,#22d3ee)", "linear-gradient(90deg,#22c55e,#a3e635)"]
        filas = "".join(
            f'<div class="caja barra"><div class="top"><span>{esc(bb["etiqueta"])}</span><span id="hudp{j}">{bb["pct"]}%</span></div>'
            f'<div class="tubo"><div class="lleno" id="hudl{j}" style="width:{max(bb["pct"], 1)}%;background:{bb.get("color", colores[j % 3])}"></div></div></div>'
            for j, bb in enumerate(barras))
        dinero = f'<div class="caja dias">💰<b>{esc(hud["dinero"])}</b></div>' if "dinero" in hud else ""
        nodos.append(f'<div id="hud" class="clip" data-start="{h0:.3f}" data-duration="{total - h0:.3f}" data-track-index="2">'
                     f'<div class="fila1"><div class="caja dias">📅 DÍA<b>{hud["dias"]}</b></div>{dinero}</div>{filas}</div>')
        js.append(f"tl.from('#hud',{{y:-300,duration:.4,ease:'back.out(1.8)'}},{h0:.3f});")
        sfx.append((h0, "riser", .35))
        for j, bb in enumerate(barras):
            if bb.get("fin") is not None and bb["fin"] != bb["pct"]:
                ht = voz[bb.get("escena", hud.get("sube_escena", len(voz) - 1))][0] + float(bb.get("t", .3))
                js.append(f"(()=>{{const o={{v:{bb['pct']}}};tl.to(o,{{v:{bb['fin']},duration:.8,ease:'power2.out',onUpdate:()=>{{document.getElementById('hudp{j}').textContent=Math.round(o.v)+'%';document.getElementById('hudl{j}').style.width=Math.max(1,o.v)+'%';}}}},{ht:.3f});}})();")
                sfx.append((ht, "dinero", .5))
    doc = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div id="stage" data-composition-id="reel" data-start="0" data-duration="{total:.3f}" data-width="1080" data-height="1920">
{''.join(nodos)}<div id="vineta"></div>
<script src="https://cdn.jsdelivr.net/npm/gsap@3/dist/gsap.min.js"></script>
<script>
const tl = gsap.timeline({{paused:true}});
{chr(10).join(js)}
tl.set({{}},{{}},{total:.3f});
window.__timelines = window.__timelines || {{}}; window.__timelines.reel = tl;
</script></div></body></html>"""
    return doc, sfx


# ---------------- MEZCLA ----------------
def mezclar(g, visual, voz_wav, sfx, total, salida):
    ins, fil, et = ["-i", visual, "-i", voz_wav], ["[1:a]volume=1.0[a0]"], ["[a0]"]
    mus = Path(g["musica"]) if g.get("musica") else MUSICA_DEF
    n = 2
    if mus.exists():
        ins += ["-stream_loop", "-1", "-i", mus]
        v = g.get("volumen_musica", 0.10)
        fil.append(f"[{n}:a]atrim=0:{total:.3f},volume={v},afade=t=out:st={max(0, total - 1.2):.3f}:d=1.2[a{n}]")
        et.append(f"[a{n}]"); n += 1
    for t, nombre, vol in sfx:
        f = SONIDOS / f"{nombre}.wav"
        if not f.exists():
            continue
        ins += ["-i", f]
        ms = int(t * 1000)
        fil.append(f"[{n}:a]volume={vol},adelay={ms}|{ms}[a{n}]")
        et.append(f"[a{n}]"); n += 1
    fil.append(f"{''.join(et)}amix=inputs={len(et)}:duration=first:normalize=0,alimiter=limit=0.95[aout]")
    run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fil), "-map", "0:v", "-map", "[aout]",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", salida])


def hoja(video, destino, total):
    run(["ffmpeg", "-v", "error", "-y", "-i", video, "-vf", f"fps=12/{total:.3f},scale=180:-1,tile=6x2", "-frames:v", "1", destino])


def cmd_hacer(a):
    p = RAIZ / "proyectos" / a.nombre
    g = json.loads((p / "guion.json").read_text(encoding="utf-8"))
    trab, comp, sal = p / "trabajo", p / "composicion", p / "salida"
    for d in (trab, comp, sal):
        d.mkdir(parents=True, exist_ok=True)
    voz, total = voz_escenas(g, trab)
    doc, sfx = construir_html(g, voz, total)
    (comp / "index.html").write_text(doc, encoding="utf-8")
    print(f"HTML listo: {total:.1f} s, {len(g['escenas'])} escenas")
    if a.solo_html:
        return
    visual = trab / "visual.mp4"
    npx = "npx.cmd" if sys.platform == "win32" else "npx"
    run([npx, "hyperframes@0.8.145", "render", "-c", "index.html", "-o", visual], cwd=comp)
    nombre = Path(a.nombre).name
    final = sal / f"{nombre}.mp4"
    mezclar(g, visual, trab / "voz.wav", sfx, total, final)
    hoja(final, sal / "hoja.jpg", total)
    if g.get("pie"):
        (sal / "pie.txt").write_text(g["pie"], encoding="utf-8")
    print(f"Listo: {final}")


def cmd_juntar(a):
    import shutil
    base = RAIZ / "salida" / "motivacion"
    base.mkdir(parents=True, exist_ok=True)
    previas = [x for x in base.glob(f"Dia * - {a.fecha}")]
    dest = previas[0] if previas else base / f"Dia {len(list(base.glob('Dia *'))) + 1:02d} - {a.fecha}"
    dest.mkdir(exist_ok=True)
    for n in a.nombres:
        sal = RAIZ / "proyectos" / n / "salida"
        b = Path(n).name
        shutil.copy2(sal / f"{b}.mp4", dest / f"{b}.mp4")
        if (sal / "pie.txt").exists():
            with open(dest / "_pies_de_post.txt", "a", encoding="utf-8") as f:
                f.write("=== " + b + ".mp4 ===" + chr(10) + (sal / "pie.txt").read_text(encoding="utf-8") + chr(10) * 2)
    print(f"Juntados {len(a.nombres)} en {dest}")


def cmd_lote(a):
    fallos = []
    for n in a.nombres:
        try:
            cmd_hacer(argparse.Namespace(nombre=n, solo_html=False))
        except Exception as ex:  # nunca estancarse: anota y sigue
            fallos.append(f"{n}: {ex}")
    print("Fallaron: " + " | ".join(fallos) if fallos else f"Lote listo: {len(a.nombres)} reels")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    h = sp.add_parser("hacer"); h.add_argument("nombre"); h.add_argument("--solo-html", action="store_true")
    l = sp.add_parser("lote"); l.add_argument("nombres", nargs="+")
    j = sp.add_parser("juntar"); j.add_argument("fecha"); j.add_argument("nombres", nargs="+")
    a = ap.parse_args()
    {"hacer": cmd_hacer, "lote": cmd_lote, "juntar": cmd_juntar}[a.cmd](a)
