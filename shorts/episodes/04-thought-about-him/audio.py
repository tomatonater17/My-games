"""Episode 4 score + SFX. Writes mix.wav."""
import numpy as np, soundfile as sf, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
WORDS = json.load(open(os.path.join(HERE, "voice.wav.words.json")))
LINES = json.load(open(os.path.join(HERE, "voice.wav.json")))
B = [0, 4.17, 5.68, 8.39, 10.14, 12.77, 15.62, 18.33, 20.6, 22.38, 25.54, 29.37, 31.13, 32.78, 34.4,
     35.72, 37.58, 38.34, 39.95, 41.46, 43.47, 46.23, 47.47, 51.21, 53.29, 55.0, 57.3, 59.3, 60.93, 64.03]
SR = 48000; END = B[-1]; N = int(END * SR); rng = np.random.default_rng(9)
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
def pluck(f, d=0.5, dec=0.18):
    t = T(d); ph = 2 * np.pi * f * t
    return (np.sin(ph) + 0.5 * np.sin(2 * ph) * np.exp(-t * 8) + 0.25 * np.sin(3 * ph) * np.exp(-t * 12)) * env(d, 0.002, dec)
def keys(f, d=1.2):   # soft piano-ish
    t = T(d); ph = 2 * np.pi * f * t
    return (np.sin(ph) + 0.3 * np.sin(2 * ph) * np.exp(-t * 3) + 0.1 * np.sin(3 * ph) * np.exp(-t * 5)) * env(d, 0.006, 0.5)
def tuba(f, d=0.35):
    t = T(d); ph = 2 * np.pi * f * t; return (np.sin(ph) + 0.6 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)) * env(d, 0.02, 0.2) * 0.6
def blip(f0, f1, d=0.18):
    t = T(d); f = f0 + (f1 - f0) * (t / d); return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, 0.003, 0.08)
def whoosh(d=0.3):
    n = int(d * SR); return lp(rng.standard_normal(n), 25) * np.sin(np.pi * np.linspace(0, 1, n)) ** 2 * 1.3
def trombone(m, d):
    t = T(d); f = hz(m) * (1 - 0.06 * (t / d)) * (1 + 0.012 * np.sin(2 * np.pi * 6 * t)); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + 0.6 * np.sin(2 * ph) + 0.35 * np.sin(3 * ph) + 0.2 * np.sin(4 * ph)) * env(d, 0.03, d * 0.7, 0.3)
def crowd(d):
    n = int(d * SR); x = np.zeros(n); tt = np.arange(n) / SR
    for v in range(8):
        f0 = 200 + rng.random() * 300; rate = 3 + rng.random() * 4; ph = rng.random() * 6
        x += (np.sin(2 * np.pi * f0 * tt) * 0.4 + lp(rng.standard_normal(n), 3) * 0.6) * np.clip(np.sin(2 * np.pi * rate * tt + ph), 0, 1)
    return lp(x, 3) / 8 * np.minimum(1, np.linspace(0, 6, n)) * np.minimum(1, np.linspace(3, 0, n))
def thud(): return blip(140, 50, 0.25) * 1.4 + lp(rng.standard_normal(int(0.25 * SR)), 6) * env(0.25, 0.001, 0.04) * 0.5
def ticks(t0, t1, buf, g=0.25):
    t = t0; k = 0
    while t < t1:
        add(buf, blip(1800 + k * 6, 1500 + k * 6, 0.03), t, g); t += max(0.03, 0.09 - k * 0.004); k += 1
def chime(t, buf, g=0.3):
    for j, m in enumerate((84, 88, 91, 96)): add(buf, keys(hz(m), 1.4), t + j * 0.07, g)

music = np.zeros(N); sfx = np.zeros(N)
# 1) playful groove: hook through the cookies / mysterious bit
def groove(t0, t1, prog_, gain=1.0, mel_=None, bpm=124):
    bt = 60 / bpm; t, k = t0, 0
    while t < t1:
        ch = prog_[(k // 4) % len(prog_)]
        if k % 2 == 0: add(music, tuba(hz(ch[0] - 24)), t, 0.5 * gain)
        else:
            for m in ch: add(music, pluck(hz(m), 0.25, 0.08), t, 0.09 * gain)
        if mel_ and k % 2 == 1: add(music, pluck(hz(mel_[(k // 2) % len(mel_)]), 0.4, 0.15), t + bt / 2, 0.11 * gain)
        t += bt; k += 1
groove(0.05, B[10] - 0.1, [(60, 64, 67), (65, 69, 72), (67, 71, 74), (60, 64, 67)], 1.0, [72, 74, 76, 79, 76, 74, 72, 67])
# 2) the lonely night + Dad's number: slow soft keys
def pad(t0, t1, chords, step=1.6, g=0.16):
    t, k = t0, 0
    while t < t1:
        for m in chords[k % len(chords)]: add(music, keys(hz(m), step + 0.6), t, g)
        t += step; k += 1
pad(B[10], B[15], [(57, 60, 64), (53, 57, 60), (55, 59, 62), (52, 55, 59)])
# 3) the dad montage: warm and moving
groove(B[15], B[20] - 0.1, [(62, 66, 69), (67, 71, 74), (64, 67, 71), (62, 66, 69)], 0.75, [74, 76, 78, 81, 78, 76, 74, 69], 110)
# 4) mirror: sad keys
pad(B[20], B[23], [(57, 60, 64), (53, 57, 60), (50, 53, 57), (52, 55, 59)], 1.8, 0.15)
# 5) making it right: building, hopeful groove to the end
groove(B[23], B[26] - 0.1, [(60, 64, 67), (65, 69, 72), (67, 71, 74), (69, 72, 76)], 0.9, [72, 76, 79, 84, 79, 76, 74, 72], 132)
pad(B[26], B[27], [(57, 60, 64)], 1.0, 0.12)
groove(B[27] + 0.3, END - 0.6, [(60, 64, 67), (65, 69, 72), (67, 71, 74), (60, 64, 67)], 1.0, [72, 74, 76, 79, 76, 74, 72, 67], 128)
for j, m in enumerate((72, 76, 79, 84)): add(music, pluck(hz(m), 0.7, 0.3), END - 0.9 + j * 0.06, 0.25)

# SFX
for t in (wt(0, "head") + 0.0, wt(0, "head") + 0.2, wt(0, "head") + 0.4, wt(0, "head") + 0.6): add(sfx, blip(700, 1100, 0.12), t, 0.25)
add(sfx, blip(800, 1300, 0.14), wt(1, "two"), 0.35); add(sfx, blip(800, 1300, 0.14), wt(2, "one"), 0.35)
z = wt(3, "zero")
for j, (m, d) in enumerate(((58, 0.25), (57, 0.25), (56, 0.25), (55, 0.7))): add(sfx, trombone(m, d), z + 0.25 + j * 0.22, 0.3)
add(sfx, whoosh(0.45), wt(5, "backflip"), 0.25); add(sfx, crowd(1.4), wt(5, "everyone"), 0.3); ticks(wt(5, "fourteen") - 0.5, wt(5, "fourteen"), sfx, 0.15)
add(sfx, thud(), B[6] + (wt(6, "face") - B[6]), 0.7)
for j, (m, d) in enumerate(((60, 0.2), (55, 0.5))): add(sfx, trombone(m, d), wt(6, "zero") + j * 0.2, 0.25)
ticks(wt(7, "twenty") - 0.5, wt(7, "twenty"), sfx, 0.15); add(sfx, crowd(1.0), wt(7, "cookies"), 0.2)
add(sfx, blip(900, 250, 0.4), wt(8, "ran"), 0.3)
ticks(wt(13, "three") - 0.1, wt(13, "seven") + 0.2, sfx, 0.2); chime(wt(13, "seven") + 0.15, sfx, 0.25)
for t0 in (B[15], B[16], B[17]):
    for k in range(5): add(sfx, blip(1200, 1600, 0.06), t0 + 0.15 + k * 0.32, 0.12)
add(sfx, blip(600, 200, 0.3), wt(17, "broke"), 0.3)
add(sfx, keys(hz(45), 2.0), wt(19, "zero"), 0.35)
ticks(wt(25, "three") - 0.1, wt(25, "eight") + 0.15, sfx, 0.2); chime(wt(25, "eight") + 0.1, sfx, 0.3)
for b in B[1:-1]: add(sfx, whoosh(0.28), b - 0.14, 0.08)

v, vsr = sf.read(os.path.join(HERE, "voice.wav"))
v = np.interp(np.arange(0, len(v), vsr / SR), np.arange(len(v)), v)
voice = np.zeros(N); voice[:min(N, len(v))] = v[:N]; voice = voice / np.max(np.abs(voice)) * 0.9
venv = np.convolve(np.abs(voice), np.ones(4800) / 4800, mode="same"); duck = 1 - 0.55 * np.clip(venv / 0.06, 0, 1)
music = music / (np.max(np.abs(music)) + 1e-9) * 0.40
out = voice + music * duck + sfx * 0.85
out = np.tanh(out * 1.1) / np.tanh(1.1); out = out / np.max(np.abs(out)) * 0.95
sf.write(os.path.join(HERE, "mix.wav"), np.stack([out, out], 1), SR)
print("mix", round(len(out) / SR, 2), "s")
