"""TTS with per-line pauses. lines file: text, optional '|pause_seconds' after each line."""
import sys, os, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
KD = os.environ.get("KOKORO_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "kokoro"))
k = Kokoro(os.path.join(KD, "kokoro-v1.0.onnx"), os.path.join(KD, "voices-v1.0.bin"))
voice, speed, src, out = sys.argv[1], float(sys.argv[2]), sys.argv[3], sys.argv[4]
items = []
for l in open(src):
    l = l.strip()
    if not l: continue
    txt, _, p = l.partition("|"); items.append((txt.strip(), float(p) if p else 0.15))
sr = 24000; chunks, times, t = [np.zeros(int(0.15*sr), np.float32)], [], 0.15
for txt, pause in items:
    a, sr = k.create(txt, voice=voice, speed=speed, lang="en-us"); a = a.astype(np.float32)
    nz = np.where(np.abs(a) > 0.003)[0]
    a = a[max(0, nz[0]-int(0.12*sr)): nz[-1]+int(0.15*sr)] if len(nz) else a
    times.append({"text": txt, "start": round(t, 3), "end": round(t + len(a)/sr, 3)})
    g = np.zeros(int(pause*sr), np.float32); chunks += [a, g]; t += (len(a)+len(g))/sr
sf.write(out, np.concatenate(chunks), sr); json.dump(times, open(out + ".json", "w"), indent=1)
print("total", round(t, 2))
