"""
Sistema de edición de video: Tella -> FFmpeg -> HyperFrames -> FFmpeg.

Uso:
  python pipeline.py tella --listar               Lista tus videos de Tella
  python pipeline.py tella --id VIDEO_ID          Exporta y descarga un video de Tella
  python pipeline.py preparar ARCHIVO [--inicio 00:00:05] [--fin 00:02:30]
  python pipeline.py componer                     Renderiza intro + clip + rótulo + outro con HyperFrames
  python pipeline.py final                        Audio + música + versiones horizontal, vertical y web
  python pipeline.py todo --id VIDEO_ID           Ejecuta todo de principio a fin
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
ENTRADA = RAIZ / "entrada"
SALIDA = RAIZ / "salida"
PROYECTO = RAIZ / "composicion"
ASSETS = PROYECTO / "assets"
PRINCIPAL = ASSETS / "principal.mp4"
COMPUESTO = SALIDA / "compuesto_sin_audio.mp4"
TELLA_API = "https://api.tella.com/v1"


def cargar_config():
    with open(RAIZ / "config.json", encoding="utf-8") as f:
        return json.load(f)


def ejecutar(cmd, cwd=None):
    print("\n>", " ".join(str(c) for c in cmd))
    subprocess.run([str(c) for c in cmd], cwd=cwd, check=True)


def herramienta(nombre):
    ruta = shutil.which(nombre)
    if not ruta:
        sys.exit(f"No se encontró '{nombre}'. Revisa el Paso 1 de la guía (README.md).")
    return ruta


def duracion(archivo):
    salida = subprocess.run(
        [herramienta("ffprobe"), "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(archivo)],
        capture_output=True, text=True, check=True)
    return float(salida.stdout.strip())


# ---------------------------------------------------------------- 1. TELLA
def tella_peticion(metodo, ruta, cuerpo=None):
    clave = os.environ.get("TELLA_API_KEY")
    if not clave:
        sys.exit("Falta la variable de entorno TELLA_API_KEY (Paso 2 de la guía).")
    datos = json.dumps(cuerpo).encode() if cuerpo is not None else None
    req = urllib.request.Request(TELLA_API + ruta, data=datos, method=metodo, headers={
        "Authorization": f"Bearer {clave}",
        "Content-Type": "application/json",
    })
    with urllib.request.urlopen(req) as r:
        return json.load(r)


def cmd_tella(args):
    if args.listar or not args.id:
        datos = tella_peticion("GET", "/videos?limit=20")
        print(f"\n{'ID':<28} {'Actualizado':<22} Nombre")
        for v in datos["videos"]:
            print(f"{v['id']:<28} {v['updatedAt'][:19]:<22} {v['name']}")
        print("\nUsa: python pipeline.py tella --id <ID>")
        return None

    print(f"Exportando video {args.id} desde Tella (1080p, 30 fps)...")
    exp = tella_peticion("POST", f"/videos/{args.id}/exports",
                         {"granularity": "video", "resolution": "1080p", "fps": "30"})["export"]
    export_id = urllib.request.quote(exp["exportId"], safe="")
    while exp["status"] not in ("completed", "failed"):
        print(f"  estado: {exp['status']} {exp.get('progress', 0)}%")
        time.sleep(5)
        exp = tella_peticion("GET", f"/videos/{args.id}/exports/{export_id}")["export"]
    if exp["status"] == "failed":
        sys.exit("La exportación de Tella falló.")

    ENTRADA.mkdir(exist_ok=True)
    destino = ENTRADA / f"tella_{args.id}.mp4"
    print(f"Descargando a {destino} ...")
    urllib.request.urlretrieve(exp["downloadUrl"], destino)
    print("Listo.")
    return destino


# ---------------------------------------------------------------- 2. FFMPEG: preparar
def cmd_preparar(args):
    ASSETS.mkdir(parents=True, exist_ok=True)
    cmd = [herramienta("ffmpeg"), "-y"]
    if args.inicio:
        cmd += ["-ss", args.inicio]
    if args.fin:
        cmd += ["-to", args.fin]
    cmd += [
        "-i", args.archivo,
        # 1920x1080 sin deformar (barras si hace falta), 30 fps constantes
        "-vf", "scale=1920:1080:force_original_aspect_ratio=decrease,"
               "pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fps=30,format=yuv420p",
        # Volumen normalizado al estándar de YouTube/redes (-14 LUFS)
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", PRINCIPAL,
    ]
    ejecutar(cmd)
    print(f"\nClip preparado: {PRINCIPAL} ({duracion(PRINCIPAL):.1f} s)")


# ---------------------------------------------------------------- 3. HYPERFRAMES
def cmd_componer(args):
    if not PRINCIPAL.exists():
        sys.exit("Primero ejecuta 'preparar'.")
    c = cargar_config()
    dur = duracion(PRINCIPAL)
    valores = {
        **{k: str(v) for k, v in c.items()},
        "intro": str(c["duracion_intro"]),
        "outro": str(c["duracion_outro"]),
        "dur_principal": f"{dur:.3f}",
        "rotulo_inicio": str(c["duracion_intro"] + 1),
        "outro_inicio": f"{c['duracion_intro'] + dur:.3f}",
        "total": f"{c['duracion_intro'] + dur + c['duracion_outro']:.3f}",
    }
    html = (RAIZ / "plantilla.html").read_text(encoding="utf-8")
    for clave, valor in valores.items():
        html = html.replace("{{" + clave + "}}", valor)
    (PROYECTO / "index.html").write_text(html, encoding="utf-8")
    print("Composición generada: composicion/index.html")

    npx = herramienta("npx")
    SALIDA.mkdir(exist_ok=True)
    ejecutar([npx, "hyperframes", "lint", "."], cwd=PROYECTO)
    ejecutar([npx, "hyperframes", "render", "-o", COMPUESTO], cwd=PROYECTO)


# ---------------------------------------------------------------- 4. FFMPEG: final
def cmd_final(args):
    if not COMPUESTO.exists():
        sys.exit("Primero ejecuta 'componer'.")
    c = cargar_config()
    ffmpeg = herramienta("ffmpeg")
    retraso_ms = int(c["duracion_intro"] * 1000)
    horizontal = SALIDA / "final_16x9.mp4"
    musica = RAIZ / c.get("musica", "")

    # Voz del clip original, desplazada para que empiece después de la intro
    entradas = ["-i", COMPUESTO, "-i", PRINCIPAL]
    total = duracion(COMPUESTO)
    filtro = f"[1:a]adelay={retraso_ms}|{retraso_ms},apad=whole_dur={total:.3f}[voz]"
    if c.get("musica") and musica.is_file():
        # Música de fondo en bucle que baja automáticamente cuando hay voz (ducking)
        entradas += ["-stream_loop", "-1", "-i", musica]
        filtro += (f";[2:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={c['volumen_musica']}[mus]"
                   ";[voz]asplit[voz1][voz2]"
                   ";[mus][voz1]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[musduck]"
                   ";[voz2][musduck]amix=inputs=2:duration=first:normalize=0[aout]")
    else:
        print("(Sin música: no se encontró el archivo indicado en config.json)")
        filtro += ";[voz]anull[aout]"

    ejecutar([ffmpeg, "-y", *entradas, "-filter_complex", filtro,
              "-map", "0:v", "-map", "[aout]", "-shortest",
              "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
              "-movflags", "+faststart", horizontal])

    # Versión vertical 9:16 (Reels / TikTok / Shorts) con fondo desenfocado
    ejecutar([ffmpeg, "-y", "-i", horizontal, "-filter_complex",
              "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:5[fondo];"
              "[0:v]scale=1080:-2[frente];[fondo][frente]overlay=(W-w)/2:(H-h)/2,format=yuv420p[v]",
              "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-crf", "20",
              "-c:a", "copy", "-movflags", "+faststart", SALIDA / "final_9x16.mp4"])

    # Versión ligera para web / WhatsApp
    ejecutar([ffmpeg, "-y", "-i", horizontal, "-vf", "scale=1280:-2",
              "-c:v", "libx264", "-preset", "slow", "-crf", "26",
              "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart",
              SALIDA / "final_web_720p.mp4"])

    # Miniatura (fotograma 2 s después de empezar el clip principal)
    ejecutar([ffmpeg, "-y", "-ss", str(c["duracion_intro"] + 2), "-i", horizontal,
              "-frames:v", "1", "-q:v", "2", SALIDA / "miniatura.jpg"])

    print(f"\nTerminado. Revisa la carpeta: {SALIDA}")


def cmd_todo(args):
    archivo = args.archivo
    if args.id:
        archivo = cmd_tella(argparse.Namespace(listar=False, id=args.id))
    if not archivo:
        sys.exit("Indica --id (video de Tella) o --archivo (video local).")
    cmd_preparar(argparse.Namespace(archivo=str(archivo), inicio=args.inicio, fin=args.fin))
    cmd_componer(args)
    cmd_final(args)


def main():
    p = argparse.ArgumentParser(description="Sistema de edición: Tella + FFmpeg + HyperFrames")
    sub = p.add_subparsers(dest="comando", required=True)

    t = sub.add_parser("tella", help="Listar o descargar videos de Tella")
    t.add_argument("--listar", action="store_true")
    t.add_argument("--id")
    t.set_defaults(func=cmd_tella)

    pr = sub.add_parser("preparar", help="Recortar y normalizar el video con FFmpeg")
    pr.add_argument("archivo")
    pr.add_argument("--inicio", help="ej. 00:00:05")
    pr.add_argument("--fin", help="ej. 00:02:30")
    pr.set_defaults(func=cmd_preparar)

    sub.add_parser("componer", help="Renderizar con HyperFrames").set_defaults(func=cmd_componer)
    sub.add_parser("final", help="Mezcla de audio y exportaciones").set_defaults(func=cmd_final)

    td = sub.add_parser("todo", help="Todo el proceso de una vez")
    td.add_argument("--id", help="ID del video en Tella")
    td.add_argument("--archivo", help="O un video local")
    td.add_argument("--inicio")
    td.add_argument("--fin")
    td.set_defaults(func=cmd_todo)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
