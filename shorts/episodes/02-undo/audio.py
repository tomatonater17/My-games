"""Episode 2 score + sound design. Writes mix.wav (48 kHz stereo)."""
import numpy as np, soundfile as sf, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
WORDS = json.load(open(os.path.join(HERE, "voice.wav.words.json")))
LINES = json.load(open(os.path.join(HERE, "voice.wav.json")))
B = [0, 1.60, 3.18, 5.81, 8.08, 10.80, 13.90, 16.28, 17.74, 19.76, 23.57, 25.57, 28.63, 31.50]
SR = 48000; END = B[-1]; N = int(END * SR); rng = np.random.default_rng(11)
def wt(line, word, nth=0):
    ws = [w for w in WORDS if w[3] == line and w[2].lower() == word.lower()]
    return max(ws[min(nth, len(ws) - 1)][0], LINES[line]["start"])
def T(d): return np.arange(int(d * SR)) / SR
def env(d, a=0.004, dec=0.3, s=0.0):
    t = T(d); return np.minimum(1, t / max(a, 1e-4)) * (s + (1 - s) * np.exp(-t / dec))
def add(buf, sig, t, g=1.0):
    i = int(t * SR); j = min(len(buf), i + len(sig))
    if 0 <= i < len(buf): buf[i:j] += sig[:j - i] * g
def lp(x, k): return np.convolve(x, np.ones(k) / k, mode="same")
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def tone(f, d, kind="sine", dec=0.4, a=0.004, vib=0.0):
    t = T(d); ph = 2 * np.pi * f * t + (vib * np.sin(2 * np.pi * 5.5 * t) if vib else 0)
    if kind == "marimba": s = np.sin(ph) + 0.3 * np.sin(4 * ph) * np.exp(-t * 30)
    elif kind == "piano": s = np.sin(ph) + 0.35 * np.sin(2 * ph) * np.exp(-t * 2) + 0.12 * np.sin(3 * ph) * np.exp(-t * 4)
    elif kind == "box": s = np.sin(ph) + 0.5 * np.sin(2.76 * ph) * np.exp(-t * 6)
    elif kind == "pad": s = sum(np.sin(2 * np.pi * f * (1 + dd) * t) for dd in (-0.005, 0, 0.005)) / 3
    elif kind == "voice": s = np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)
    else: s = np.sin(ph)
    return s * env(d, a, dec, 0.85 if kind in ("pad", "voice") else 0.0)

music = np.zeros(N); sfx = np.zeros(N)
# A: playful marimba 112 bpm until Mia freezes
beat = 60 / 112; prog = [(65, 69, 72), (62, 65, 69), (58, 62, 65), (60, 64, 67)]
freeze = wt(5, "froze"); t, k = 0.05, 0
mel = [72, 74, 76, 72, 77, 76, 74, 72]
while t < freeze - 0.1:
    ch = prog[(k // 8) % 4]
    add(music, tone(hz(ch[k % 3] + (12 if k % 4 == 3 else 0)), 0.5, "marimba", 0.18), t, 0.16)
    if k % 2 == 0: add(music, tone(hz(ch[0] - 24), beat * 2, "sine", 0.4), t, 0.30)
    if k % 4 == 1: add(music, tone(hz(mel[(k // 4) % 8]), beat, "marimba", 0.25), t + beat / 2, 0.12)
    if k % 2 == 1:
        sn = lp(rng.standard_normal(int(0.1 * SR)), 2) * env(0.1, 0.001, 0.03); add(music, sn, t, 0.10)
    t += beat / 2 if False else beat; k += 1
# B: heartbeat while she's frozen, then sad descending notes as she runs
def thump(f=55): tt = T(0.22); return np.sin(2 * np.pi * f * tt) * np.exp(-tt * 18)
t = freeze + 0.2
while t < B[6] - 0.1: add(music, thump(), t, 0.6); add(music, thump(50), t + 0.22, 0.4); t += 0.8
ran = wt(6, "ran")
for j, m in enumerate((67, 65, 63, 60)): add(music, tone(hz(m), 0.9, "piano", 0.6), ran - 0.1 + j * 0.28, 0.16)
# C: riser into the big rewind
used = wt(7, "used")
tt = T(B[8] - (used - 0.3)); fsw = 180 + 1500 * (tt / tt[-1]) ** 2
add(music, np.sin(2 * np.pi * np.cumsum(fsw) / SR) * (tt / tt[-1]) ** 1.6 * 0.5, used - 0.3, 0.5)
# D: warm piano -> kid sings along -> full band at the win
won = wt(9, "won")
pc = [(60, 64, 67), (57, 60, 64), (53, 57, 60), (55, 59, 62)]
t, k = B[8] + 0.45, 0
while t < B[11] - 0.1:
    ch = pc[(k // 4) % 4]; g = 0.10 if t < won else 0.16
    add(music, tone(hz(ch[k % 3] + 12), 1.3, "piano", 0.8), t, g)
    if k % 4 == 0: add(music, tone(hz(ch[0] - 12), 2.0, "piano", 1.4), t, g + 0.04)
    if t > won and k % 2 == 0:
        kt = T(0.22); add(music, np.sin(2 * np.pi * (55 + 90 * np.exp(-kt * 30)) * kt) * np.exp(-kt * 12), t, 0.45)
    t += 0.45; k += 1
song = [64, 64, 65, 67, 67, 65, 64, 62, 60, 60, 62, 64, 64, 62, 62]
sing = wt(8, "singing"); t = sing
for j, m in enumerate(song):
    if t > B[10] + 0.6: break
    add(music, tone(hz(m + (0.4 if j % 3 == 0 else -0.3)), 0.34, "voice", 0.3, 0.02, vib=0.5) * 0.6, t, 0.10); t += 0.32
add(music, sum(tone(hz(m), 1.6, "pad", 2, 0.05) for m in (60, 64, 67, 72)), won, 0.22)
# E: music box at night, eerie at the reveal
box = [79, 76, 72, 76, 74, 71, 67, 71]
t, j = B[11] + 0.2, 0
while t < B[12] + 0.6:
    add(music, tone(hz(box[j % 8]), 1.0, "box", 0.5), t, 0.10); t += 0.42; j += 1
rev = wt(11, "had") - 0.15
dr = sum(tone(hz(m), END - rev, "pad", 4, 0.6) for m in (49, 50, 61))
add(music, dr, rev, 0.20)
music[int(31.05 * SR):] = 0

# SFX
def rewind(d=0.35):
    tt = T(d); f = 2400 - 1900 * tt / d
    chirp = np.sign(np.sin(2 * np.pi * np.cumsum(f * (1 + 0.3 * np.sin(2 * np.pi * 40 * tt))) / SR))
    return lp(chirp, 3) * 0.4 * np.sin(np.pi * tt / d) + lp(rng.standard_normal(len(tt)), 20) * 0.5 * np.sin(np.pi * tt / d)
def pop():
    tt = T(0.12); f = 450 + 1200 * tt / 0.12; return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(0.12, 0.002, 0.04)
def chime(base, steps=(0, 4, 7, 12), gap=0.06):
    out = np.zeros(int((gap * len(steps) + 0.9) * SR))
    for i, s in enumerate(steps): add(out, tone(base * 2 ** (s / 12), 0.9, "sine", 0.35), i * gap)
    return out
def splash():
    n = int(0.45 * SR); w = lp(rng.standard_normal(n), 6) * np.exp(-T(0.45) * 9); return w
def thud(): tt = T(0.3); return np.sin(2 * np.pi * (70 + 60 * np.exp(-tt * 25)) * tt) * np.exp(-tt * 14) + lp(rng.standard_normal(len(tt)), 30) * np.exp(-tt * 20) * 0.6
def laugh(d):
    n = int(d * SR); x = np.zeros(n)
    for v in range(7):
        f0 = 180 + rng.random() * 220; rate = 4.5 + rng.random() * 2.5; ph = rng.random() * 6
        tt = np.arange(n) / SR; amp = np.clip(np.sin(2 * np.pi * rate * tt + ph), 0, 1) ** 2
        x += (np.sin(2 * np.pi * f0 * tt) * 0.5 + lp(rng.standard_normal(n), 4) * 0.5) * amp
    return lp(x, 3) / 7 * np.minimum(1, np.linspace(0, 6, n)) * np.minimum(1, np.linspace(6, 0, n))
def applause(d):
    n = int(d * SR); x = np.zeros(n)
    for _ in range(int(d * 260)):
        i = int(rng.random() * (n - 800)); x[i:i + 800] += lp(rng.standard_normal(800), 2) * np.exp(-np.arange(800) / 120)
    return x * np.minimum(1, np.linspace(0, 4, n)) * np.minimum(1, np.linspace(3, 0, n)) * 0.25
def whoosh(d=0.3):
    n = int(d * SR); return lp(rng.standard_normal(n), 25) * np.sin(np.pi * np.linspace(0, 1, n)) ** 2 * 1.3
def sting():
    tt = T(1.6); return (np.sin(2 * np.pi * 41 * tt) * np.exp(-tt * 2.5) + sum(np.sin(2 * np.pi * hz(m) * tt) for m in (73, 74, 80)) * 0.15 * np.exp(-tt * 1.5))

add(sfx, splash(), 0.25, 0.5)
add(sfx, rewind(0.32), wt(0, "undo"), 0.5); add(sfx, chime(1046, (0, 7, 12), 0.04), wt(0, "undo") + 0.3, 0.2)
add(sfx, rewind(0.25), wt(1, "undo"), 0.5); add(sfx, chime(1175, (0, 4, 7, 12), 0.04), wt(1, "undo") + 0.25, 0.22)
add(sfx, pop(), wt(2, "one") + 0.3, 0.25); add(sfx, chime(880), wt(2, "just"), 0.22)
add(sfx, thud(), wt(3, "saving") + 0.15, 0.6); add(sfx, pop(), wt(3, "just"), 0.3)
for k in range(10): add(sfx, tone(2000 + k * 60, 0.05, "sine", 0.02), wt(4, "for") + 0.25 + k * 0.15, 0.12)
add(sfx, laugh(1.6), wt(6, "everyone") - 0.05, 0.42)
add(sfx, chime(660, (12, 7, 4, 0), 0.05), used, 0.3); add(sfx, rewind(0.5), wt(7, "it"), 0.5); add(sfx, rewind(0.45), B[8] + 0.05, 0.5)
add(sfx, applause(2.6), won - 0.05, 0.6); add(sfx, pop(), won, 0.4)
for b in (B[2], B[3], B[4], B[5], B[6], B[9], B[11]): add(sfx, whoosh(0.3), b - 0.15, 0.10)
add(sfx, sting(), 31.05, 0.85)

v, vsr = sf.read(os.path.join(HERE, "voice.wav"))
v = np.interp(np.arange(0, len(v), vsr / SR), np.arange(len(v)), v)
voice = np.zeros(N); voice[:min(N, len(v))] = v[:N]; voice = voice / np.max(np.abs(voice)) * 0.9
venv = np.convolve(np.abs(voice), np.ones(4800) / 4800, mode="same"); duck = 1 - 0.55 * np.clip(venv / 0.06, 0, 1)
music = music / (np.max(np.abs(music)) + 1e-9) * 0.42
out = voice + music * duck + sfx * 0.85
out = np.tanh(out * 1.1) / np.tanh(1.1); out = out / np.max(np.abs(out)) * 0.95
sf.write(os.path.join(HERE, "mix.wav"), np.stack([out, out], 1), SR)
print("mix", round(len(out) / SR, 2), "s")
