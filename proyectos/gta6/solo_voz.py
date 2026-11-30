"""Deja solo la voz de un clip (quita música y ambiente): python solo_voz.py entrada.mp4 salida.wav [inicio] [dur]"""
import subprocess, sys
import numpy as np, torch
from scipy.io import wavfile
from demucs.pretrained import get_model
from demucs.apply import apply_model
ent, sal = sys.argv[1:3]
ini, dur = (sys.argv[3:5] + [None, None])[:2]
tmp = sal + ".tmp.wav"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", ent, "-vn", "-ar", "44100", "-ac", "2", tmp], check=True)
sr, a = wavfile.read(tmp)
x = torch.tensor(a.T.astype(np.float32) / 32768)
m, s = x.mean(), x.std()
mod = get_model("htdemucs"); mod.eval()
with torch.no_grad():
    y = apply_model(mod, ((x - m) / s)[None], device="cpu", shifts=1)[0]
v = (y[mod.sources.index("vocals")] * s).numpy()
env = np.convolve(np.abs(v).mean(0), np.ones(2205) / 2205, "same")          # puerta: silencia los restos entre palabras
g = np.convolve((env > 0.10 * np.percentile(env, 98)).astype(float), np.ones(11025) / 11025, "same")
v = v * np.clip(g * 2.5, 0, 1)
i = int(float(ini or 0) * sr); f = i + int(float(dur) * sr) if dur else v.shape[1]
wavfile.write(sal, sr, (np.clip(v[:, i:f].T, -1, 1) * 32767).astype(np.int16))
import os; os.remove(tmp)
