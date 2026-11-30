"""
Editor por proyectos: clips + voz en off -> video con gráficas al estilo de estilo.md.

  python editor.py nuevo NOMBRE                       Crea proyectos/NOMBRE/{clips,voz,musica,recortes,salida}
  python editor.py analizar NOMBRE [--vocabulario ""] Transcribe la voz, prepara los clips y genera hojas de contacto
  python editor.py recortar NOMBRE --clip 03.mp4 --t 12.5 --nombre haaland [--caja x,y,w,h]
  python editor.py recortar NOMBRE --imagen foto.jpg --nombre messi [--caja x,y,w,h]
  python editor.py montar NOMBRE                      plan.json -> composicion/index.html (HyperFrames)
  python editor.py render NOMBRE                      Render HyperFrames + mezcla voz/música -> salida/final.mp4
  python editor.py shorts NOMBRE [--archivo shorts2.json --desde 6]                shorts.json -> salida/shorts/short1..5.mp4 (9:16; también al final de render)

El plan (proyectos/NOMBRE/plan.json) lo escribe Claude siguiendo la skill "edicion-video".
"""
import argparse
import html
import hashlib
import re
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote

RAIZ = Path(__file__).resolve().parent
PROYECTOS = RAIZ / "proyectos"
PLANTILLAS = RAIZ / "plantillas"
VIDEO_EXT = {".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v"}
POSICIONES = ("centro", "arriba", "abajo", "izq", "der", "arriba-izq", "arriba-der", "abajo-izq", "abajo-der")
AUDIO_EXT = {".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac", ".mpeg", ".mpga", ".opus", ".wma"}


# ------------------------------------------------------------------ utilidades
def herramienta(nombre):
    ruta = shutil.which(nombre)
    if not ruta:
        sys.exit(f"No se encontró '{nombre}'. Revisa la instalación (README.md).")
    return ruta


def ejecutar(cmd, cwd=None, silencioso=False):
    if not silencioso:
        print(">", " ".join(str(c) for c in cmd))
    subprocess.run([str(c) for c in cmd], cwd=cwd, check=True,
                   stdout=subprocess.DEVNULL if silencioso else None)


def sondear(archivo):
    r = subprocess.run([herramienta("ffprobe"), "-v", "error", "-select_streams", "v:0",
                        "-show_entries", "stream=width,height:stream_side_data=rotation:format=duration",
                        "-of", "json", str(archivo)], capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    s = (d.get("streams") or [{}])[0]
    ancho, alto = s.get("width", 0), s.get("height", 0)
    rot = 0
    for sd in s.get("side_data_list", []) or []:
        rot = abs(int(sd.get("rotation", 0)))
    if rot in (90, 270):
        ancho, alto = alto, ancho
    return {"duracion": float(d["format"]["duration"]), "ancho": ancho, "alto": alto}


def proyecto(nombre, debe_existir=True):
    p = PROYECTOS / nombre
    if debe_existir and not p.exists():
        sys.exit(f"No existe el proyecto '{nombre}'. Créalo con: python editor.py nuevo {nombre}")
    return p


def archivos(carpeta, extensiones):
    return sorted(f for f in carpeta.glob("*") if f.suffix.lower() in extensiones)


# ------------------------------------------------------------------ nuevo
def cmd_nuevo(a):
    p = proyecto(a.nombre, debe_existir=False)
    for sub in ("clips", "voz", "musica", "recortes", "salida"):
        (p / sub).mkdir(parents=True, exist_ok=True)
    print(f"Proyecto creado: {p}")
    print("  clips\\    -> tus clips de video")
    print("  voz\\      -> la voz en off")
    print("  musica\\   -> la canción de fondo")


# ------------------------------------------------------------------ analizar
def cmd_analizar(a):
    p = proyecto(a.nombre)
    trabajo = p / "trabajo"
    hojas = trabajo / "hojas"
    media = p / "composicion" / "media"
    for d in (hojas, media):
        d.mkdir(parents=True, exist_ok=True)
    ffmpeg = herramienta("ffmpeg")

    voces = archivos(p / "voz", AUDIO_EXT)
    if not voces:
        sys.exit("No hay voz en la carpeta voz\\")
    voz = voces[0]
    # Voz normalizada (48 kHz estéreo, -14 LUFS) para la mezcla final
    ejecutar([ffmpeg, "-y", "-loglevel", "error", "-i", voz, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
              "-ar", "48000", "-ac", "2", trabajo / "voz.wav"])

    # Transcripción con tiempos por palabra
    if not (trabajo / "voz.json").exists() or a.retranscribir:
        cmd = [sys.executable, RAIZ / "transcribir.py", trabajo / "voz.wav"]
        if a.vocabulario:
            cmd += ["--vocabulario", a.vocabulario]
        cmd += ["--idioma", a.idioma]
        ejecutar(cmd)

    # Clips: normalizados para HyperFrames (H.264, 30 fps, keyframes frecuentes para búsquedas exactas)
    info = []
    for clip in archivos(p / "clips", VIDEO_EXT):
        s = sondear(clip)
        vertical = s["alto"] > s["ancho"]
        destino = media / (clip.stem + ".mp4")
        if not destino.exists() or destino.stat().st_mtime < clip.stat().st_mtime:
            if vertical:
                # Vertical: centrado sobre el mismo clip desenfocado (como en la referencia)
                vf = ("split[a][b];[a]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
                      "boxblur=40:4,eq=brightness=-0.08[fondo];[b]scale=-2:1080[frente];"
                      "[fondo][frente]overlay=(W-w)/2:0,fps=30,format=yuv420p")
            else:
                vf = ("scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
                      "fps=30,format=yuv420p")
            print(f"Preparando {clip.name} ...")
            ejecutar([ffmpeg, "-y", "-loglevel", "error", "-i", clip, "-filter_complex", vf,
                      "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-g", "15",
                      "-an",  # el sonido original de los clips se elimina: solo suenan voz y música
                      "-movflags", "+faststart", destino])
        # Hoja de contacto: 1 fotograma por segundo (o cada 2 s si es largo), con marca de tiempo
        # Menos fotogramas en clips largos = menos imágenes que revisar (ahorro de créditos)
        paso = 1 if s["duracion"] <= 60 else 2 if s["duracion"] <= 300 else 4
        ejecutar([ffmpeg, "-y", "-loglevel", "error", "-i", destino, "-vf",
                  # select por número de fotograma: la marca de tiempo coincide exactamente con el
                  # fotograma (con fps=1/N se adelantaba 1-2 s)
                  f"select='not(mod(n\\,{30 * paso}))',scale=384:-2,drawtext=text='%{{pts\\:hms}}':x=4:y=4:"
                  "fontsize=18:fontcolor=yellow:box=1:boxcolor=black@0.7:fontfile=C\\\\:/Windows/Fonts/arial.ttf,"
                  "tile=5x4", "-fps_mode", "vfr", hojas / f"{clip.stem}_%02d.jpg"])
        info.append({"clip": clip.name, "media": f"media/{destino.name}", "duracion": round(s["duracion"], 2),
                     "original": f"{s['ancho']}x{s['alto']}", "vertical": vertical})

    (trabajo / "clips.json").write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
    t = json.loads((trabajo / "voz.json").read_text(encoding="utf-8"))
    lineas = [f"[{s['inicio']:7.2f} - {s['fin']:7.2f}] {s['texto']}" for s in t["segmentos"]]
    (trabajo / "transcripcion.txt").write_text("\n".join(lineas), encoding="utf-8")
    print(f"\nVoz: {t['duracion']} s · {len(info)} clips · hojas de contacto en trabajo\\hojas")


# ------------------------------------------------------------------ recortar (rembg)
def cmd_recortar(a):
    # numba (usado por rembg) no puede escribir su caché dentro del Python de la Microsoft Store
    os.environ.setdefault("NUMBA_CACHE_DIR", str(RAIZ / ".cache" / "numba"))
    from PIL import Image
    from rembg import new_session, remove

    p = proyecto(a.nombre)
    temp = p / "trabajo" / "fotograma.png"
    temp.parent.mkdir(parents=True, exist_ok=True)
    if a.clip:
        origen = p / "composicion" / "media" / (Path(a.clip).stem + ".mp4")
        if not origen.exists():
            origen = p / "clips" / a.clip
        ejecutar([herramienta("ffmpeg"), "-y", "-loglevel", "error", "-ss", str(a.t), "-i", origen,
                  "-frames:v", "1", temp])
        img = Image.open(temp)
    else:
        img = Image.open(a.imagen)
    img = img.convert("RGB")
    if a.caja:
        x, y, w, h = (float(v) for v in a.caja.split(","))
        if max(x, y, w, h) <= 1:  # fracciones del fotograma
            x, y, w, h = x * img.width, y * img.height, w * img.width, h * img.height
        img = img.crop((int(x), int(y), int(x + w), int(y + h)))
    sesion = new_session(a.modelo)
    sin_fondo = remove(img, session=sesion, post_process_mask=True)
    caja = sin_fondo.getbbox()
    if caja:
        sin_fondo = sin_fondo.crop(caja)
    destino = p / "recortes" / f"{a.nombre_salida}.png"
    sin_fondo.save(destino)
    print(f"Recorte guardado: {destino} ({sin_fondo.width}x{sin_fondo.height})")


# ------------------------------------------------------------------ montar (plan.json -> HyperFrames)
def esc(t):
    return html.escape(str(t), quote=True)


def texto_con_rojo(texto, rojas, amarillas=None, verdes=None, azules=None):
    lim = lambda xs: {r.lower().strip(".,;:¿?¡!«»") for r in (xs or [])}  # "gélido." == "gélido"
    rojas, amarillas, verdes, azules = lim(rojas), lim(amarillas), lim(verdes), lim(azules)
    out = []
    for w in str(texto).split():
        k = w.lower().strip(".,;:¿?¡!«»")
        out.append(f'<span class="rojo">{esc(w)}</span>' if k in rojas else
                   f'<span class="amarillo">{esc(w)}</span>' if k in amarillas else
                   f'<span class="verde">{esc(w)}</span>' if k in verdes else
                   f'<span class="azul">{esc(w)}</span>' if k in azules else esc(w))
    return " ".join(out)


def inicial_mayus(texto):
    """Primera letra en mayúscula (respeta ¿, ¡, [ y cifras al inicio); el resto queda igual."""
    s = str(texto)
    k = next((k for k, ch in enumerate(s) if ch.isalnum()), None)
    return s if k is None else s[:k] + s[k].upper() + s[k + 1:]


def palabras_neon(texto):
    """Estilo gta: "toca este árbol y [te desmayas]" -> una <span> por palabra; lo que va entre corchetes, en degradado."""
    out, clave = [], False
    for trozo in re.split(r"(\[[^\]]*\])", inicial_mayus(texto)):
        clave = trozo.startswith("[")
        t = trozo.strip("[]").strip()
        if not t:
            continue
        out += [f'<span class="w k">{esc(t)}</span>'] if clave else [f'<span class="w">{esc(w)}</span>' for w in t.split()]
    return " ".join(out)


def pildora(ico, texto, extra=""):
    i = f'<div class="ico">{esc(ico)}</div>' if ico else ""
    return f'<div class="pil {extra}">{i}<div class="lab">{esc(inicial_mayus(texto))}</div></div>'


def estilo_txt(obj):
    """Clases de estilo de texto: mayúsculas y cursiva."""
    return mayus(obj) + (" cursiva" if obj.get("cursiva") else "")


def mayus(obj):
    """Contraste de caja: "mayus": true -> MAYÚSCULAS (golpe fuerte); por defecto minúsculas (acción menor)."""
    return " mayus" if obj.get("mayus") else ""


def con_tema(nodos, plan):
    """Color por contexto: "tema" (verde, azul, dorado, rojo, morado) en una capa tiñe cifras, paneles y barras."""
    temas = {f'id="c{len(plan.get("escenas", [])) + k + 1}"': c["tema"] for k, c in enumerate(plan.get("capas", [])) if c.get("tema")}
    out = []
    for nd in nodos:
        for cid, tm in temas.items():
            if nd.startswith(f"<div {cid} ") and 'class="clip capa ' in nd:
                nd = nd.replace('class="clip capa ', f'class="clip capa tema-{tm} ', 1)
        out.append(nd)
    return out


GRADO_VIDEO = "contrast(1.12) saturate(0.88) brightness(0.92)"
TRANSICIONES = ("flash", "zoom", "destello", "sacudida")


def transicion(js, sel, i, tipo, es_video, enc=1.0):
    """Efecto de entrada de una escena (se suma al corte)."""
    if tipo == "flash":
        js.append(f'tl.fromTo("#flash", {{opacity: 0.9}}, {{opacity: 0, duration: 0.3, ease: "power2.out", '
                  f'immediateRender: false}}, {i:.3f});')
    elif tipo == "zoom":
        js.append(f'tl.fromTo("{sel}", {{scale: {enc * 1.35:.3f}}}, {{scale: {enc:.3f}, duration: 0.45, '
                  f'ease: "expo.out", immediateRender: false}}, {i:.3f});')
    elif tipo == "destello":
        fin = GRADO_VIDEO if es_video else "brightness(1) blur(0px)"
        ini = "brightness(2.4) blur(12px)" if not es_video else f"{GRADO_VIDEO} brightness(2.4) blur(12px)"
        fin = fin if not es_video else f"{GRADO_VIDEO} brightness(1) blur(0px)"
        js.append(f'tl.fromTo("{sel}", {{filter: "{ini}"}}, {{filter: "{fin}", duration: 0.4, ease: "power2.out", '
                  f'immediateRender: false}}, {i:.3f});')
    elif tipo == "sacudida":
        js.append(f'tl.fromTo("{sel}", {{x: -28}}, {{x: 0, duration: 0.45, ease: "elastic.out(1, 0.3)", '
                  f'immediateRender: false}}, {i:.3f});')


def enlazar(origen, destino):
    destino.parent.mkdir(parents=True, exist_ok=True)
    if destino.exists():
        return
    try:
        os.link(origen, destino)
    except OSError:
        shutil.copy2(origen, destino)


def cmd_montar(a, plan=None, archivo="index.html"):
    p = proyecto(a.nombre)
    plan = plan or json.loads((p / "plan.json").read_text(encoding="utf-8"))
    comp = p / "composicion"
    (comp / "media").mkdir(parents=True, exist_ok=True)
    clips = {c["clip"]: c for c in json.loads((p / "trabajo" / "clips.json").read_text(encoding="utf-8"))}
    voz = json.loads((p / "trabajo" / "voz.json").read_text(encoding="utf-8"))
    total = float(plan.get("duracion") or voz["duracion"] + plan.get("cola", 1.0))

    nodos, js, errores = [], [], []
    n = 0

    # Las escenas deben cubrir el video sin huecos ni solapes (si no, se vería negro)
    fin = 0.0
    for k, e in enumerate(sorted(plan["escenas"], key=lambda x: float(x["inicio"])), 1):
        if abs(float(e["inicio"]) - fin) > 0.02:
            errores.append(f"Escena que empieza en {e['inicio']}: hay un hueco/solape (la anterior termina en {fin:.2f})")
        fin = float(e["inicio"]) + float(e["dur"])
    if fin < total - 0.02:
        errores.append(f"Las escenas terminan en {fin:.2f} s pero el video dura {total:.2f} s")

    def ruta_recorte(nombre):
        origen = p / "recortes" / nombre
        if not origen.exists():
            errores.append(f"Falta el recorte {nombre}")
        enlazar(origen, comp / "recortes" / nombre)
        return f"recortes/{esc(nombre)}"

    for e in plan["escenas"]:
        n += 1
        i, d = float(e["inicio"]), float(e["dur"])
        eid = f"e{n}"
        base = f'data-start="{i:.3f}" data-duration="{d:.3f}"'
        tipo = e["tipo"]
        if tipo == "clip":
            c = clips.get(e["src"])
            if not c:
                errores.append(f"Escena {n}: clip desconocido {e['src']}")
                continue
            desde = float(e.get("desde", 0))
            if desde + d > c["duracion"] + 0.05:
                errores.append(f"Escena {n}: {e['src']} dura {c['duracion']} s y se pide hasta {desde + d:.2f} s")
            sonido = "muted"  # nunca se usa el sonido de los clips
            brillo = (f' style="filter:contrast(1.05) saturate(1.1) brightness({float(e["brillo"])})'
                      f'{";transform-origin:" + e["origen"] if e.get("origen") else ""}"') if e.get("brillo") else (
                      f' style="transform-origin:{e["origen"]}"' if e.get("origen") else "")
            sonido = "muted"  # nunca se usa el sonido de los clips
            nodos.append(f'<video id="{eid}" class="clip escena" {base} data-track-index="0" '
                         f'data-media-start="{desde:.3f}" src="{quote(c["media"])}" {sonido} playsinline{brillo}></video>')
            if e.get("credito"):  # fuente pequeña abajo a la derecha (estilo GTA: "Tráiler oficial · Rockstar Games")
                nodos.append(f'<div id="{eid}c" class="clip credito" {base} data-track-index="4">{esc(e["credito"])}</div>')
            # "encuadre": ampliación base (p. ej. 1.34 para tomas 4:3 con franjas negras laterales)
            enc = float(e.get("encuadre", 1))
            tr = e.get("transicion")
            t0 = 0.45 if tr == "zoom" else 0.0  # el acercamiento lento empieza cuando acaba el zoom de entrada
            if e.get("zoom", True) is not False:
                z = e.get("zoom") if isinstance(e.get("zoom"), (int, float)) and e.get("zoom") is not True else 1.06
                js.append(f'tl.fromTo("#{eid}", {{scale: {enc}}}, {{scale: {enc * z:.3f}, duration: {d - t0:.3f}, '
                          f'ease: "none", immediateRender: {"false" if t0 else "true"}}}, {i + t0:.3f});')
            elif enc != 1:
                js.append(f'tl.set("#{eid}", {{scale: {enc}}}, {i:.3f});')
            if tr:
                transicion(js, f"#{eid}", i, tr, True, enc)
            if e.get("foco"):
                f = e["foco"]
                fid = f"{eid}f"
                fi = i + float(f.get("desde", 0))
                fd = float(f.get("dur", d - float(f.get("desde", 0))))
                nodos.append(f'<div id="{fid}" class="clip foco" data-start="{fi:.3f}" data-duration="{fd:.3f}" '
                             f'data-track-index="3" style="--x:{f["x"] * 100:.1f}%;--y:{f["y"] * 100:.1f}%;'
                             f'--r:{f.get("radio", 0.07) * 1920:.0f}px"></div>')
                js.append(f'tl.from("#{fid}", {{opacity: 0, duration: 0.35}}, {fi:.3f});')
        elif tipo == "frase":
            nodos.append(f'<div id="{eid}" class="clip escena cuadricula" {base} data-track-index="0">'
                         f'<div class="frase{estilo_txt(e)}">{texto_con_rojo(e["texto"], e.get("rojo"), e.get("amarillo"), e.get("verde"), e.get("azul"))}</div></div>')
            js.append(f'tl.from("#{eid} .frase", {{opacity: 0, scale: 0.92, filter: "blur(10px)", '
                      f'duration: 0.35, ease: "power2.out"}}, {i:.3f});')
        elif tipo == "dato":
            # Tarjeta de datos estilo Micro: icono/logo en círculo + cifra, entran una a una
            filas = []
            for x in e["items"]:
                ico = f'<img src="{ruta_recorte(x["img"])}">' if x.get("img") else esc(x.get("icono", ""))
                dest = " d-dest" if x.get("destacar") else ""
                filas.append(f'<div class="d-fila"><div class="d-ico">{ico}</div><div class="d-txt{dest}">{esc(x["texto"])}</div></div>')
            tit = f'<div class="d-tit">{esc(e["titulo"])}</div>' if e.get("titulo") else ""
            nodos.append(f'<div id="{eid}" class="clip escena topo dato" {base} data-track-index="0">'
                         f'<div class="d-caja">{tit}{"".join(filas)}</div></div>')
            paso = min(0.9, d * 0.55 / max(1, len(filas)))
            js.append(f'tl.from("#{eid} .d-fila", {{x: -50, opacity: 0, duration: 0.4, stagger: {paso:.2f}, ease: "power2.out"}}, {i + 0.1:.3f});')
        elif tipo == "documento":
            # Papel inclinado sobre curvas de nivel; la frase "resaltar" se marca en amarillo
            cita = esc(e.get("cita", ""))
            r = e.get("resaltar")
            if r and esc(r) in cita:
                cita = cita.replace(esc(r), f'<span class="doc-res"><span class="doc-marca"></span><span class="doc-r">{esc(r)}</span></span>', 1)
            lin = lambda ws: "".join(f'<div class="doc-lin" style="width:{w}%"></div>' for w in ws)
            nodos.append(f'<div id="{eid}" class="clip escena topo doc-esc" {base} data-track-index="0">'
                         f'<div class="doc"><div class="doc-medio">{esc(e.get("medio", ""))}</div>'
                         f'<div class="doc-tit">{esc(e.get("titulo", ""))}</div>{lin((100, 96, 88))}'
                         f'<div class="doc-cita">{cita}</div>{lin((100, 92, 97, 60))}</div></div>')
            rot = e.get("giro", -3)
            js.append(f'tl.fromTo("#{eid} .doc", {{y: 140, opacity: 0, rotation: {rot - 3}}}, {{y: 0, opacity: 1, rotation: {rot}, '
                      f'duration: 0.6, ease: "power3.out", immediateRender: false}}, {i:.3f});')
            js.append(f'tl.to("#{eid} .doc", {{scale: 1.07, duration: {max(0.5, d - 0.6):.2f}, ease: "none"}}, {i + 0.6:.3f});')
            js.append(f'tl.from("#{eid} .doc-marca", {{scaleX: 0, transformOrigin: "0% 50%", duration: 0.6, ease: "power2.inOut"}}, {i + 0.8:.3f});')
        elif tipo == "mapa":
            # Mapa satelital: zoom lento hacia (zx, zy) con pines que aparecen uno a uno
            pines = []
            for q in e.get("pines", []):
                txt = f'<div class="pin-txt">{esc(q["texto"])}</div>' if q.get("texto") else ""
                pines.append(f'<div class="pin" style="left:{q["x"] * 100:.1f}%;top:{q["y"] * 100:.1f}%">{txt}<div class="pin-ico"></div></div>')
            eti = f'<div class="mapa-eti">{esc(e["etiqueta"])}</div>' if e.get("etiqueta") else ""
            zx, zy = e.get("zx", 0.5) * 100, e.get("zy", 0.5) * 100
            nodos.append(f'<div id="{eid}" class="clip escena mapa" {base} data-track-index="0">'
                         f'<div class="mapa-cap" style="transform-origin:{zx:.1f}% {zy:.1f}%"><img src="{ruta_recorte(e["img"])}">{"".join(pines)}</div>{eti}</div>')
            js.append(f'tl.fromTo("#{eid} .mapa-cap", {{scale: {e.get("z0", 1)}}}, {{scale: {e.get("z1", 1.25)}, duration: {d:.3f}, '
                      f'ease: "power1.inOut", immediateRender: true}}, {i:.3f});')
            if pines:
                js.append(f'tl.from("#{eid} .pin", {{y: -40, opacity: 0, duration: 0.35, stagger: 0.3, ease: "back.out(2)"}}, {i + 0.4:.3f});')
            if eti:
                js.append(f'tl.from("#{eid} .mapa-eti", {{x: -30, opacity: 0, duration: 0.35}}, {i + 0.15:.3f});')
        elif tipo == "papel":
            figuras = []
            for k, j in enumerate(e.get("jugadores", [])):
                etiqueta = f'<div class="etiqueta">{esc(j["etiqueta"])}</div>' if j.get("etiqueta") else ""
                sobre = f'<div class="sobre">{esc(j["sobre"])}</div>' if j.get("sobre") else ""
                regla = '<div class="regla"></div>' if j.get("regla") else ""
                regla_txt = f'<div class="regla-txt">{esc(j["regla"])}</div>' if j.get("regla") else ""
                nombre = f'<div class="nombre">{esc(j["nombre"])}</div>' if j.get("nombre") else ""
                figuras.append(f'<div class="figura" id="{eid}j{k}">{etiqueta}{nombre}<div class="cuerpo">'
                               f'<img src="{ruta_recorte(j["img"])}">{sobre}{regla}{regla_txt}</div></div>')
            titulo = f'<div class="papel-titulo">{esc(e["titulo"])}</div>' if e.get("titulo") else ""
            nodos.append(f'<div id="{eid}" class="clip escena papel" {base} data-track-index="0">'
                         f'{titulo}<div class="figuras">{"".join(figuras)}</div></div>')
            js.append(f'tl.from("#{eid} .figura .cuerpo", {{y: 120, opacity: 0, duration: 0.5, '
                      f'stagger: 0.18, ease: "back.out(1.6)"}}, {i + 0.1:.3f});')
            js.append(f'tl.from("#{eid} .etiqueta, #{eid} .nombre, #{eid} .sobre, #{eid} .regla-txt", {{scale: 0, opacity: 0, '
                      f'duration: 0.35, stagger: 0.18, ease: "back.out(2)"}}, {i + 0.45:.3f});')
            js.append(f'tl.from("#{eid} .papel-titulo", {{y: -40, opacity: 0, duration: 0.4}}, {i + 0.1:.3f});')
        elif tipo == "foto":
            # Imagen buscada en internet: fondo desenfocado + foto entera con acercamiento lento + rótulo
            src = ruta_recorte(e["img"])
            bn = " bn" if e.get("bn") else ""
            rotulo = ""
            if e.get("nombre"):
                det = f'<div class="rot-det">{esc(e["detalle"])}</div>' if e.get("detalle") else ""
                rotulo = f'<div class="rotulo"><div class="rot-nom">{esc(e["nombre"])}</div>{det}</div>'
            nodos.append(f'<div id="{eid}" class="clip escena foto{bn}" {base} data-track-index="0">'
                         f'<div class="foto-fondo" style="background-image:url(&quot;{src}&quot;)"></div>'
                         f'<img class="foto-img" src="{src}">{rotulo}</div>')
            js.append(f'tl.fromTo("#{eid} .foto-img", {{scale: 1}}, {{scale: 1.08, duration: {d:.3f}, ease: "none"}}, {i:.3f});')
            if rotulo:
                js.append(f'tl.from("#{eid} .rotulo", {{x: -80, opacity: 0, duration: 0.4, ease: "power3.out"}}, {i + 0.25:.3f});')
        elif tipo == "camiseta":
            # Camiseta de Argentina con dorsal; "numero_final" cambia el número (p. ej. 18 -> 10) a mitad de escena
            n1, n2 = str(e.get("numero", "10")), str(e.get("numero_final", ""))
            nombre = esc(e.get("nombre", ""))
            # "colores": [franja1, franja2, borde, texto]; por defecto Argentina. Barça: ["#a50044", "#004d98", "#0a1f44", "#ffffff"]
            c1, c2, cb, ct = (e.get("colores") or ["#75aadb", "#ffffff", "#0b2a4a", "#0b2a4a"])
            svg = (f'<svg class="camiseta" viewBox="0 0 400 420">'
                   f'<defs><pattern id="rayas{eid}" width="80" height="420" patternUnits="userSpaceOnUse">'
                   f'<rect width="40" height="420" fill="{c1}"/><rect x="40" width="40" height="420" fill="{c2}"/>'
                   f'</pattern></defs>'
                   f'<path d="M120 20 L160 10 Q200 40 240 10 L280 20 L380 80 L340 160 L300 140 L300 410 L100 410 '
                   f'L100 140 L60 160 L20 80 Z" fill="url(#rayas{eid})" stroke="{cb}" stroke-width="6"/>'
                   f'<text class="cam-nom" x="200" y="140" text-anchor="middle" style="fill:{ct}">{nombre}</text>'
                   f'<text class="cam-num n1" x="200" y="320" text-anchor="middle" style="fill:{ct}">{esc(n1)}</text>'
                   + (f'<text class="cam-num n2" x="200" y="320" text-anchor="middle" style="fill:{ct}">{esc(n2)}</text>' if n2 else "")
                   + '</svg>')
            pie = f'<div class="cam-pie">{esc(e["pie"])}</div>' if e.get("pie") else ""
            nodos.append(f'<div id="{eid}" class="clip escena camiseta-esc" {base} data-track-index="0">{svg}{pie}</div>')
            js.append(f'tl.from("#{eid} .camiseta", {{y: 160, rotation: -8, opacity: 0, duration: 0.6, ease: "back.out(1.5)"}}, {i:.3f});')
            if n2:
                m = i + d * 0.5
                js.append(f'tl.set("#{eid} .n2", {{opacity: 0}}, {i:.3f});')
                js.append(f'tl.to("#{eid} .n1", {{opacity: 0, scale: 0.4, transformOrigin: "50% 50%", duration: 0.25}}, {m:.3f});')
                js.append(f'tl.fromTo("#{eid} .n2", {{opacity: 0, scale: 1.8, transformOrigin: "50% 50%"}}, '
                          f'{{opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2)", immediateRender: false}}, {m + 0.2:.3f});')
            if pie:
                js.append(f'tl.from("#{eid} .cam-pie", {{y: 30, opacity: 0, duration: 0.35}}, {i + 0.5:.3f});')
        elif tipo == "tarjetas":
            # Estilo Glooby: imagenes en tarjetas con borde rosa brillante sobre fondo morado; titulo (pildora) y zona (titulo grande)
            items = e.get("items", [])
            h = int(e.get("alto", 560 if len(items) <= 2 else 380))
            cards = "".join(
                f'<div class="tj-item"><div class="tj-card" style="height:{h}px;width:{int(h * float(x.get("ratio", 16 / 9)))}px">'
                f'<img src="{ruta_recorte(x["img"])}"></div>'
                + (f'<div class="pill">{esc(x["eti"])}</div>' if x.get("eti") else "") + '</div>' for x in items)
            tit = f'<div class="tj-tit">{esc(e["titulo"])}</div>' if e.get("titulo") else ""
            zona = f'<div class="tj-zona">{esc(e["zona"])}</div>' if e.get("zona") else ""
            nodos.append(f'<div id="{eid}" class="clip escena tarjetas" {base} data-track-index="0">'
                         f'{tit}<div class="tj-fila">{cards}</div>{zona}</div>')
            js.append(f'tl.from("#{eid} .tj-item", {{y: 70, opacity: 0, scale: 0.9, duration: 0.5, stagger: {min(0.6, d * 0.4 / max(1, len(items))):.2f}, '
                      f'ease: "back.out(1.5)"}}, {i + 0.05:.3f});')
            js.append(f'tl.to("#{eid} .tj-fila", {{scale: 1.05, duration: {d:.3f}, ease: "none"}}, {i:.3f});')
            if tit:
                js.append(f'tl.from("#{eid} .tj-tit", {{y: -30, opacity: 0, duration: 0.4}}, {i:.3f});')
            if zona:
                js.append(f'tl.from("#{eid} .tj-zona", {{scale: 1.4, opacity: 0, filter: "blur(12px)", duration: 0.45, ease: "expo.out"}}, {i + 0.3:.3f});')
        elif tipo == "lamina":
            # Gancho estilo Fútbol Flash: papel crema (o noche) + palabra gigante detrás, recorte con estela,
            # polaroid, número grande con pie, cursiva dorada y etiqueta de precio colgante.
            lado = e.get("lado", "izq")
            h = []
            if e.get("palabra"):
                h.append(f'<div class="lm-pal lm-{e.get("palabra_color", "oscuro")}">{esc(e["palabra"])}</div>')
            if e.get("polaroid"):
                h.append(f'<div class="lm-pol lm-pol-{e.get("polaroid_lado", "der" if lado == "izq" else "izq")}" '
                         f'style="--g:{e.get("giro", -4)}deg"><img src="{ruta_recorte(e["polaroid"])}">'
                         + (f'<div class="lm-pol-pie">{esc(e["polaroid_pie"])}</div>' if e.get("polaroid_pie") else "") + '</div>')
            if e.get("img"):
                alto = int(e.get("alto", 860))
                fant = "".join(f'<img class="lm-fan" style="--k:{k}" src="{ruta_recorte(e["img"])}">' for k in (1, 2, 3, 4)) if e.get("estela") else ""
                h.append(f'<div class="lm-fig lm-{lado}" style="height:{alto}px">{fant}<img class="lm-img" src="{ruta_recorte(e["img"])}"></div>')
            if e.get("numero"):
                h.append(f'<div class="lm-num lm-n-{e.get("numero_lado", "der" if lado == "izq" else "izq")}">'
                         f'<div class="lm-numv lm-{e.get("numero_color", "oscuro")}">{esc(e["numero"])}</div>'
                         + (f'<div class="lm-pie">{esc(e["pie"])}</div>' if e.get("pie") else "") + '</div>')
            elif e.get("pie"):
                h.append(f'<div class="lm-pie lm-pie-solo">{esc(e["pie"])}</div>')
            if e.get("precio"):
                pr = e["precio"]
                h.append(f'<div class="lm-tag lm-tag-{pr.get("color", "oro")}"><div class="lm-cuerda"></div>'
                         f'<div class="lm-tagv">{esc(pr["texto"])}</div><div class="lm-tags">{esc(pr.get("sub", ""))}</div></div>')
            if e.get("cursiva"):
                h.append(f'<div class="lm-cur lm-c-{e.get("cursiva_pos", "abajo-der")}">{esc(e["cursiva"])}</div>')
            if e.get("cita"):
                h.append(f'<div class="lm-cita">{esc(e["cita"])}</div>')
            nodos.append(f'<div id="{eid}" class="clip escena lamina lm-{e.get("fondo", "crema")}" {base} data-track-index="0">{"".join(h)}</div>')
            sx = -1 if lado == "izq" else 1
            js0 = len(js)
            js.append(f'tl.fromTo("#{eid} .lm-pal", {{scale: 1.25, opacity: 0, filter: "blur(14px)"}}, {{scale: 1, opacity: 1, filter: "blur(0px)", duration: 0.45, ease: "expo.out", immediateRender: true}}, {i:.3f});')
            js.append(f'tl.to("#{eid} .lm-pal", {{scale: 1.06, duration: {max(0.5, d - 0.45):.2f}, ease: "none"}}, {i + 0.45:.3f});')
            js.append(f'tl.from("#{eid} .lm-img", {{x: {sx * 700}, duration: 0.55, ease: "power3.out"}}, {i:.3f});')
            js.append(f'tl.fromTo("#{eid} .lm-fig", {{scale: 1}}, {{scale: 1.05, duration: {d:.3f}, ease: "none", immediateRender: true}}, {i:.3f});')
            if e.get("estela"):
                js.append(f'tl.fromTo("#{eid} .lm-fan", {{x: (k) => {sx * 900} + (k + 1) * {sx * 60}, opacity: 0.55}}, '
                          f'{{x: (k) => (k + 1) * {sx * 70}, duration: 0.55, ease: "power3.out", immediateRender: true}}, {i:.3f});')
                js.append(f'tl.to("#{eid} .lm-fan", {{opacity: 0.18, duration: 0.4}}, {i + 0.55:.3f});')
            js.append(f'tl.fromTo("#{eid} .lm-pol", {{y: 500, rotation: -18, opacity: 0}}, {{y: 0, rotation: (k, el) => parseFloat(getComputedStyle(el).getPropertyValue("--g")) || -4, opacity: 1, duration: 0.6, ease: "back.out(1.3)", immediateRender: true}}, {i + 0.05:.3f});')
            js.append(f'tl.from("#{eid} .lm-numv", {{scale: 0.3, opacity: 0, duration: 0.4, ease: "back.out(2)"}}, {i + 0.25:.3f});')
            js.append(f'tl.from("#{eid} .lm-pie", {{opacity: 0, letterSpacing: "2px", duration: 0.5}}, {i + 0.5:.3f});')
            js.append(f'tl.fromTo("#{eid} .lm-tag", {{y: -500, rotation: 14}}, {{y: 0, rotation: 0, duration: 0.9, ease: "elastic.out(1, 0.45)", immediateRender: true}}, {i + 0.2:.3f});')
            js.append(f'tl.from("#{eid} .lm-cur", {{opacity: 0, x: 40, filter: "blur(8px)", duration: 0.5, ease: "power2.out"}}, {i + 0.35:.3f});')
            js.append(f'tl.from("#{eid} .lm-cita", {{opacity: 0, scale: 1.12, filter: "blur(10px)", duration: 0.6, ease: "power2.out"}}, {i + 0.1:.3f});')
            hay = "".join(h)  # solo animar lo que existe (GSAP avisa si el selector no encuentra nada)
            js[js0:] = [l for l in js[js0:] if l.split('"')[1].split(" ")[1].lstrip(".") in hay]
        elif tipo == "imagen":
            nodos.append(f'<div id="{eid}" class="clip escena ficha" {base} data-track-index="0">'
                         f'<img src="{ruta_recorte(e["img"])}"></div>')
            js.append(f'tl.from("#{eid} img", {{y: 60, opacity: 0, duration: 0.45, ease: "power3.out"}}, {i:.3f});')
        elif tipo == "mapa_neon":
            # Tarjeta de mapa con marco neón sobre fondo desenfocado + píldora de lugar y de paso
            pin = f'<div class="gpin" style="left:{e.get("x", .5) * 100:.1f}%;top:{e.get("y", .5) * 100:.1f}%"></div>'
            nodos.append(f'<div id="{eid}" class="clip escena gta-esc" {base} data-track-index="0">'
                         f'<img class="gbg" src="{ruta_recorte(e.get("fondo") or e["img"])}"><div class="gvin"></div>'
                         f'<div class="gcard gmapa"><img src="{ruta_recorte(e["img"])}">{pin}</div>'
                         f'<div class="glug">{pildora("", e["lugar"])}</div>'
                         f'<div class="gpie">{pildora(e.get("ico", ""), e.get("pie", "")) if e.get("pie") else ""}</div></div>')
            js.append(f'tl.from("#{eid} .gcard", {{scale: .75, opacity: 0, y: 60, duration: .4, ease: "back.out(1.5)"}}, {i:.3f});')
            js.append(f'tl.fromTo("#{eid} .gcard img", {{scale: 1}}, {{scale: 1.12, duration: {d:.3f}, ease: "none"}}, {i:.3f});')
            js.append(f'tl.from("#{eid} .gpin", {{scale: 0, duration: .4, ease: "back.out(3)"}}, {i + .5:.3f});')
            js.append(f'tl.from("#{eid} .glug .pil", {{scale: 0, duration: .3, ease: "back.out(2)"}}, {i + .65:.3f});')
            if e.get("pie"):
                js.append(f'tl.from("#{eid} .gpie .pil", {{y: 50, opacity: 0, duration: .3, ease: "back.out(2)"}}, {i + .9:.3f});')
        elif tipo == "comparar":
            # Tres tarjetas verticales numeradas
            cols = "".join(f'<div class="gcard gcol"><img src="{ruta_recorte(x["img"])}" style="object-position:{x.get("foco", "50% 50%")}">'
                           f'<div class="gnum">{k}</div>{pildora("", x["texto"])}</div>' for k, x in enumerate(e["items"], 1))
            nodos.append(f'<div id="{eid}" class="clip escena gta-esc" {base} data-track-index="0">'
                         f'<img class="gbg" src="{ruta_recorte(e["fondo"])}"><div class="gvin"></div>'
                         f'<div class="gtit">{palabras_neon(e["titulo"])}</div><div class="gcols">{cols}</div></div>')
            js.append(f'tl.from("#{eid} .gtit .w", {{y: 36, opacity: 0, duration: .24, stagger: .1, ease: "back.out(2)"}}, {i + .1:.3f});')
            js.append(f'tl.from("#{eid} .gcol", {{y: 160, opacity: 0, rotation: 4, duration: .4, stagger: {e.get("paso", .28)}, ease: "back.out(1.5)"}}, {i + .45:.3f});')
        elif tipo == "resultados":
            filas = "".join(f'<div class="grow{" gwin" if x.get("gana") else ""}"><div>{esc(inicial_mayus(x["texto"]))}<small>{esc(inicial_mayus(x.get("detalle", "")))}</small></div>'
                            f'<b>{esc(x["valor"])}</b></div>' for x in e["items"])
            nodos.append(f'<div id="{eid}" class="clip escena gta-esc" {base} data-track-index="0">'
                         f'<img class="gbg" src="{ruta_recorte(e["fondo"])}"><div class="gvin"></div>'
                         f'<div class="gtit">{palabras_neon(e["titulo"])}</div><div class="grows">{filas}</div></div>')
            js.append(f'tl.from("#{eid} .gtit .w", {{y: 36, opacity: 0, duration: .24, stagger: .1, ease: "back.out(2)"}}, {i + .1:.3f});')
            js.append(f'tl.from("#{eid} .grow", {{x: -120, opacity: 0, duration: .32, stagger: {e.get("paso", .35)}, ease: "back.out(1.4)"}}, {i + .5:.3f});')
        else:
            errores.append(f"Escena {n}: tipo desconocido '{tipo}'")
            continue
        if tipo != "clip" and e.get("transicion"):
            transicion(js, f"#{eid}", i, e["transicion"], False)
        if e.get("transicion") and e["transicion"] not in TRANSICIONES:
            errores.append(f"Escena {n}: transición desconocida '{e['transicion']}' (usa {', '.join(TRANSICIONES)})")

    for c in plan.get("capas", []):
        n += 1
        i, d = float(c["inicio"]), float(c["dur"])
        cid = f"c{n}"
        base = f'data-start="{i:.3f}" data-duration="{d:.3f}"'
        tipo = c["tipo"]
        if tipo == "titulo":
            # Golpe de gancho: texto enorme que entra de golpe con flash. MAYÚSCULAS por defecto.
            c.setdefault("mayus", True)
            nodos.append(f'<div id="{cid}" class="clip capa pos-{c.get("pos", "centro")}" {base} data-track-index="2">'
                         f'<div class="titulo{mayus(c)}">{texto_con_rojo(c["texto"], c.get("rojo"))}</div></div>')
            js.append(f'tl.from("#{cid} .titulo", {{scale: 2.4, opacity: 0, filter: "blur(16px)", duration: 0.35, '
                      f'ease: "expo.out"}}, {i:.3f});')
            transicion(js, "", i, "flash", False)
        elif tipo in ("subtitulo", "cifra"):
            clase = ("cifra" if tipo == "cifra" else "subtitulo") + estilo_txt(c)
            color = " rojo" if c.get("color") == "rojo" else ""
            # Posición en pantalla: centro, arriba, abajo, arriba-izq, arriba-der, abajo-izq, abajo-der, izq, der
            pos = c.get("pos", "centro")
            if pos not in POSICIONES:
                errores.append(f"Capa {n}: posición desconocida '{pos}' (usa {', '.join(POSICIONES)})")
                pos = "centro"
            nodos.append(f'<div id="{cid}" class="clip capa pos-{pos}" {base} data-track-index="2">'
                         f'<div class="{clase}{color}">{texto_con_rojo(c["texto"], c.get("rojo"), c.get("amarillo"), c.get("verde"), c.get("azul"))}</div></div>')
            # Entra desde el lado en el que está colocado
            dx = -50 if "izq" in pos else 50 if "der" in pos else 0
            if tipo == "cifra":
                js.append(f'tl.from("#{cid} .cifra", {{scale: 0.5, x: {dx}, opacity: 0, duration: 0.3, '
                          f'ease: "back.out(2.2)"}}, {i:.3f});')
            elif c.get("maquina"):
                # Texto que se escribe letra a letra (estilo ChilenaTV)
                letras = "".join(f'<span class="mq">{"&nbsp;" if ch == " " else esc(ch)}</span>' for ch in c["texto"])
                nodos[-1] = (f'<div id="{cid}" class="clip capa pos-{pos}" {base} data-track-index="2">'
                             f'<div class="{clase}{color}" style="white-space:nowrap">{letras}</div></div>')
                js.append(f'tl.from("#{cid} .mq", {{opacity: 0, duration: 0.01, stagger: {min(0.045, 0.9 / max(1, len(c["texto"]))):.3f}}}, {i:.3f});')
            else:
                js.append(f'tl.from("#{cid} .subtitulo", {{x: {dx}, y: {0 if dx else 18}, opacity: 0, '
                          f'duration: 0.25, ease: "power2.out"}}, {i:.3f});')
        elif tipo == "barras":
            # Comparación con barras que crecen
            items = c["items"]
            maximo = max(float(x["valor"]) for x in items) or 1
            filas = "".join(
                f'<div class="b-fila"><div class="b-eti">{esc(x["etiqueta"])}</div><div class="b-pista">'
                f'<div class="b-barra{" b-dest" if x.get("destacar") else ""}" style="width:{float(x["valor"]) / maximo * 100:.1f}%"></div></div>'
                f'<div class="b-val">{esc(x.get("texto", x["valor"]))}</div></div>' for x in items)
            tit = f'<div class="b-tit">{esc(c["titulo"])}</div>' if c.get("titulo") else ""
            nodos.append(f'<div id="{cid}" class="clip capa pos-{c.get("pos", "izq")}" {base} data-track-index="2">'
                         f'<div class="panel barras">{tit}{filas}</div></div>')
            js.append(f'tl.from("#{cid} .panel", {{x: -60, opacity: 0, duration: 0.35, ease: "power3.out"}}, {i:.3f});')
            js.append(f'tl.from("#{cid} .b-barra", {{scaleX: 0, transformOrigin: "0% 50%", duration: 0.7, stagger: 0.15, '
                      f'ease: "power3.out"}}, {i + 0.25:.3f});')
            js.append(f'tl.from("#{cid} .b-val", {{opacity: 0, x: -10, duration: 0.3, stagger: 0.15}}, {i + 0.7:.3f});')
        elif tipo == "contador":
            # Número grande que cuenta desde 0 hasta "valor"
            v = float(c["valor"])
            dec = int(c.get("decimales", 0))
            pre, suf = esc(c.get("prefijo", "")), esc(c.get("sufijo", ""))
            eti = (f'<div class="ct-eti{estilo_txt(c)}">{texto_con_rojo(c["etiqueta"], c.get("rojo"), c.get("amarillo"))}</div>'
                   if c.get("etiqueta") else "")
            nodos.append(f'<div id="{cid}" class="clip capa pos-{c.get("pos", "centro")}" {base} data-track-index="2">'
                         f'<div class="contador"><div class="ct-num">{pre}<span class="ct-v">{v:.{dec}f}</span>{suf}</div>{eti}</div></div>')
            js.append(f'(() => {{ const o = {{v: 0}}; const el = document.querySelector("#{cid} .ct-v"); '
                      f'tl.fromTo(o, {{v: 0}}, {{v: {v}, duration: {min(1.2, d * 0.6):.2f}, ease: "power2.out", immediateRender: false, '
                      f'onUpdate: () => {{ el.textContent = o.v.toFixed({dec}); }}}}, {i:.3f}); }})();')
            js.append(f'tl.from("#{cid} .contador", {{scale: 0.6, opacity: 0, duration: 0.3, ease: "back.out(2)"}}, {i:.3f});')
            if eti:
                js.append(f'tl.from("#{cid} .ct-eti", {{y: 20, opacity: 0, duration: 0.3}}, {i + 0.3:.3f});')
        elif tipo == "linea_tiempo":
            hitos = c["hitos"]
            puntos = "".join(
                f'<div class="lt-hito" style="left:{(k + 0.5) / len(hitos) * 100:.1f}%"><div class="lt-anio">{esc(h["anio"])}</div>'
                f'<div class="lt-punto{" lt-dest" if h.get("destacar") else ""}"></div><div class="lt-txt">{esc(h.get("texto", ""))}</div></div>'
                for k, h in enumerate(hitos))
            nodos.append(f'<div id="{cid}" class="clip capa pos-{c.get("pos", "abajo")}" {base} data-track-index="2">'
                         f'<div class="panel lt"><div class="lt-linea"></div>{puntos}</div></div>')
            js.append(f'tl.from("#{cid} .panel", {{opacity: 0, y: 30, duration: 0.3}}, {i:.3f});')
            js.append(f'tl.from("#{cid} .lt-linea", {{scaleX: 0, transformOrigin: "0% 50%", duration: 0.8, ease: "power2.inOut"}}, {i + 0.15:.3f});')
            js.append(f'tl.from("#{cid} .lt-hito", {{scale: 0, opacity: 0, duration: 0.35, stagger: 0.25, ease: "back.out(2)"}}, {i + 0.3:.3f});')
        elif tipo == "post":
            # Publicación / comentario de redes sociales
            av = f'<img class="po-av" src="{ruta_recorte(c["avatar"])}">' if c.get("avatar") else '<div class="po-av"></div>'
            img = f'<img class="po-img" src="{ruta_recorte(c["imagen"])}">' if c.get("imagen") else ""
            nodos.append(f'<div id="{cid}" class="clip capa pos-{c.get("pos", "der")}" {base} data-track-index="2">'
                         f'<div class="post">{img}<div class="po-cab">{av}<div><div class="po-usr">{esc(c["usuario"])}</div>'
                         f'<div class="po-handle">{esc(c.get("handle", ""))}</div></div></div>'
                         f'<div class="po-txt">{esc(c["texto"])}</div></div></div>')
            js.append(f'tl.from("#{cid} .post", {{y: 80, opacity: 0, scale: 0.9, duration: 0.45, ease: "back.out(1.6)"}}, {i:.3f});')
            js.append(f'tl.from("#{cid} .po-txt", {{opacity: 0, x: -20, duration: 0.3}}, {i + 0.5:.3f});')
        elif tipo == "titular":
            # Titular de prensa con marcador rojo que barre la frase resaltada
            txt = esc(c["texto"])
            r = c.get("resaltar")
            if r and esc(r) in txt:
                txt = txt.replace(esc(r), f'<span class="ti-res"><span class="ti-marca"></span><span class="ti-r">{esc(r)}</span></span>', 1)
            nodos.append(f'<div id="{cid}" class="clip capa pos-{c.get("pos", "centro")}" {base} data-track-index="2">'
                         f'<div class="titular"><div class="ti-medio">{esc(c.get("medio", ""))}</div>'
                         f'<div class="ti-txt">{txt}</div></div></div>')
            js.append(f'tl.fromTo("#{cid} .titular", {{scale: 0.85, opacity: 0, rotation: -2}}, {{scale: 1, opacity: 1, rotation: -1, '
                      f'duration: 0.45, ease: "power3.out", immediateRender: false}}, {i:.3f});')
            js.append(f'tl.to("#{cid} .titular", {{scale: 1.05, duration: {max(0.5, d - 0.45):.2f}, ease: "none"}}, {i + 0.45:.3f});')
            js.append(f'tl.from("#{cid} .ti-marca", {{scaleX: 0, transformOrigin: "0% 50%", duration: 0.5, ease: "power2.inOut"}}, {i + 0.6:.3f});')
        elif tipo == "etiqueta":
            # Estilo Glooby: pildora con linea fina hasta un punto del fotograma (x,y = pildora; px,py = punto senalado)
            x, y = float(c["x"]) * 1920, float(c["y"]) * 1080
            px, py = float(c.get("px", c["x"])) * 1920, float(c.get("py", c["y"])) * 1080
            nodos.append(f'<div id="{cid}" class="clip capa etq" {base} data-track-index="3">'
                         f'<svg viewBox="0 0 1920 1080"><line class="etq-l" x1="{x:.0f}" y1="{y:.0f}" x2="{px:.0f}" y2="{py:.0f}" '
                         f'stroke="#ffd0ec" stroke-width="3"/><circle class="etq-p" cx="{px:.0f}" cy="{py:.0f}" r="9" fill="#fff" '
                         f'stroke="#ff86cf" stroke-width="4"/></svg><div class="pill" style="left:{x:.0f}px;top:{y:.0f}px">{esc(c["texto"])}</div></div>')
            js.append(f'tl.from("#{cid} .etq-p", {{scale: 0, transformOrigin: "50% 50%", duration: 0.25}}, {i:.3f});')
            js.append(f'tl.from("#{cid} .etq-l", {{opacity: 0, duration: 0.3}}, {i + 0.1:.3f});')
            js.append(f'tl.from("#{cid} .pill", {{scale: 0.6, opacity: 0, duration: 0.3, ease: "back.out(2)"}}, {i + 0.2:.3f});')
        elif tipo == "inserto":
            # Estilo Glooby: imagen enmarcada (borde rosa) en una esquina, con pildora encima
            eti = f'<div class="pill">{esc(c["eti"])}</div>' if c.get("eti") else ""
            nodos.append(f'<div id="{cid}" class="clip capa pos-{c.get("pos", "der")}" {base} data-track-index="2">'
                         f'<div class="inserto">{eti}<div class="tj-card"><img src="{ruta_recorte(c["img"])}"></div></div></div>')
            js.append(f'tl.from("#{cid} .inserto", {{x: 60, opacity: 0, scale: 0.92, duration: 0.4, ease: "power3.out"}}, {i:.3f});')
        elif tipo == "rotulo":
            # Estilo Glooby: rotulo abajo-izq al cambiar de juego/fuente (pildora fecha + titulo + subtitulo)
            pil = f'<div class="pill">{esc(c["fecha"])}</div>' if c.get("fecha") else ""
            sub = f'<div class="rj-sub">{esc(c["sub"])}</div>' if c.get("sub") else ""
            nodos.append(f'<div id="{cid}" class="clip capa" {base} data-track-index="3"><div class="rot-juego">{pil}'
                         f'<div class="rj-caja"><div class="rj-tit">{esc(c["texto"])}</div>{sub}</div></div></div>')
            js.append(f'tl.from("#{cid} .rot-juego > *", {{x: -50, opacity: 0, duration: 0.35, stagger: 0.1, ease: "power3.out"}}, {i:.3f});')
        elif tipo == "capitulo":
            # Estilo Glooby: barra fina de progreso de la seccion arriba-izq durante el b-roll
            nodos.append(f'<div id="{cid}" class="clip capa" {base} data-track-index="3"><div class="cap-bar"><div class="pill">'
                         f'{esc(c["texto"])}</div><div class="cap-pista"><div class="cap-lleno"></div></div></div></div>')
            js.append(f'tl.fromTo("#{cid} .cap-lleno", {{scaleX: {c.get("p0", 0)}}}, {{scaleX: {c.get("p1", 1)}, duration: {d:.3f}, ease: "none", immediateRender: true}}, {i:.3f});')
            js.append(f'tl.from("#{cid} .cap-bar", {{opacity: 0, y: -15, duration: 0.3}}, {i:.3f});')
        elif tipo == "marcador":
            nodos.append(f'<div id="{cid}" class="clip capa" {base} data-track-index="3">'
                         f'<div class="marcador" style="left:{c["x"] * 100:.1f}%;top:{c["y"] * 100:.1f}%">'
                         f'<div class="m-txt">{esc(c["texto"])}</div><div class="m-tri"></div>'
                         f'<div class="m-elipse"></div></div></div>')
            js.append(f'tl.from("#{cid} .marcador > *", {{y: -20, opacity: 0, duration: 0.3, stagger: 0.08}}, {i:.3f});')
        elif tipo == "texto":
            # Texto dinámico estilo gta: entra palabra por palabra; [entre corchetes] en degradado rosa-lila
            pos = c.get("pos", "abajo")
            tam = f' style="font-size:{c["tam"]}px"' if c.get("tam") else ""
            nodos.append(f'<div id="{cid}" class="clip capa pos-{pos}" {base} data-track-index="2">'
                         f'<div class="gtxt"{tam}>{palabras_neon(c["texto"])}</div></div>')
            k = max(1, len(re.findall(r"\[[^\]]*\]|\S+", c["texto"])))
            js.append(f'tl.from("#{cid} .w", {{y: 34, scale: .8, opacity: 0, duration: .22, '
                      f'stagger: {min(.12, d * .45 / k):.3f}, ease: "back.out(2)"}}, {i:.3f});')
            js.append(f'tl.to("#{cid} .gtxt", {{opacity: 0, y: -16, duration: .15}}, {i + d - .15:.3f});')
        elif tipo == "pildoras":
            pos = c.get("pos", "izq")
            tit = f'<div class="gtxt gl">{palabras_neon(c["titulo"])}</div>' if c.get("titulo") else ""
            nodos.append(f'<div id="{cid}" class="clip capa pos-{pos}" {base} data-track-index="2"><div>{tit}'
                         + "".join(pildora(x[0], x[1]) for x in c["items"]) + '</div></div>')
            if tit:
                js.append(f'tl.from("#{cid} .w", {{y: 34, opacity: 0, duration: .22, stagger: .1, ease: "back.out(2)"}}, {i:.3f});')
            lado = 60 if "der" in pos else -60
            for k in range(len(c["items"])):
                ti = c["tiempos"][k] if c.get("tiempos") else i + .35 + .35 * k
                js.append(f'tl.from("#{cid} .pil:nth-of-type({k + (2 if tit else 1)})", {{x: {lado}, opacity: 0, duration: .28, '
                          f'ease: "back.out(1.8)"}}, {ti:.3f});')
        elif tipo == "decision":
            ops = "".join(pildora(x[0], x[1]) for x in c["items"])
            nodos.append(f'<div id="{cid}" class="clip capa" {base} data-track-index="2"><div class="gbar"><i></i></div>'
                         f'<div class="gtit">{palabras_neon(c["titulo"])}</div><div class="gops">{ops}</div></div>')
            js.append(f'tl.fromTo("#{cid} .gbar i", {{scaleX: 1}}, {{scaleX: .08, duration: {d:.3f}, ease: "none"}}, {i:.3f});')
            js.append(f'tl.from("#{cid} .gtit .w", {{y: 36, opacity: 0, duration: .22, stagger: .1, ease: "back.out(2)"}}, {i:.3f});')
            js.append(f'tl.from("#{cid} .pil", {{y: 60, opacity: 0, duration: .28, stagger: .22, ease: "back.out(1.8)"}}, {i + .4:.3f});')
        elif tipo == "minimapa":
            nodos.append(f'<div id="{cid}" class="clip capa" {base} data-track-index="2"><div class="gcard gmini">'
                         f'<img src="{ruta_recorte(c["img"])}"><div class="gpin" style="left:{c.get("x", .5) * 100:.1f}%;top:{c.get("y", .5) * 100:.1f}%"></div></div>'
                         f'<div class="gminil">{pildora(c.get("ico", ""), c["lugar"])}</div></div>')
            js.append(f'tl.from("#{cid} .gmini", {{x: 120, opacity: 0, duration: .35, ease: "back.out(1.5)"}}, {i:.3f});')
            js.append(f'tl.from("#{cid} .gpin", {{scale: 0, duration: .35, ease: "back.out(3)"}}, {i + .35:.3f});')
            js.append(f'tl.from("#{cid} .pil", {{y: 30, opacity: 0, duration: .25}}, {i + .45:.3f});')
        else:
            errores.append(f"Capa {n}: tipo desconocido '{tipo}'")

    if errores:
        print("\n".join("ERROR: " + e for e in errores))
        sys.exit(1)

    plantilla = (PLANTILLAS / "montaje.html").read_text(encoding="utf-8")
    if plan.get("estilo"):  # estilo visual del canal (p. ej. "micro": fondo de curvas de nivel)
        enlazar(PLANTILLAS / "topo.png", comp / "topo.png")
    salida = (plantilla.replace("{{TOTAL}}", f"{total:.3f}").replace("{{ESTILO}}", plan.get("estilo", "futbol"))
              .replace("{{NODOS}}", "\n  ".join(nodos))
              .replace("{{JS}}", "\n    ".join(js)))
    (comp / archivo).write_text(salida, encoding="utf-8")
    print(f"Composición: {comp / archivo} · {total:.1f} s · {len(plan['escenas'])} escenas · "
          f"{len(plan.get('capas', []))} capas")


# ------------------------------------------------------------------ render
PARTE_SEG = 150  # el render va por partes: si una falla, solo se repite esa parte


def cortes_render(plan, total):
    """Puntos de corte cada ~PARTE_SEG s, en el inicio de una escena y sin capas que crucen el corte."""
    inicios = sorted(float(e["inicio"]) for e in plan["escenas"])
    capas = [(float(c["inicio"]), float(c["inicio"]) + float(c["dur"])) for c in plan.get("capas", [])]
    libres = [x for x in inicios if x > 1 and not any(i < x < f for i, f in capas)]
    cortes, objetivo = [0.0], PARTE_SEG
    while objetivo < total - 30:
        candidatos = [x for x in libres if cortes[-1] + 30 < x < total - 30]
        if not candidatos:
            break
        c = min(candidatos, key=lambda x: abs(x - objetivo))
        cortes.append(round(round(c * 30) / 30, 4))
        objetivo = c + PARTE_SEG
    return cortes + [total]


def sub_plan(plan, a, b):
    """Escenas y capas que empiezan en [a, b), desplazadas a 0, cubriendo exactamente b - a."""
    dur = round(b - a, 4)
    esc_ = [dict(e, inicio=round(float(e["inicio"]) - a, 4)) for e in plan["escenas"] if a - 0.02 <= float(e["inicio"]) < b - 0.02]
    esc_.sort(key=lambda e: e["inicio"])
    esc_[0]["dur"] = round(float(esc_[0]["dur"]) + esc_[0]["inicio"], 4)
    esc_[0]["inicio"] = 0.0
    esc_[-1]["dur"] = round(dur - esc_[-1]["inicio"], 4)
    capas = [dict(c, inicio=round(float(c["inicio"]) - a, 4)) for c in plan.get("capas", []) if a <= float(c["inicio"]) < b]
    return {k: v for k, v in plan.items() if k not in ("escenas", "capas", "sonidos", "musica")} | {
        "duracion": dur, "escenas": esc_, "capas": capas}


def cmd_render(a):
    p = proyecto(a.nombre)
    comp = p / "composicion"
    plan = json.loads((p / "plan.json").read_text(encoding="utf-8"))
    (p / "salida").mkdir(exist_ok=True)
    visual = p / "trabajo" / "visual.mp4"
    partes = p / "trabajo" / "partes"
    partes.mkdir(exist_ok=True)
    npx = herramienta("npx")
    total = float(plan.get("duracion"))
    cortes = cortes_render(plan, total)
    lista = []
    for k in range(len(cortes) - 1):
        sub = sub_plan(plan, cortes[k], cortes[k + 1])
        firma = hashlib.md5(json.dumps(sub, sort_keys=True).encode()).hexdigest()[:10]
        destino = partes / f"p{k + 1:02d}_{firma}.mp4"  # misma firma = parte ya hecha, se reutiliza
        lista.append(destino)
        if destino.exists():
            print(f"Parte {k + 1}/{len(cortes) - 1} ya renderizada")
            continue
        html = f"parte{k + 1:02d}.html"
        cmd_montar(a, plan=sub, archivo=html)
        print(f"Parte {k + 1}/{len(cortes) - 1}: {cortes[k]:.1f}-{cortes[k + 1]:.1f} s")
        for intento in (1, 2):  # un reintento solo de esta parte
            try:
                ejecutar([npx, "hyperframes@0.8.145", "render", "-c", html, "-o", destino.with_suffix(".tmp.mp4")], cwd=comp)
                destino.with_suffix(".tmp.mp4").rename(destino)
                break
            except subprocess.CalledProcessError:
                if intento == 2:
                    sys.exit(f"Falló la parte {k + 1} dos veces; las anteriores quedan guardadas en {partes}")
    txt = partes / "lista.txt"
    txt.write_text("".join(f"file '{x.name}'\n" for x in lista), encoding="utf-8")
    ejecutar([herramienta("ffmpeg"), "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", txt, "-c", "copy", visual])

    cmd_mezclar(a)
    if (p / "shorts.json").exists():
        cmd_shorts(a)


def tramos_musica(plan, dur_total):
    """Tramos de música del plan. Sin tramos: la canción entera en bucle a volumen fijo."""
    tramos = plan.get("musica")
    if tramos:
        return tramos
    return [{"desde": 0, "inicio": 0, "dur": dur_total, "volumen": plan.get("volumen_musica", 0.12), "bucle": True}]


def cmd_mezclar(a):
    """Mezcla final: voz + música por tramos (con volumen por tramo y rampas) sobre el render visual."""
    p = proyecto(a.nombre)
    plan = json.loads((p / "plan.json").read_text(encoding="utf-8"))
    visual = p / "trabajo" / "visual.mp4"
    if not visual.exists():
        sys.exit("Primero ejecuta 'render'.")
    ffmpeg = herramienta("ffmpeg")
    musicas = archivos(p / "musica", AUDIO_EXT)

    dur_visual = float(subprocess.run(
        [herramienta("ffprobe"), "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(visual)],
        capture_output=True, text=True, check=True).stdout.strip())
    entradas = ["-i", visual, "-i", p / "trabajo" / "voz.wav"]
    # La voz se alarga con silencio hasta el final del video para no perder la cola
    filtro = f"[1:a]apad=whole_dur={dur_visual:.3f},asplit=2[voz][voz_sc]"
    mezclar = ["[voz]"]
    if musicas:
        tramos = tramos_musica(plan, dur_visual)
        bucle = any(t.get("bucle") for t in tramos)
        entradas += (["-stream_loop", "-1"] if bucle else []) + ["-i", musicas[0]]
        filtro += f";[2:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit={len(tramos)}" +                   "".join(f"[m{k}]" for k in range(len(tramos)))
        etiquetas = []
        for k, t in enumerate(tramos):
            d = float(t["dur"])
            v0 = float(t.get("volumen", 0.12))
            v1 = float(t.get("volumen_fin", v0))
            fi = float(t.get("fade_in", 0.8))
            fo = float(t.get("fade_out", 1.2))
            # Rampa lineal de volumen dentro del tramo (v0 -> v1)
            vol = f"volume='{v0}+({v1 - v0})*t/{d}':eval=frame" if v1 != v0 else f"volume={v0}"
            cadena = (f"[m{k}]atrim=start={float(t.get('desde', 0)):.3f}:duration={d:.3f},asetpts=PTS-STARTPTS,{vol}")
            if fi > 0:
                cadena += f",afade=t=in:d={fi}"
            if fo > 0:
                cadena += f",afade=t=out:st={max(0, d - fo):.3f}:d={fo}"
            ms = int(float(t["inicio"]) * 1000)
            cadena += f",adelay={ms}:all=1[t{k}]"
            filtro += ";" + cadena
            etiquetas.append(f"[t{k}]")
        filtro += f";{''.join(etiquetas)}amix=inputs={len(etiquetas)}:duration=longest:normalize=0[mus]"
        # Ducking suave: la música cede ante la voz sin desaparecer en los tramos de tensión
        ratio = plan.get("ducking", 4)
        filtro += f";[mus][voz_sc]sidechaincompress=threshold=0.04:ratio={ratio}:attack=30:release=600[musd]"
        mezclar.append("[musd]")
    else:
        filtro += ";[voz_sc]anullsink"
        print("(Sin música: la carpeta musica\\ está vacía)")
    # Efectos de sonido (sin ducking): "sonidos": [{"tipo": "whoosh", "inicio": 3.2, "volumen": 0.6}]
    sonidos = plan.get("sonidos", [])
    if sonidos:
        tipos = sorted({x["tipo"] for x in sonidos})
        base_idx = entradas.count("-i")
        for tp in tipos:
            f = RAIZ / "sonidos" / f"{tp}.wav"
            if not f.exists():
                sys.exit(f"No existe el efecto de sonido '{tp}' (sonidos/{tp}.wav)")
            entradas += ["-i", f]
        etis = []
        for k, tp in enumerate(tipos):
            usos = [x for x in sonidos if x["tipo"] == tp]
            filtro += f";[{base_idx + k}:a]asplit={len(usos)}" + "".join(f"[s{k}_{u}]" for u in range(len(usos)))
            for u, x in enumerate(usos):
                ms = int(float(x["inicio"]) * 1000)
                filtro += f";[s{k}_{u}]volume={float(x.get('volumen', 0.5))},adelay={ms}:all=1[x{k}_{u}]"
                etis.append(f"[x{k}_{u}]")
        filtro += f";{''.join(etis)}amix=inputs={len(etis)}:duration=longest:normalize=0[sfx]"
        mezclar.append("[sfx]")
    filtro += f";{''.join(mezclar)}amix=inputs={len(mezclar)}:duration=longest:normalize=0,alimiter=limit=0.95[aout]"

    final = p / "salida" / "final.mp4"
    ejecutar([ffmpeg, "-y", "-loglevel", "error", *entradas, "-filter_complex", filtro,
              "-map", "0:v", "-map", "[aout]", "-t", f"{dur_visual:.3f}", "-c:v", "copy",
              "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", final], silencioso=True)
    ejecutar([ffmpeg, "-y", "-loglevel", "error", "-ss", "3", "-i", final, "-frames:v", "1", "-q:v", "2",
              p / "salida" / "miniatura.jpg"], silencioso=True)
    print(f"\nTerminado: {final}")


# ------------------------------------------------------------------ shorts
def _ass_color(hexrgb):
    r, g, b = hexrgb[0:2], hexrgb[2:4], hexrgb[4:6]
    return f"&H00{b}{g}{r}".upper()


def _bloques_subtitulo(palabras, ini, fin):
    """Agrupa las palabras del tramo en bloques de 2-3 palabras (estilo de la referencia)."""
    ws = [w for w in palabras if w["i"] >= ini - 0.05 and w["f"] <= fin + 0.05 and w["p"]]
    bloques, actual = [], []
    for w in ws:
        actual.append(w)
        texto = " ".join(x["p"] for x in actual)
        if len(actual) >= 3 or len(texto) >= 16 or w["p"][-1] in ".,;:?!":
            bloques.append(actual); actual = []
    if actual:
        bloques.append(actual)
    return bloques


def cmd_shorts(a):
    """Shorts 9:16 desde salida/final.mp4 según shorts.json: [{"inicio": s, "fin": s, "resaltar": [..]}].
    Diseño (referencias/shorts): fondo desenfocado, video 16:9 al centro, subtítulos grandes arriba
    (blanco + palabra clave en rojo) y "VIDEO COMPLETO ↓" fijo abajo.
    Formato viral (economía): "partes": [[ini, fin], ...] encadena tramos (abre con el dato más fuerte),
    "gancho": pregunta fija arriba en caja blanca, "cta": texto de abajo ("FULL VIDEO" en inglés)."""
    p = proyecto(a.nombre)
    cfg = p / getattr(a, "archivo", "shorts.json")
    final = p / "salida" / "final.mp4"
    if not cfg.exists() or not final.exists():
        sys.exit("Faltan shorts.json o salida/final.mp4")
    tramos = json.loads(cfg.read_text(encoding="utf-8"))
    palabras = [w for s in json.loads((p / "trabajo" / "voz.json").read_text(encoding="utf-8"))["segmentos"]
                for w in s["palabras"]]
    corr = p / "trabajo" / "correcciones.json"  # {"Sabia Alonso": "Xabi Alonso", "Guler": "Güler"}
    if corr.exists():                              # arregla nombres mal transcritos (claves de 1 o más palabras)
        fix = json.loads(corr.read_text(encoding="utf-8"))
        limpio = lambda s: s.strip(".,;:¿?¡!").lower()
        for k, v in sorted(fix.items(), key=lambda kv: -len(kv[0].split())):
            ks = [limpio(x) for x in k.split()]
            for i in range(len(palabras) - len(ks) + 1):
                if [limpio(palabras[i + j]["p"]) for j in range(len(ks))] == ks:
                    fin = palabras[i + len(ks) - 1]
                    punt = fin["p"][len(fin["p"].rstrip(".,;:?!")):]
                    palabras[i]["p"] = v + punt
                    for j in range(1, len(ks)):
                        palabras[i + j]["p"] = ""
        palabras = [w for w in palabras if w["p"]]
    out = p / "salida" / "shorts"
    out.mkdir(parents=True, exist_ok=True)
    ffmpeg = herramienta("ffmpeg")
    blanco, rojo, amarillo = _ass_color("FFFFFF"), _ass_color("E8213A"), _ass_color("FFD400")
    for n, tr in enumerate(tramos, getattr(a, "desde", 1)):
        partes = [(float(x[0]), float(x[1])) for x in tr.get("partes") or [[tr["inicio"], tr["fin"]]]]
        dur = sum(f - i for i, f in partes)
        resaltar = {x.upper() for x in tr.get("resaltar", [])}
        eco = tr.get("formato") == "economia"  # economía: subtítulo bajo el video, clave amarilla, sin CTA
        ev = []
        off = 0.0
        vert = tr.get("formato") == "vertical"  # estilo Detrás del Triple: pantalla completa, 1 palabra, portada al final
        lineas = []  # línea de tiempo del largo a media altura: ahí la palabra sube
        anchos = []  # tramos con rótulos del largo: ahí el video va entero (16:9 sobre fondo desenfocado)
        if vert and (p / "plan.json").exists():
            pl = json.loads((p / "plan.json").read_text(encoding="utf-8"))
            capas = pl["capas"] + [e for e in pl["escenas"] if e["tipo"] not in ("clip", "foto")]
            o2 = 0.0
            for ini, fin in partes:
                for c in capas:
                    a0, a1 = max(ini, c["inicio"] - 0.1), min(fin, c["inicio"] + c["dur"] + 0.1)
                    if a1 > a0:
                        (lineas if c["tipo"] == "linea_tiempo" else anchos).append((a0 - ini + o2, a1 - ini + o2))
                o2 += fin - ini
        for ini, fin in (partes if vert else []):
            ws = [w for w in palabras if w["i"] >= ini - 0.05 and w["f"] <= fin + 0.05 and w["p"]]
            for k, w in enumerate(ws):
                t0 = w["i"] - ini + off
                t1 = (ws[k + 1]["i"] if k + 1 < len(ws) else min(fin, w["f"] + 0.4)) - ini + off
                if any(a <= t0 + 0.05 <= b for a, b in anchos):
                    continue  # el rótulo del largo ya dice la frase
                x = w["p"].strip(".,;:?!¿¡\"'")
                st = "Clave" if x.upper() in resaltar else "Pal"
                sube = "{\\an2\\pos(540,960)}" if any(a <= t0 + 0.05 <= b for a, b in lineas) else ""
                ev.append((max(off, t0), t1, st, sube + "{\\fscx80\\fscy80\\t(0,80,\\fscx100\\fscy100)}" + (x.upper() if st == "Clave" else x)))
            off += fin - ini
        for ini, fin in ([] if vert else partes):
            bloques = _bloques_subtitulo(palabras, ini, fin)
            for k, b in enumerate(bloques):
                t0 = b[0]["i"] - ini + off
                t1 = (bloques[k + 1][0]["i"] if k + 1 < len(bloques) else min(fin, b[-1]["f"] + 0.4)) - ini + off
                limpias = [w["p"].strip(".,;:?!¿¡\"'").upper() for w in b]
                clave = next((x for x in limpias if x in resaltar), None) or max(limpias, key=len)
                if len(clave) < 4:
                    clave = None
                txt = " ".join(f"{{\\c{amarillo if eco else rojo}}}{x}{{\\c{blanco}}}" if x == clave else x for x in limpias)
                ev.append((max(off, t0), t1, "Sub", "{\\fscx88\\fscy88\\t(0,90,\\fscx100\\fscy100)}" + txt))
            off += fin - ini
        if tr.get("gancho"):
            ev.append((0, dur, "Gancho", "{\\fscx70\\fscy70\\t(0,150,\\fscx100\\fscy100)}" + tr["gancho"].upper()))
        cta = tr.get("cta", "" if eco or vert else "VIDEO COMPLETO")
        if cta:
            ev.append((0, dur, "Cta", cta))
            ev.append((0, dur, "Flecha", "{\\an7\\pos(516,1442)\\p1}m 19 0 l 29 0 l 29 66 l 48 66 l 24 104 l 0 66 l 19 66{\\p0}"))

        def ts(x):
            return f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}"
        ass = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n\n"
               "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, "
               "BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, "
               "Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
               + (f"Style: Sub,Arial Black,74,{blanco},{blanco},&H00000000,&H90000000,1,0,0,0,100,100,0,0,1,6,2,8,70,70,1330,1\n" if eco else
                  f"Style: Sub,Impact,104,{blanco},{blanco},&H00000000,&H90000000,0,1,0,0,100,100,1,0,1,2,5,2,90,90,1310,1\n")
               + f"Style: Cta,Arial Black,84,{amarillo},{amarillo},&H00000000,&H90000000,1,0,0,0,100,100,0,0,1,0,3,8,40,40,1330,1\n"
               f"Style: Gancho,Arial Black,70,&H00000000,&H00000000,&H00FFFFFF,&H00FFFFFF,1,0,0,0,100,100,0,0,3,18,0,8,70,70,{360 if eco else 150},1\n"
               f"Style: Flecha,Arial,20,{rojo},{rojo},&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1\n"
               f"Style: Pal,Arial Black,108,{blanco},{blanco},&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,5,3,2,60,60,700,1\n"
               f"Style: Clave,Arial Black,140,{rojo},{rojo},{blanco},&H80000000,1,0,0,0,100,100,0,0,1,6,4,2,40,40,690,1\n\n"
               "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
               + "".join(f"Dialogue: 0,{ts(s)},{ts(e)},{st},,0,0,0,,{t}\n" for s, e, st, t in ev))
        (out / f"short{n}.ass").write_text(ass, encoding="utf-8")
        n_p = len(partes)
        entradas = [x for i, f in partes for x in ("-ss", f"{i:.3f}", "-t", f"{f - i:.3f}", "-i", final)]
        une = "".join(f"[{k}:v][{k}:a]" for k in range(n_p)) + f"concat=n={n_p}:v=1:a=1[cv][ca];"
        vf = (une + "[cv]split[a][b];[a]scale=270:480:force_original_aspect_ratio=increase,crop=270:480,"
              "boxblur=8:2,eq=brightness=-0.12,scale=1080:1920[bg];"
              "[b]scale=1080:-2[fg];"  # sin recortar: el largo trae cifras y rótulos pegados a los bordes
              f"[bg][fg]overlay=0:(H-h)/2,subtitles=short{n}.ass,fps=30,format=yuv420p[v];"
              f"[ca]afade=t=in:d=0.3,afade=t=out:st={max(0, dur - 0.6):.2f}:d=0.6[aout]")
        portada = tr.get("portada")  # imagen 1080x1920 que cierra el short (YouTube la toma de portada)
        if vert:
            en = "+".join(f"between(t,{a:.2f},{b:.2f})" for a, b in anchos) or "0"
            shutil.copy(r"C:\Windows\Fonts\ariblk.ttf", out / "ariblk.ttf")
            vf = (une + "[cv]split=3[c1][c2][c3];[c1]crop=ih*9/16:ih,scale=1080:1920:flags=lanczos,unsharp=5:5:0.6[full];"
                  "[c2]scale=270:480:force_original_aspect_ratio=increase,crop=270:480,boxblur=8:2,"
                  "eq=brightness=-0.12,scale=1080:1920[bg];[c3]scale=1080:-2[fg];[bg][fg]overlay=0:(H-h)/2[fit];"
                  f"[full][fit]overlay=0:0:enable='{en}',"
                  f"subtitles=short{n}.ass:fontsdir=.,fps=30,format=yuv420p,setsar=1[v0];"
                  + (f"[{n_p}:v]scale=1080:1920,fps=30,format=yuv420p,setsar=1[pt];[v0][pt]concat=n=2:v=1:a=0[v];"
                     if portada else "[v0]null[v];")
                  + f"[ca]afade=t=in:d=0.3,afade=t=out:st={max(0, dur - 0.6):.2f}:d=0.6"
                  + (",apad=pad_dur=1" if portada else "") + "[aout]")
            if portada:
                entradas += ["-loop", "1", "-t", "1", "-i", str(p / portada)]
        print(f"Short {n}: {len(partes)} parte(s), {dur:.1f} s")
        ejecutar([ffmpeg, "-y", "-loglevel", "error", *entradas,
                  "-filter_complex", vf, "-map", "[v]", "-map", "[aout]",
                  "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "192k",
                  "-movflags", "+faststart", f"short{n}.mp4"], cwd=out, silencioso=True)
        (out / f"short{n}.ass").unlink()
        (out / "ariblk.ttf").unlink(missing_ok=True)
    print(f"\nShorts listos: {out}")


def main():
    ap = argparse.ArgumentParser(description="Editor por proyectos (HyperFrames + FFmpeg)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("nuevo"); s.add_argument("nombre"); s.set_defaults(f=cmd_nuevo)
    s = sub.add_parser("analizar"); s.add_argument("nombre"); s.add_argument("--vocabulario", default="")
    s.add_argument("--retranscribir", action="store_true"); s.add_argument("--idioma", default="es")
    s.set_defaults(f=cmd_analizar)
    s = sub.add_parser("recortar"); s.add_argument("nombre")
    s.add_argument("--clip"); s.add_argument("--t", type=float, default=0); s.add_argument("--imagen")
    s.add_argument("--caja", help="x,y,ancho,alto en píxeles o fracciones (0-1)")
    s.add_argument("--nombre", dest="nombre_salida", required=True)
    s.add_argument("--modelo", default="isnet-general-use", help="u2net_human_seg para personas")
    s.set_defaults(f=cmd_recortar)
    s = sub.add_parser("montar"); s.add_argument("nombre"); s.set_defaults(f=cmd_montar)
    s = sub.add_parser("render"); s.add_argument("nombre"); s.set_defaults(f=cmd_render)
    s = sub.add_parser("mezclar", help="Rehace solo el audio (voz + música) sin volver a renderizar")
    s.add_argument("nombre"); s.set_defaults(f=cmd_mezclar)
    s = sub.add_parser("shorts", help="5 shorts 9:16 desde final.mp4 según shorts.json")
    s.add_argument("nombre"); s.add_argument("--archivo", default="shorts.json", help="otra tanda: shorts2.json")
    s.add_argument("--desde", type=int, default=1, help="número del primer short (tanda 2 -> 6)")
    s.set_defaults(f=cmd_shorts)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
