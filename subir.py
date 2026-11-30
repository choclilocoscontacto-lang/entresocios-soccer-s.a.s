"""Subida a YouTube con varias cuentas/canales (YouTube Data API v3).

Uso:
  python subir.py conectar ALIAS            # abre el navegador, eliges cuenta y canal; guarda canales/ALIAS.json
  python subir.py canales                   # lista los canales conectados
  python subir.py proyecto ALIAS NOMBRE [--solo largo|shorts] [--privacidad private|unlisted|public]
                          [--programar "2026-10-12 18:00"] [--cada 24]
  python subir.py titulos ALIAS NOMBRE       # renombra los videos "shortN" del canal con descripciones.txt
  python subir.py video ALIAS archivo.mp4 --titulo "..." [--desc "..."] [--tags a,b] [--miniatura x.jpg]
                          [--privacidad ...] [--programar "..."]

Credenciales: client_secret.json en esta carpeta (uno sirve para todas las cuentas).
Para repartir la cuota diaria se puede poner uno propio por canal: canales/ALIAS.secret.json.
Proyecto: salida/final.mp4 + salida/youtube.json {"titulo","descripcion","tags":[...]} + miniatura
(miniaturas/NOMBRE.jpg|png puesta por el usuario; si no, salida/miniatura.jpg);
shorts: salida/shorts/shortN.mp4 con títulos de salida/shorts/descripciones.txt ("Short N: texto #tags").
Por defecto todo sube PRIVADO. --programar fija la publicación (hora local); --cada separa los shorts en horas.
"""
import argparse, json, re, sys, time
from datetime import datetime, timedelta
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

BASE = Path(__file__).resolve().parent
CANALES = BASE / "canales"
INDICE = CANALES / "indice.json"
SCOPES = ["https://www.googleapis.com/auth/youtube.upload",
          "https://www.googleapis.com/auth/youtube.readonly",
          "https://www.googleapis.com/auth/youtube.force-ssl"]  # editar títulos (comando titulos, solo cambia el título)


def indice():
    return json.loads(INDICE.read_text(encoding="utf-8")) if INDICE.exists() else {}


def secreto(alias):
    p = CANALES / f"{alias}.secret.json"
    p = p if p.exists() else BASE / "client_secret.json"
    if not p.exists():
        sys.exit("Falta client_secret.json (Google Cloud > Credenciales > ID de cliente OAuth, app de escritorio).")
    return p


def servicio(alias, nuevo=False, editar=False):
    tok = CANALES / f"{alias}.json"
    cred = None if nuevo or not tok.exists() else Credentials.from_authorized_user_file(tok)
    if cred and editar and SCOPES[-1] not in (cred.scopes or []):
        print("Este canal no tiene permiso de edición: hay que volver a conectarlo una vez.")
        cred = None
    if cred and cred.expired and cred.refresh_token:
        try:
            cred.refresh(Request())
        except Exception:
            cred = None
    if not cred or not cred.valid:
        if not nuevo and not tok.exists() and not editar:
            sys.exit(f"Canal '{alias}' no conectado. Usa: python subir.py conectar {alias}")
        flow = InstalledAppFlow.from_client_secrets_file(secreto(alias), SCOPES)
        print("Copia este enlace y ábrelo en una ventana de INCÓGNITO (Ctrl+Shift+N) para elegir la cuenta:")
        cred = flow.run_local_server(port=0, prompt="consent select_account", access_type="offline",
                                     open_browser=False)
    CANALES.mkdir(exist_ok=True)
    tok.write_text(cred.to_json(), encoding="utf-8")
    return build("youtube", "v3", credentials=cred, cache_discovery=False)


def conectar(alias):
    yt = servicio(alias, nuevo=True)
    ch = yt.channels().list(part="snippet", mine=True).execute().get("items", [])
    if not ch:
        sys.exit("Esa cuenta no tiene canal de YouTube.")
    idx = indice()
    idx[alias] = {"canal": ch[0]["snippet"]["title"], "id": ch[0]["id"]}
    INDICE.write_text(json.dumps(idx, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Conectado: {alias} -> {idx[alias]['canal']}")


def fecha_iso(txt):
    return datetime.strptime(txt, "%Y-%m-%d %H:%M").astimezone().isoformat()


def subir(yt, archivo, titulo, desc="", tags=None, miniatura=None, privacidad="private", publicar=None):
    estado = {"privacyStatus": privacidad, "selfDeclaredMadeForKids": False}
    if publicar:
        estado.update(privacyStatus="private", publishAt=publicar)
    cuerpo = {"snippet": {"title": titulo[:100], "description": desc[:5000], "tags": tags or [],
                          "categoryId": "17", "defaultLanguage": "es", "defaultAudioLanguage": "es"},
              "status": estado}
    req = yt.videos().insert(part="snippet,status", body=cuerpo,
                             media_body=MediaFileUpload(str(archivo), chunksize=8 * 1024 * 1024, resumable=True))
    resp, fallos = None, 0
    while resp is None:
        try:
            _, resp = req.next_chunk()
            fallos = 0
        except Exception as e:  # cortes de red (SSLEOFError, 5xx): reanuda el mismo upload
            fallos += 1
            if fallos > 15:
                raise
            print(f"  reintento {fallos}: {str(e)[:80]}")
            time.sleep(min(60, 5 * fallos))
    vid = resp["id"]
    if miniatura and Path(miniatura).exists():
        try:
            yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(miniatura))).execute()
        except Exception as e:
            print(f"  (miniatura no aplicada: {str(e)[:120]})")
    print(f"  OK {Path(archivo).name} -> https://youtu.be/{vid}" + (f"  (sale {publicar})" if publicar else ""))
    return vid


def miniatura(nombre, sal):
    """La del usuario en miniaturas/NOMBRE.(jpg|png|webp) manda; si pesa >2 MB se comprime a JPG."""
    m = next((p for e in ("jpg", "jpeg", "png", "webp") if (p := BASE / "miniaturas" / f"{nombre}.{e}").exists()),
             sal / "miniatura.jpg")
    if m.exists() and (m.suffix.lower() not in (".jpg", ".jpeg") or m.stat().st_size > 2_000_000):
        from PIL import Image
        dst, q = sal / "miniatura_subida.jpg", 92
        img = Image.open(m).convert("RGB").resize((1280, 720))
        while True:
            img.save(dst, quality=q)
            if dst.stat().st_size <= 2_000_000 or q <= 50:
                return dst
            q -= 8
    return m


def proyecto(a):
    sal = BASE / "proyectos" / a.nombre / "salida"
    yt = servicio(a.alias)
    t0 = datetime.strptime(a.programar, "%Y-%m-%d %H:%M") if a.programar else None
    cuando = lambda h: (t0 + timedelta(hours=h)).astimezone().isoformat() if t0 else None
    if a.solo != "shorts":
        meta = json.loads((sal / "youtube.json").read_text(encoding="utf-8"))
        subir(yt, sal / "final.mp4", meta["titulo"], meta.get("descripcion", ""), meta.get("tags"),
              miniatura(a.nombre, sal), a.privacidad, cuando(0))
    if a.solo == "shorts":  # la cuota de la API es solo para videos largos; los shorts los sube el usuario
        lineas = (sal / "shorts" / "descripciones.txt").read_text(encoding="utf-8").splitlines()
        textos = {int(m[1]): m[2].strip() for m in (re.match(r"Short\s*(\d+)\s*:\s*(.+)", l) for l in lineas) if m}
        for n in sorted(textos):
            f = sal / "shorts" / f"short{n}.mp4"
            if not f.exists():
                continue
            txt = textos[n]
            titulo = re.sub(r"\s*#\S+", "", txt).strip() + " #shorts"
            subir(yt, f, titulo, txt, re.findall(r"#(\S+)", txt), None, a.privacidad,
                  cuando(a.cada * n) if t0 else None)


def titulos(a):
    """Videos 'shortN' del canal -> título de descripciones.txt (solo título) y programación
    cada --cada minutos desde ahora (el 1.º a ahora + cada). --desde N limita a short N en adelante."""
    txt = (BASE / "proyectos" / a.nombre / "salida" / "shorts" / "descripciones.txt").read_text(encoding="utf-8")
    textos = {int(n): t.strip() for n, t in re.findall(r"Short\s*(\d+)[^\n]*?:\s*\n?([^\n]+)", txt)
              if int(n) >= a.desde}
    viejos = {}  # títulos puestos por error desde otro proyecto (--antes)
    if a.antes:
        v_txt = (BASE / "proyectos" / a.antes / "salida" / "shorts" / "descripciones.txt").read_text(encoding="utf-8")
        viejos = {t.strip(): int(n) for n, t in re.findall(r"Short\s*(\d+)[^\n]*?:\s*\n?([^\n]+)", v_txt)}
    yt = servicio(a.alias, editar=True)
    subidas = yt.channels().list(part="contentDetails", mine=True).execute()["items"][0][
        "contentDetails"]["relatedPlaylists"]["uploads"]
    ids = [i["contentDetails"]["videoId"] for i in yt.playlistItems().list(
        part="contentDetails", playlistId=subidas, maxResults=50).execute()["items"]]
    hallados = {}
    for v in yt.videos().list(part="snippet,status", id=",".join(ids)).execute()["items"]:
        t = v["snippet"]["title"].strip()
        m = re.fullmatch(r"short\s*(\d+)", t, re.I)
        n = int(m[1]) if m else next((k for k, x in textos.items() if x == t), viejos.get(t))
        if n in textos and v["status"]["privacyStatus"] != "public":
            hallados[n] = v
    t0 = (datetime.strptime(a.inicio, "%Y-%m-%d %H:%M") - timedelta(minutes=a.cada)) if a.inicio else datetime.now()
    for k, n in enumerate(sorted(hallados), 1):
        v = hallados[n]; sn = v["snippet"]
        cuerpo = {x: sn[x] for x in ("categoryId", "tags", "defaultLanguage") if x in sn}
        cuerpo.update(title=textos[n], description=sn.get("description", ""))  # solo título
        cuerpo_v = {"id": v["id"], "snippet": cuerpo}
        partes = "snippet"
        if a.cada:
            hora = max(t0 + timedelta(minutes=a.cada * k), datetime.now() + timedelta(minutes=3))
            cuerpo_v["status"] = {"privacyStatus": "private", "publishAt": hora.astimezone().isoformat(),
                                  "selfDeclaredMadeForKids": v["status"].get("selfDeclaredMadeForKids", False)}
            partes += ",status"
        yt.videos().update(part=partes, body=cuerpo_v).execute()
        print(f"short{n} -> {textos[n]}" + (f"  | {hora:%d/%m %H:%M}" if a.cada else ""))


def main():
    p = argparse.ArgumentParser()
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("conectar").add_argument("alias")
    s.add_parser("canales")
    pr = s.add_parser("proyecto")
    pr.add_argument("alias"); pr.add_argument("nombre")
    pr.add_argument("--solo", choices=["largo", "shorts"], default="largo")
    pt = s.add_parser("titulos")
    pt.add_argument("alias"); pt.add_argument("nombre")
    pt.add_argument("--cada", type=float, default=45, help="minutos entre shorts programados (0 = no programar)")
    pt.add_argument("--desde", type=int, default=1, help="solo shorts N en adelante")
    pt.add_argument("--antes", help="proyecto cuyos títulos se pusieron por error (para encontrarlos)")
    pt.add_argument("--inicio", help='"AAAA-MM-DD HH:MM" hora del 1.er short (si no, ahora + cada)')
    pv = s.add_parser("video")
    pv.add_argument("alias"); pv.add_argument("archivo")
    pv.add_argument("--titulo", required=True); pv.add_argument("--desc", default="")
    pv.add_argument("--tags", default=""); pv.add_argument("--miniatura")
    for x in (pr, pv):
        x.add_argument("--privacidad", default="private", choices=["private", "unlisted", "public"])
        x.add_argument("--programar", help='"AAAA-MM-DD HH:MM" hora local')
    pr.add_argument("--cada", type=float, default=24, help="horas entre shorts al programar")
    a = p.parse_args()
    if a.cmd == "conectar":
        conectar(a.alias)
    elif a.cmd == "canales":
        for k, v in indice().items():
            print(f"{k}: {v['canal']}")
    elif a.cmd == "proyecto":
        proyecto(a)
    elif a.cmd == "titulos":
        titulos(a)
    else:
        subir(servicio(a.alias), a.archivo, a.titulo, a.desc, [t for t in a.tags.split(",") if t],
              a.miniatura, a.privacidad, fecha_iso(a.programar) if a.programar else None)


if __name__ == "__main__":
    main()
