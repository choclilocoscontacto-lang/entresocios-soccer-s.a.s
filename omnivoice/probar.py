"""Uso: venv\Scripts\python.exe probar.py "texto" [ref.wav] [salida.wav]"""
import sys, torch, soundfile as sf
from omnivoice import OmniVoice

texto = sys.argv[1] if len(sys.argv) > 1 else "Hola, esta es una prueba de OmniVoice en español."
ref = sys.argv[2] if len(sys.argv) > 2 else None
out = sys.argv[3] if len(sys.argv) > 3 else "salida.wav"

model = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map="cpu", dtype=torch.float32, load_asr=bool(ref))
audio = model.generate(text=texto, ref_audio=ref) if ref else model.generate(text=texto)
sf.write(out, audio[0], 24000)
print("OK", out)
