"""Score + sound design for ep1 v3, mixed under the narration. Writes mix.wav (48 kHz stereo)."""
import numpy as np, soundfile as sf, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
WORDS = json.load(open(os.path.join(HERE, "voice.wav.words.json")))
LINES = json.load(open(os.path.join(HERE, "voice.wav.json")))
B = [0, 3.09, 5.38, 8.39, 10.82, 12.66, 15.03, 17.93, 20.71, 22.50, 24.92, 28.36, 31.76, 36.40]
SR = 48000; END = B[-1]; N = int(END * SR)
rng = np.random.default_rng(7)
def wt(line, word, nth=0):
    ws = [w for w in WORDS if w[3] == line and w[2].lower() == word.lower()]
    return max(ws[min(nth, len(ws) - 1)][0], LINES[line]["start"])
def T(n): return np.arange(int(n * SR)) / SR
def env(n, a=0.005, d=0.3, s=0.0):
    t = T(n); return np.minimum(1, t / max(a, 1e-4)) * (s + (1 - s) * np.exp(-t / d))
def add(buf, sig, t, g=1.0):
    i = int(t * SR); j = min(len(buf), i + len(sig))
    if 0 <= i < len(buf): buf[i:j] += sig[:j - i] * g
def lp(x, k=8):
    return np.convolve(x, np.ones(k) / k, mode="same")
def note(f, dur, kind="ep", d=0.5, a=0.004):
    t = T(dur); ph = 2 * np.pi * f * t
    if kind == "ep":      # electric-piano-ish
        s = np.sin(ph + 0.6 * np.sin(2 * ph) * np.exp(-t * 4)) + 0.25 * np.sin(2 * ph)
    elif kind == "piano":
        s = np.sin(ph) + 0.35 * np.sin(2 * ph) * np.exp(-t * 2) + 0.15 * np.sin(3 * ph) * np.exp(-t * 4)
    elif kind == "bass": s = np.sin(ph) + 0.2 * np.sin(2 * ph)
    elif kind == "pad": s = sum(np.sin(2 * np.pi * f * (1 + dd) * t) for dd in (-0.004, 0, 0.004)) / 3
    else: s = np.sin(ph)
    return s * env(dur, a, d, 0.0 if kind != "pad" else 0.8)
def hz(m): return 440 * 2 ** ((m - 69) / 12)

music = np.zeros(N); sfx = np.zeros(N)
# ---------------- A: upbeat 100 bpm, 0 -> 20.72 (tape stop)
bpm = 104; beat = 60 / bpm
prog = [(60, 64, 67, 71), (57, 60, 64, 67), (53, 57, 60, 64), (55, 59, 62, 65)]  # Cmaj7 Am7 Fmaj7 G7
A_END = B[8] + 0.02
t, k = 0.35, 0
while t < A_END:
    ch = prog[(k // 4) % 4]
    if k % 4 == 0:
        for m in ch: add(music, note(hz(m), beat * 4, "ep", 1.2), t, 0.10)
        add(music, note(hz(ch[0] - 24), beat * 2, "bass", 0.6), t, 0.32)
    if k % 4 == 2: add(music, note(hz(ch[0] - 24 + 7), beat * 2, "bass", 0.6), t, 0.26)
    # arp
    add(music, note(hz(ch[(k * 2) % 4] + 12), beat, "ep", 0.25), t + beat * 0.5, 0.07)
    # drums
    if k % 2 == 0:
        kt = T(0.25); add(music, np.sin(2 * np.pi * (55 + 90 * np.exp(-kt * 30)) * kt) * np.exp(-kt * 12), t, 0.55)
    else:
        sn = lp(rng.standard_normal(int(0.18 * SR)), 3) * env(0.18, 0.001, 0.05); add(music, sn, t, 0.18)
    hh = np.diff(rng.standard_normal(int(0.05 * SR) + 1)) * env(0.05, 0.001, 0.015); add(music, hh, t + beat / 2, 0.08)
    t += beat; k += 1
# tape stop: pitch the last 0.45 s down to nothing
ts0 = int((A_END - 0.45) * SR); ts1 = int(A_END * SR)
seg = music[ts0:ts1].copy(); L = len(seg)
pos = np.cumsum(np.linspace(1.0, 0.0, L)); pos = np.clip(pos, 0, L - 1)
music[ts0:ts1] = np.interp(pos, np.arange(L), seg) * np.linspace(1, 0.2, L)
music[ts1:] = 0
# ---------------- B: heartbeat + low drone through the mirror reveal
def thump(f=55): tt = T(0.22); return np.sin(2 * np.pi * f * tt) * np.exp(-tt * 18)
t = B[9] - 0.2
while t < B[10] + 0.3:
    add(music, thump(), t, 0.7); add(music, thump(50), t + 0.22, 0.45); t += 0.86
add(music, note(hz(36), B[10] - B[8], "pad", 3.0, a=0.8), B[8] + 0.3, 0.16)
# ---------------- C: warm piano (Am F C G), dad sees -> sits
pc = [(57, 64, 69), (53, 60, 65), (48, 55, 64), (55, 59, 62)]
t, k = B[10] + 0.1, 0
while t < B[12] - 0.2:
    ch = pc[(k // 4) % 4]
    add(music, note(hz(ch[k % 3] + 12), 1.4, "piano", 0.9), t, 0.14 if t > wt(11, "sat") - 0.3 else 0.10)
    if k % 4 == 0: add(music, note(hz(ch[0] - 12), 2.4, "piano", 1.6), t, 0.16)
    t += 0.48; k += 1
add(music, note(hz(57), B[12] - wt(11, "sat"), "pad", 3, a=1.2), wt(11, "sat"), 0.10)
# ---------------- D: ominous drone + glitch, final boom
dr = sum(note(hz(m), END - B[12], "pad", 5, a=1.5) for m in (33, 34, 45))
add(music, dr, B[12], 0.16)
wh = lp(rng.standard_normal(int((END - B[12]) * SR)), 60) * np.linspace(0, 1, int((END - B[12]) * SR)) ** 2
add(music, wh, B[12], 0.25)
music[int(35.92 * SR):] *= 0

# ---------------- SFX
def beep(f=880, n=2):
    out = np.zeros(int(0.5 * SR))
    for i in range(n):
        s = np.sign(np.sin(2 * np.pi * (f - i * 220) * T(0.11))) * env(0.11, 0.002, 0.08); add(out, lp(s, 4), i * 0.16)
    return out
def pop():
    tt = T(0.12); f = 450 + 1200 * tt / 0.12; return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(0.12, 0.002, 0.04)
def chime(base, steps=(0, 4, 7, 12), gap=0.06):
    out = np.zeros(int((gap * len(steps) + 0.9) * SR))
    for i, s in enumerate(steps):
        f = base * 2 ** (s / 12); add(out, note(f, 0.9, "sine", 0.35) + 0.4 * note(2 * f, 0.9, "sine", 0.2), i * gap)
    return out
def whoosh(d=0.35, up=True):
    n = int(d * SR); w = lp(rng.standard_normal(n), 25); tt = np.linspace(0, 1, n)
    return w * (np.sin(np.pi * tt) ** 2) * 1.4
def riser(d):
    tt = T(d); f = 200 + 1400 * (tt / d) ** 2
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + lp(rng.standard_normal(len(tt)), 6) * 0.3) * (tt / d) ** 1.5
def boom(d=1.6, f=42):
    tt = T(d); return (np.sin(2 * np.pi * (f + 40 * np.exp(-tt * 8)) * tt) * np.exp(-tt * 2.2) + lp(rng.standard_normal(len(tt)), 40) * np.exp(-tt * 5) * 0.8)
def sparkle(d=1.2, seed=1):
    r = np.random.default_rng(seed); out = np.zeros(int(d * SR))
    for i in range(14): add(out, note(1800 + r.random() * 2400, 0.25, "sine", 0.08), i * d / 16, 0.5)
    return out
def glitch(d=0.9):
    out = np.zeros(int(d * SR)); i = 0
    while i < len(out):
        L = int(SR * (0.02 + rng.random() * 0.06)); seg = np.sign(rng.standard_normal(L)) * (rng.random() > 0.4)
        out[i:i + L] = seg[:len(out) - i] * 0.6; i += L + int(SR * rng.random() * 0.04)
    return lp(out, 2)
def power_down(d):
    out = np.zeros(int(d * SR)); n = 9
    for i in range(n): add(out, np.sign(np.sin(2 * np.pi * (900 - i * 80) * T(0.07))) * env(0.07, 0.002, 0.05) * 0.5, i * d / n)
    return lp(out, 4)

add(sfx, beep(), 0.3, 0.32); add(sfx, beep(), 1.55, 0.26)
for b in B[1:12]: add(sfx, whoosh(0.32), b - 0.16, 0.10)
for j in range(3): add(sfx, pop(), wt(1, "everyone") + j * 0.16, 0.35)
add(sfx, chime(1046, (0, 7, 12), 0.05), wt(1, "only") + 0.05, 0.22)
add(sfx, pop(), wt(2, "green"), 0.35); add(sfx, beep(520, 1), wt(2, "red"), 0.25)
add(sfx, chime(784, (0, 4, 7, 12, 16)), wt(3, "charge"), 0.2)
add(sfx, chime(784), wt(4, "five"), 0.3); add(sfx, chime(880), wt(5, "ten"), 0.3); add(sfx, chime(988), wt(6, "twenty"), 0.32)
add(sfx, boom(0.6, 70), B[7] + 0.05, 0.35)                  # FRIDAY stamp
hit = wt(7, "hundred") - 0.1
add(sfx, riser(hit - B[7] - 0.2), B[7] + 0.2, 0.25)
add(sfx, boom(1.4, 48), hit, 0.75); add(sfx, chime(523, (0, 4, 7, 12, 16, 19, 24), 0.05), hit, 0.35); add(sfx, sparkle(1.4, 2), hit + 0.05, 0.5)
add(sfx, power_down(wt(9, "lost") + 0.1 - wt(9, "every")), wt(9, "every"), 0.35)
add(sfx, boom(1.0, 38), wt(9, "lost"), 0.45)
add(sfx, sparkle(0.6, 3), wt(10, "see") - 0.05, 0.45)
add(sfx, sparkle(1.6, 5), wt(11, "sat") + 0.1, 0.32)
add(sfx, glitch(0.9), wt(12, "no") - 0.1, 0.22); add(sfx, glitch(0.5), wt(12, "all"), 0.2)
add(sfx, boom(1.8, 36), 35.92, 0.9)

# ---------------- voice + mix
v, vsr = sf.read(os.path.join(HERE, "voice.wav"))
v = np.interp(np.arange(0, len(v), vsr / SR), np.arange(len(v)), v)
voice = np.zeros(N); voice[:min(N, len(v))] = v[:N]; voice = voice / np.max(np.abs(voice)) * 0.9
venv = np.convolve(np.abs(voice), np.ones(4800) / 4800, mode="same")
duck = 1 - 0.55 * np.clip(venv / 0.06, 0, 1)
music = music / (np.max(np.abs(music)) + 1e-9) * 0.42
out = voice + music * duck + sfx * 0.85
out = np.tanh(out * 1.1) / np.tanh(1.1)
out = out / np.max(np.abs(out)) * 0.95   # no clipping; loudness is set at mux time
L_ = out.copy(); R_ = out.copy()
sf.write(os.path.join(HERE, "mix.wav"), np.stack([L_, R_], 1), SR)
print("mix", round(len(out) / SR, 2), "s  peak", round(float(np.max(np.abs(out))), 3))
