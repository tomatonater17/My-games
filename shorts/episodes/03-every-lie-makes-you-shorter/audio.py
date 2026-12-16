"""Episode 3 comedy score + SFX. Writes mix.wav."""
import numpy as np, soundfile as sf, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
WORDS = json.load(open(os.path.join(HERE, "voice.wav.words.json")))
LINES = json.load(open(os.path.join(HERE, "voice.wav.json")))
B = [0, 2.67, 5.35, 8.70, 10.51, 12.50, 15.09, 17.42, 19.22, 21.65, 23.25, 25.96, 28.80, 31.42, 33.31, 36.20, 39.10, 40.84, 42.14, 44.33, 47.53, 49.13, 50.90, 54.87, 57.07, 60.57]
SR = 48000; END = B[-1]; N = int(END * SR); rng = np.random.default_rng(5)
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
def tuba(f, d=0.35):
    t = T(d); ph = 2 * np.pi * f * t; return (np.sin(ph) + 0.6 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)) * env(d, 0.02, 0.2) * 0.6

music = np.zeros(N); sfx = np.zeros(N)
# bouncy oom-pah groove until "Dad stared" (record scratch)
stop = wt(8, "dad") - 0.05
beat = 60 / 128; prog = [(60, 64, 67), (65, 69, 72), (67, 71, 74), (60, 64, 67)]
mel = [72, 74, 76, 79, 76, 74, 72, 67]
t, k = 0.05, 0
while t < stop:
    ch = prog[(k // 4) % 4]
    if k % 2 == 0: add(music, tuba(hz(ch[0] - 24)), t, 0.5)
    else:
        for m in ch: add(music, pluck(hz(m), 0.25, 0.08), t, 0.09)
    if k % 2 == 1: add(music, pluck(hz(mel[(k // 2) % 8]), 0.4, 0.15), t + beat / 2, 0.11)
    t += beat; k += 1
# tension lull while dad asks "is it good?" (thinner: only ticks)
music[int(wt(5, "be") * SR):int(B[7] * SR)] *= 0.35
music[int(stop * SR):] = 0
# pizza jingle
pz = wt(9, "pizza")
for j, m in enumerate((72, 76, 79, 84)): add(music, pluck(hz(m), 0.6, 0.25), pz - 0.1 + j * 0.09, 0.22)
t = pz + 0.45; k = 0
while t < B[10] - 0.1:
    add(music, pluck(hz([72, 76, 79, 76][k % 4]), 0.3, 0.1), t, 0.1); t += beat / 2; k += 1
def groove(t0, t1, prog_, gain=1.0, mel_=None, bpm=128):
    bt = 60 / bpm; t, k = t0, 0
    while t < t1:
        ch = prog_[(k // 4) % len(prog_)]
        if k % 2 == 0: add(music, tuba(hz(ch[0] - 24)), t, 0.5 * gain)
        else:
            for m in ch: add(music, pluck(hz(m), 0.25, 0.08), t, 0.09 * gain)
        if mel_ and k % 2 == 1: add(music, pluck(hz(mel_[(k // 2) % len(mel_)]), 0.4, 0.15), t + bt / 2, 0.11 * gain)
        t += bt; k += 1
# tiny and sad: slow minor
groove(B[10] + 0.05, B[12] - 0.1, [(57, 60, 64), (53, 57, 60), (52, 55, 59), (57, 60, 64)], 0.8, None, 96)
# the idea: rising arpeggio, then a hopeful major groove
idea = wt(12, "idea")
for j, m in enumerate((67, 71, 74, 79, 83)): add(music, pluck(hz(m), 0.5, 0.2), idea + j * 0.07, 0.2)
groove(B[13] - 0.2, B[17] - 0.1, [(62, 66, 69), (67, 71, 74), (64, 67, 71), (62, 66, 69)], 1.0, [74, 76, 78, 81, 78, 76, 74, 69], 136)
# one truth left: heartbeat tension until "hate"
hate = wt(19, "hate")
t = B[17] + 0.1
while t < hate:
    add(sfx, np.sin(2 * np.pi * 55 * T(0.18)) * env(0.18, 0.005, 0.05), t, 0.55); add(sfx, np.sin(2 * np.pi * 50 * T(0.15)) * env(0.15, 0.005, 0.04), t + 0.22, 0.4); t += 0.85
# laughing, whisper: warm groove
groove(B[21] + 0.05, B[23] - 0.15, [(60, 64, 67), (65, 69, 72), (67, 71, 74), (60, 64, 67)], 0.7, mel, 120)
# the turn to Mom: dun dun DUN
stg = wt(23, "mom")
for j, (m, d) in enumerate(((48, 0.25), (47, 0.25), (44, 0.9))): add(sfx, tuba(hz(m), d) * 1.6, stg - 0.5 + j * 0.27, 0.6)
groove(B[24] + 0.05, 59.1, [(60, 64, 67), (65, 69, 72)], 0.6, None, 128)
def popsfx(pitch=1.0):
    return blip(260 * pitch, 1000 * pitch, 0.16) + 0.4 * blip(520 * pitch, 2000 * pitch, 0.16)

def blip(f0, f1, d=0.18):
    t = T(d); f = f0 + (f1 - f0) * (t / d); return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, 0.003, 0.08)
def boopsfx(pitch=1.0):
    return blip(900 * pitch, 260 * pitch, 0.2) + 0.4 * blip(1800 * pitch, 520 * pitch, 0.2)
def scratch():
    d = 0.45; t = T(d); f = 1200 * np.abs(np.sin(2 * np.pi * 3 * t)) + 200
    return lp(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * rng.standard_normal(len(t)) * 0.5, 3) * env(d, 0.01, 0.2)
def trombone(m, d):
    t = T(d); f = hz(m) * (1 - 0.06 * (t / d)) * (1 + 0.012 * np.sin(2 * np.pi * 6 * t)); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + 0.6 * np.sin(2 * ph) + 0.35 * np.sin(3 * ph) + 0.2 * np.sin(4 * ph)) * env(d, 0.03, d * 0.7, 0.3)
def whoosh(d=0.3):
    n = int(d * SR); return lp(rng.standard_normal(n), 25) * np.sin(np.pi * np.linspace(0, 1, n)) ** 2 * 1.3
def laugh_track(d):
    n = int(d * SR); x = np.zeros(n); tt = np.arange(n) / SR
    for v in range(6):
        f0 = 160 + rng.random() * 260; rate = 4 + rng.random() * 3; ph = rng.random() * 6
        x += (np.sin(2 * np.pi * f0 * tt) * 0.5 + lp(rng.standard_normal(n), 4) * 0.5) * np.clip(np.sin(2 * np.pi * rate * tt + ph), 0, 1) ** 2
    return lp(x, 3) / 6 * np.minimum(1, np.linspace(0, 5, n)) * np.minimum(1, np.linspace(4, 0, n))

add(sfx, boopsfx(1.0), wt(0, "lie") + 0.12, 0.45); add(sfx, boopsfx(0.9), wt(0, "shorter") + 0.1, 0.4)
add(sfx, boopsfx(1.0), wt(1, "boop"), 0.5)
add(sfx, boopsfx(1.0), wt(2, "boop", 0), 0.5); add(sfx, boopsfx(0.85), wt(2, "boop", 1), 0.5)
for j in range(4): add(sfx, boopsfx(1.0 - j * 0.14), wt(7, "boop", j), 0.55)
add(sfx, scratch(), stop, 0.5)
add(sfx, laugh_track(1.6), wt(9, "pizza") + 0.1, 0.22)
for b in (B[1], B[2], B[3], B[4], B[9], B[10]): add(sfx, whoosh(0.28), b - 0.14, 0.10)
add(sfx, boopsfx(0.8), wt(24, "tall") + 0.3, 0.55)
for j, (m, d) in enumerate(((58, 0.3), (57, 0.3), (56, 0.3), (55, 0.9))): add(sfx, trombone(m, d), 59.25 + j * 0.26, 0.34)
add(sfx, popsfx(1.0), wt(14, "pop"), 0.5)
add(sfx, popsfx(1.0), wt(15, "pop", 0), 0.5); add(sfx, popsfx(1.15), wt(15, "pop", 1), 0.5)
for j in range(4): add(sfx, popsfx(1.0 + j * 0.15), wt(20, "pop", j) + 0.16, 0.3)
add(sfx, scratch(), hate + 0.15, 0.45)
add(sfx, laugh_track(1.8), B[21] + 0.1, 0.25)
for b in B[11:25]: add(sfx, whoosh(0.28), b - 0.14, 0.10)

v, vsr = sf.read(os.path.join(HERE, "voice.wav"))
v = np.interp(np.arange(0, len(v), vsr / SR), np.arange(len(v)), v)
voice = np.zeros(N); voice[:min(N, len(v))] = v[:N]; voice = voice / np.max(np.abs(voice)) * 0.9
venv = np.convolve(np.abs(voice), np.ones(4800) / 4800, mode="same"); duck = 1 - 0.55 * np.clip(venv / 0.06, 0, 1)
music = music / (np.max(np.abs(music)) + 1e-9) * 0.42
out = voice + music * duck + sfx * 0.85
out = np.tanh(out * 1.1) / np.tanh(1.1); out = out / np.max(np.abs(out)) * 0.95
sf.write(os.path.join(HERE, "mix.wav"), np.stack([out, out], 1), SR)
print("mix", round(len(out) / SR, 2), "s")
