"""
Transcribe una voz en off con tiempos por palabra (faster-whisper, sin internet tras la 1ª descarga).

Uso:
  python transcribir.py entrada\voz\voz.mp3 [--modelo small]

Genera junto al audio:
  <nombre>.json  segmentos y palabras con inicio/fin en segundos (para colocar textos y gráficas)
  <nombre>.srt   subtítulos
"""
import argparse
import json
from pathlib import Path

from faster_whisper import WhisperModel


def srt_tiempo(s):
    ms = int(round(s * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("audio")
    p.add_argument("--modelo", default="small", help="tiny, base, small, medium, large-v3")
    p.add_argument("--vocabulario", default="", help="Nombres propios que debe reconocer, ej. \"Tella, FFmpeg\"")
    p.add_argument("--idioma", default="es", help="es, en...")
    args = p.parse_args()

    audio = Path(args.audio)
    modelo = WhisperModel(args.modelo, device="cpu", compute_type="int8")
    segmentos, info = modelo.transcribe(str(audio), language=args.idioma, word_timestamps=True, vad_filter=True,
                                          initial_prompt=args.vocabulario or None)

    datos = []
    for seg in segmentos:
        datos.append({
            "inicio": round(seg.start, 2),
            "fin": round(seg.end, 2),
            "texto": seg.text.strip(),
            "palabras": [{"p": w.word.strip(), "i": round(w.start, 2), "f": round(w.end, 2)} for w in seg.words],
        })
        print(f"[{seg.start:6.2f} - {seg.end:6.2f}] {seg.text.strip()}")

    audio.with_suffix(".json").write_text(
        json.dumps({"duracion": round(info.duration, 2), "segmentos": datos}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    with open(audio.with_suffix(".srt"), "w", encoding="utf-8") as f:
        for n, s in enumerate(datos, 1):
            f.write(f"{n}\n{srt_tiempo(s['inicio'])} --> {srt_tiempo(s['fin'])}\n{s['texto']}\n\n")
    print(f"\nGuardado: {audio.with_suffix('.json').name} y {audio.with_suffix('.srt').name}")


if __name__ == "__main__":
    main()
