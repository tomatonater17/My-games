"""Episode 2 compositor: 2D layer over the Blender frames. usage: python3 compose.py <shot> | still <shot> <frame>"""
import sys, os, json, math, subprocess
sys.path.insert(0, os.environ.get("BLOCKY_KIT", "/home/claude/kit"))
import cairocffi as cairo
from PIL import Image
from overlay import *

HERE = os.path.dirname(os.path.abspath(__file__))
WORDS = json.load(open(os.path.join(HERE, "voice.wav.words.json")))
LINES = json.load(open(os.path.join(HERE, "voice.wav.json")))
B = [0, 1.60, 3.18, 5.81, 8.08, 10.80, 13.90, 16.28, 17.74, 19.76, 23.57, 25.57, 28.63, 31.50]
FPS = 30
PHRASES = build_phrases(WORDS, LINES)
END_BLACK = 31.05

def wt(line, word, nth=0):
    ws = [w for w in WORDS if w[3] == line and w[2].lower() == word.lower()]
    return max(ws[min(nth, len(ws) - 1)][0], LINES[line]["start"])

def anchor(A, name):
    a = A.get(name)
    if not a or not a[3] or not (-200 < a[0] < W + 200) or a[1] > H + 100: return None
    return a

def tile(a, k=1.15, lo=110, hi=210): return clamp(a[2] * k, lo, hi)

def hud(c, A, name, count, t, pop=1.0, col=CYAN, avoid=None, spin=0.0, label=None, k=1.15, hi=210):
    a = anchor(A, name)
    if not a: return None
    r = undo_hud(c, a[0], max(a[1] - 6, 260), tile(a, k, hi=hi), count, t, pop, col, spin=spin, label=label)
    if avoid is not None and r: avoid.append(r)
    return a

def head_boxes(A, avoid):
    for name, a in A.items():
        if a[3] and -200 < a[0] < W + 200:
            s = a[2]; avoid.append((a[0] - 0.8 * s, a[1], a[0] + 0.8 * s, a[1] + 1.9 * s))

def rw_strength(f, meta):
    if "rewind" not in meta: return 0
    a, b = meta["rewind"]
    if a <= f <= b: return 1.0
    if b < f <= b + 3: return 1 - (f - b) / 3
    return 0

def ov(i, c, src, t, f, A, M, avoid):
    s = rw_strength(f, M)
    if s > 0: vhs(c, src, t, s)
    if i == 0:
        u = wt(0, "undo")
        if t > u - 0.05: hud(c, A, "kid", 1, t, pop=(t - u + 0.05) / 0.2, avoid=avoid, spin=-clamp((t - u) / 0.35) * 6.28, label="UNDO!")
    elif i == 1:
        u = wt(1, "undo")
        if t > u - 0.05: hud(c, A, "kid", 1, t, pop=(t - u + 0.05) / 0.2, avoid=avoid, spin=-clamp((t - u) / 0.35) * 6.28, label="UNDO!")
    elif i == 2:
        u = wt(2, "undo"); one = wt(2, "just")
        a = hud(c, A, "kid", 1, t, pop=(t - u) / 0.25, avoid=avoid, k=1.4, hi=240)
        if a and t > one: sparkles(c, a[0], a[1] - 120, t, 10, 170, CYAN, 3)
    elif i == 3:
        sv = wt(3, "saving"); jc = wt(3, "just")
        if sv < t < jc + 0.2:
            blink = (t * 4) % 1 < 0.7
            if blink: hud(c, A, "kid", 1, t, pop=(t - sv) / 0.2, avoid=avoid, label="UNDO?", col=YEL)
        if jc - 0.05 < t < jc + 0.7:
            a = anchor(A, "kid")
            if a: float_text(c, "SAVED", a[0], a[1] - 90, jc, t, CYAN, 110)
    elif i == 4:
        d0, d1 = wt(4, "for") + 0.2, wt(4, "nothing")
        day = 1 if t < d0 else min(364, int(1 + 363 * ease((t - d0) / (d1 - d0))))
        c.set_source_rgba(0, 0, 0.1, 0.25 * abs(math.sin(t * 14)) * (1 if d0 < t < d1 else 0)); c.paint()
        counter(c, f"DAY {day}", W / 2, 520, 170, hx("#FFE14D"))
        undo_hud(c, W - 160, 380, 130, 1, t, 1.0)
    elif i == 5:
        a = anchor(A, "mia")
        if a: spotlight(c, a[0], a[1] + 1.6 * a[2], 2.4 * a[2], 0.55)
        if a and t > wt(5, "froze"): rising_words(c, ["...", "?"], t, wt(5, "froze") + 0.3, B[6], 7, 70, (1, 1, 1), (a[0] - 300, a[1] - 100, a[0] + 300, a[1] + 200))
    elif i == 6:
        cut_t = B[6] + (M.get("ran", 40) - 3) / FPS
        if t < cut_t: rising_words(c, ["HA", "HA HA", "HAHA"], t, wt(6, "everyone"), cut_t - 0.6, 11, 80, hx("#FFE14D"), (120, 1050, W - 360, 1500))
        a = anchor(A, "mia")
        if a and t > wt(6, "ran") - 0.2: tears(c, a[0], a[1] + 1.15 * a[2], a[2], t)
    elif i == 7:
        used = wt(7, "used")
        cnt = 1 if t < used else 0
        a = hud(c, A, "kid", cnt, t, pop=(t - B[7]) / 0.2, avoid=avoid, k=1.3, hi=230, spin=-clamp((t - used) / 0.4) * 6.28)
        if a and used < t < used + 0.12: c.set_source_rgba(0.7, 0.95, 1, 0.6 * (1 - (t - used) / 0.12)); c.paint()
        if t > wt(7, "it"): vhs(c, src, t, clamp((t - wt(7, "it")) / 0.25))
    elif i == 9:
        k = anchor(A, "kid"); m = anchor(A, "mia")
        sing = wt(8, "singing"); knew = wt(8, "voice")
        if k: notes(c, k[0], k[1], t, sing, 1.0, 2)
        if m: notes(c, m[0], m[1], t, knew, 1.0, 5, (1, 0.6, 0.85))
    elif i == 10:
        won = wt(9, "won")
        m = anchor(A, "mia")
        if m and t < won: notes(c, m[0], m[1], t, B[10], 1.0, 5, (1, 0.6, 0.85))
        rays(c, W / 2, 900, t, (1, 1, 0.75), 0.16 * ease((t - won) / 0.3))
        confetti(c, won, t)
        stamp(c, "WINNER!", won + 0.05, t, y=520, size=210, col=hx("#FFE14D"), dur=1.6, rot=-4)
    elif i == 11:
        c.set_source_rgba(0.05, 0.08, 0.25, 0.12); c.paint()
    elif i == 12:
        rev = B[12] + (M.get("reveal", 30) - 1) / FPS
        if t > rev:
            hud(c, A, "mia", 0, t, pop=(t - rev) / 0.3, col=PURPLE, avoid=avoid, k=1.25, hi=230)
            c.set_source_rgba(0.35, 0.05, 0.5, 0.18 * clamp((t - rev) / 0.4)); c.paint()
        vignette(c, 0.4)

def draw(i, img, t, f, A, M):
    surf = cairo.ImageSurface.create_for_data(img, cairo.FORMAT_ARGB32, W, H)
    src = cairo.ImageSurface.create_for_data(bytearray(img), cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf); avoid = []
    head_boxes(A, avoid)
    ov(i, c, src, t, f, A, M, avoid)
    if i not in (5, 12): vignette(c, 0.22)
    caption(c, PHRASES, t, avoid)
    if t >= END_BLACK: c.set_source_rgb(0, 0, 0); c.paint()
    surf.flush()

def load(i, f):
    im = Image.open(os.path.join(HERE, "frames", f"S{i:02d}", f"f_{f:04d}.jpg")).convert("RGB")
    r, g, b = im.split(); return bytearray(Image.merge("RGBA", (b, g, r, Image.new("L", im.size, 255))).tobytes())

def meta(i):
    p = os.path.join(HERE, "frames", f"S{i:02d}", "meta.json")
    return json.load(open(p)) if os.path.exists(p) else {}

def render_shot(i):
    n = round((B[i + 1] - B[i]) * FPS)
    A = json.load(open(os.path.join(HERE, "frames", f"S{i:02d}", "anchors.json"))); M = meta(i)
    out = os.path.join(HERE, "comp", f"S{i:02d}.mp4"); tmp = out[:-4] + ".part.mp4"; os.makedirs(os.path.dirname(out), exist_ok=True)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
    for f in range(1, n + 1):
        img = load(i, f); draw(i, img, B[i] + (f - 1) / FPS, f, A.get(str(f), {}), M); p.stdin.write(bytes(img))
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)
    print("composited", i, n)

if __name__ == "__main__":
    if sys.argv[1] == "still":
        i, f = int(sys.argv[2]), int(sys.argv[3])
        A = json.load(open(os.path.join(HERE, "frames", f"S{i:02d}", "anchors.json")))
        img = load(i, f); draw(i, img, B[i] + (f - 1) / FPS, f, A.get(str(f), {}), meta(i))
        im = Image.frombytes("RGBA", (W, H), bytes(img)); b, g, r, _ = im.split()
        Image.merge("RGB", (r, g, b)).save(os.path.join(HERE, "stills", f"C{i:02d}_{f:03d}.jpg"))
    else:
        render_shot(int(sys.argv[1]))
