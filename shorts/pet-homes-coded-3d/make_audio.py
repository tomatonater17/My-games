"""Synthesize short effects, place them on the cues from data/sfx.json, mix with the voice -> audio/mix.wav"""
import json, numpy as np, soundfile as sf
SR = 48000
rng = np.random.default_rng(7)
def T(d): return np.arange(int(d * SR)) / SR
def env(n, a=0.004, r=None):
    e = np.ones(n); k = max(1, int(a * SR)); e[:k] = np.linspace(0, 1, k)
    if r: e *= np.exp(-np.arange(n) / (r * SR))
    return e
def sweep(f0, f1, d, r=0.05):
    t = T(d); f = np.geomspace(f0, f1, len(t)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.002, r)
def noise(d): return rng.standard_normal(int(d * SR))
def lp(x, a):  # one-pole low-pass, a in (0,1)
    y = np.zeros_like(x); acc = 0.0
    for i, v in enumerate(x): acc += a * (v - acc); y[i] = acc
    return y
def bp(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))
def clicks(d, rate, f=3200, amp=1.0):
    out = np.zeros(int(d * SR)); t = 0.0
    while t < d - 0.02:
        c = bp(noise(0.012), f * 0.7, f * 1.3) * env(int(0.012 * SR), 0.0005, 0.003); i = int(t * SR); out[i:i + len(c)] += c * amp * (0.6 + 0.4 * rng.random()); t += 1 / rate * (0.6 + 0.8 * rng.random())
    return out
def norm(x, peak=1.0): return x / (np.abs(x).max() + 1e-9) * peak

FX = {
  'pop': lambda: norm(sweep(520, 1250, 0.09, 0.03), 0.55),
  'pop2': lambda: norm(sweep(800, 1700, 0.08, 0.025), 0.45),
  'bigpuff': lambda: norm(bp(noise(0.6), 200, 2500) * env(int(0.6 * SR), 0.01, 0.15) + 2 * np.r_[sweep(140, 60, 0.3, 0.1), np.zeros(int(0.3 * SR))], 0.8),
  'tick': lambda: norm(bp(noise(0.015), 2500, 6000) * env(int(0.015 * SR), 0.0005, 0.003), 0.28),
  'ding': lambda: norm((np.sin(2 * np.pi * 1320 * T(0.45)) + 0.6 * np.sin(2 * np.pi * 1980 * T(0.45))) * env(int(0.45 * SR), 0.002, 0.12), 0.35),
  'buzz': lambda: norm(np.sign(np.sin(2 * np.pi * 150 * T(0.28))) * env(int(0.28 * SR), 0.005, 0.12), 0.25),
  'bubble': lambda: norm(sweep(380, 900, 0.14, 0.06) * (1 + 0.3 * np.sin(2 * np.pi * 30 * T(0.14))), 0.4),
  'glitch': lambda: norm(np.round(bp(noise(0.3), 300, 5000) * 4) / 4 * env(int(0.3 * SR), 0.003, 0.1), 0.35),
  'rewind': lambda: norm(np.sin(2 * np.pi * np.cumsum(np.geomspace(300, 1400, int(0.8 * SR)) * (1 + 0.15 * np.sin(2 * np.pi * 14 * T(0.8)))) / SR) * env(int(0.8 * SR), 0.02, 0.6) + 0.3 * bp(noise(0.8), 1000, 6000), 0.45),
  'whoosh': lambda: norm(bp(noise(0.28), 400, 2500) * np.sin(np.pi * np.linspace(0, 1, int(0.28 * SR))) ** 2, 0.16),
  'thump': lambda: norm(sweep(120, 45, 0.3, 0.09) + 0.4 * np.r_[bp(noise(0.03), 1000, 4000) * env(int(0.03 * SR), 0.001, 0.008), np.zeros(int(0.27 * SR))][:int(0.3 * SR)], 0.8),
  'clink': lambda: norm((np.sin(2 * np.pi * 2600 * T(0.35)) + 0.7 * np.sin(2 * np.pi * 3900 * T(0.35))) * env(int(0.35 * SR), 0.001, 0.07), 0.4),
  'scratch': lambda: norm(bp(noise(0.35), 500, 4000) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 18 * T(0.35)))) * env(int(0.35 * SR), 0.002, 0.2), 0.55),
  'spray': lambda: norm(bp(noise(0.45), 3000, 12000) * env(int(0.45 * SR), 0.01, 0.2), 0.3),
  'scoop': lambda: norm(bp(noise(0.4), 300, 1800) * np.sin(np.pi * np.linspace(0, 1, int(0.4 * SR))), 0.3),
  'scrape': lambda: clicks(1.8, 16, 1800, 0.25),
  'nibble': lambda: clicks(1.6, 9, 2400, 0.25),
  'skitter': lambda: clicks(0.8, 24, 3800, 0.18),
}
S = json.load(open('data/sfx.json'))
voice, vsr = sf.read('audio/vo.wav'); voice = voice.astype(np.float32)
vo = np.interp(np.arange(0, len(voice), vsr / SR), np.arange(len(voice)), voice)
N = int((S['end'] + 0.1) * SR); mix = np.zeros(N); fx = np.zeros(N)
mix[:min(N, len(vo))] += vo[:N]
cache = {}
for t, k in [x for x in S['list'] if x[1] != 'pour']:
    if k not in cache: cache[k] = FX[k]()
    x = cache[k] if k not in ('scrape', 'nibble', 'skitter', 'glitch', 'whoosh') else FX[k]()
    i = int(t * SR); j = min(N, i + len(x)); fx[i:j] += x[:j - i]
# sand pour: rumbling noise between the pour cues
p0 = [t for t, k in S['list'] if k == 'pour'][0]; p1 = S['pourEnd']
n = int((p1 - p0 + 0.4) * SR); pr = lp(noise((p1 - p0 + 0.4)), 0.08) * 6
e = np.minimum(1, np.minimum(np.arange(n) / (0.15 * SR), (n - np.arange(n)) / (0.4 * SR)))
fx[int(p0 * SR):int(p0 * SR) + n] += norm(pr * e, 0.25)
mix += fx * 0.55
mix = mix / np.abs(mix).max() * 0.95
sf.write('audio/mix.wav', mix.astype(np.float32), SR)
print('mix', round(N / SR, 2), 's')
