"""Transcribe un crudo en ventanas solapadas (Whisper suele perder el medio o el final) y une por tiempo.
Uso: python transcribir.py crudo.mp4 salida.json"""
import json, subprocess, sys, numpy as np
from faster_whisper import WhisperModel
crudo, out = sys.argv[1], sys.argv[2]
dur = float(subprocess.run(["ffprobe", "-v", "error", "-protocol_whitelist", "file", "-show_entries", "format=duration", "-of", "csv=p=0", crudo], capture_output=True, text=True).stdout)
m = WhisperModel("mobiuslabsgmbh/faster-whisper-large-v3-turbo", device="cpu", compute_type="int8")
def ventana(a, b):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(b - a), "-protocol_whitelist", "file", "-i", crudo, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    s, _ = m.transcribe(np.frombuffer(raw, np.int16).astype(np.float32) / 32768, language="es", word_timestamps=True)
    return [[w.word.strip(), round(w.start + a, 2), round(w.end + a, 2)] for x in s for w in x.words if w.word.strip()]
import os
cortes = json.loads(os.environ["CORTES"]) if os.environ.get("CORTES") else [(0, min(7.6, dur), 0, 7.3), (6.8, min(11.6, dur), 7.3, 10.7), (10.4, dur, 10.7, 99)]
w = []
for a, b, d, h in cortes:
    if a >= dur: continue
    for x in ventana(a, b):
        if not (d - 0.05 <= x[1] < h): continue
        if x[0].startswith(".") and w: w[-1] = [w[-1][0] + x[0], w[-1][1], x[2]]
        else: w.append(x)
json.dump([{"palabras": w}], open(out, "w", encoding="utf-8"), ensure_ascii=False)
print(len(w), " ".join(f"{x[0]}@{x[1]:.2f}" for x in w))
