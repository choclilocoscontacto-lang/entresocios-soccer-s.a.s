"""Picos de chat de un directo de YouTube: encuentra los momentos más comentados (para saber QUÉ pasó, no para resubir el directo).
  python chat_picos.py URL_o_ID [--top 10] [--ventana 30]      (YouTube o https://www.twitch.tv/videos/NÚMERO)
Baja el chat con yt-dlp (YouTube) o TwitchDownloaderCLI (Twitch) y lista: minuto, mensajes, palabras más repetidas, enlace con &t=.
Ley de oro: usar los picos para encontrar momentos; del directo solo tomas ≤3 s y nunca su audio.
"""
import argparse, collections, json, re, subprocess, sys, tempfile
from pathlib import Path

p = argparse.ArgumentParser(); p.add_argument("video"); p.add_argument("--top", type=int, default=10)
p.add_argument("--ventana", type=int, default=30); a = p.parse_args()
tmp = Path(tempfile.mkdtemp())
msgs = []  # (segundo, texto)
tw = re.search(r"twitch\.tv/videos/(\d+)", a.video)
if tw:  # Twitch: chat con TwitchDownloaderCLI (herramientas/twitchdl)
    vid = tw.group(1); exe = Path(__file__).parent / "herramientas" / "twitchdl" / "TwitchDownloaderCLI.exe"
    subprocess.run([str(exe), "chatdownload", "--id", vid, "-o", str(tmp / "c.json"), "--collision", "Overwrite"], capture_output=True)
    if not (tmp / "c.json").exists(): sys.exit("No se pudo bajar el chat de Twitch (VOD borrado, privado o solo para suscriptores).")
    for c in json.load((tmp / "c.json").open(encoding="utf-8")).get("comments", []):
        msgs.append((int(c["content_offset_seconds"]), c.get("message", {}).get("body", "").lower()))
    enlace = lambda s: f"https://www.twitch.tv/videos/{vid}?t={s//3600}h{s%3600//60}m{s%60}s"
else:
    vid = re.search(r"(?:v=|youtu\.be/|^)([\w-]{11})", a.video).group(1)
    subprocess.run([sys.executable, "-m", "yt_dlp", "--no-update", "--skip-download", "--write-subs", "--sub-langs", "live_chat",
                    "-o", str(tmp / "c"), f"https://www.youtube.com/watch?v={vid}"], capture_output=True)
    enlace = lambda s: f"https://youtu.be/{vid}?t={s}"
f = tmp / "c.live_chat.json"
if not tw and not f.exists(): sys.exit("Ese video no tiene chat repetible (no fue directo o el directo sigue en vivo).")

for l in (f.open(encoding="utf-8") if not tw else []):
    try: d = json.loads(l)["replayChatItemAction"]
    except Exception: continue
    t = int(d.get("videoOffsetTimeMsec", 0)) // 1000
    for act in d.get("actions", []):
        it = act.get("addChatItemAction", {}).get("item", {})
        r = it.get("liveChatTextMessageRenderer") or it.get("liveChatPaidMessageRenderer")
        if not r: continue
        txt = "".join(x.get("text", "") or (x.get("emoji", {}).get("shortcuts") or [""])[0] for x in r.get("message", {}).get("runs", []))
        msgs.append((t, txt.lower()))
if not msgs: sys.exit("Chat vacío.")

W = a.ventana; cuenta = collections.Counter(t // W for t, _ in msgs)
media = len(msgs) / (max(cuenta) + 1)
NO = set("subscribed tier prime gifted sub subs months gift with for they de la el que y a en lo un una es no se por con me te ya q x jaja jajaja jajajaja xd the to is".split())
elegidos = []
for v, n in cuenta.most_common():
    if all(abs(v - e) * W >= 120 for e in elegidos): elegidos.append(v)
    if len(elegidos) == a.top: break
print(f"{len(msgs)} mensajes, media {media:.0f} por {W}s\n")
glob = collections.Counter(w for _, x in msgs for w in set(re.findall(r"[\wáéíóúñ:]+", x)))
nv = max(cuenta) + 1
for v in sorted(elegidos):
    pal = collections.Counter(w for t, x in msgs if t // W == v for w in re.findall(r"[\wáéíóúñ:]+", x) if w not in NO and len(w) > 2)
    ini = max(v * W - 20, 0)
    print(f"{ini//3600}:{ini%3600//60:02d}:{ini%60:02d}  {cuenta[v]:4d} msj (x{cuenta[v]/media:.1f})  "
          f"{', '.join(sorted(pal, key=lambda w: -pal[w] ** 2 / (glob[w] / nv + 1))[:6])}  {enlace(ini)}")  # palabras propias del momento
