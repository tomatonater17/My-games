"""Composite the 2D layer over the Blender frames, per shot, and encode.
usage: python3 compose.py <shot>   (or 'still <shot> <frame>' for a PNG check)"""
import sys, os, json, math, subprocess
sys.path.insert(0, "/home/claude/kit")
import cairocffi as cairo
from PIL import Image
from overlay import *

HERE = os.path.dirname(os.path.abspath(__file__))
WORDS = json.load(open(os.path.join(HERE, "voice.wav.words.json")))
LINES = json.load(open(os.path.join(HERE, "voice.wav.json")))
B = [0, 3.09, 5.38, 8.39, 10.82, 12.66, 15.03, 17.93, 20.71, 22.50, 24.92, 28.36, 31.76, 36.40]
FPS = 30
PHRASES = build_phrases(WORDS, LINES)
END_BLACK = 35.92

def wt(line, word, nth=0):
    ws = [w for w in WORDS if w[3] == line and w[2].lower() == word.lower()]
    return max(ws[min(nth, len(ws) - 1)][0], LINES[line]["start"])

def anchor(A, name):
    a = A.get(name)
    if not a or not a[3] or not (-200 < a[0] < W + 200) or a[1] > H + 100: return None
    return a

def bw(a, k=1.7, lo=110, hi=250): return clamp(a[2] * k, lo, hi)

def hud(c, A, name, pct, t, pop=1.0, warm=False, k=1.7, lo=110, hi=250, avoid=None, label=True, alpha=1.0):
    a = anchor(A, name)
    if not a: return None
    y = max(a[1] - 6, 200)
    r = battery(c, a[0], y, pct, bw(a, k, lo, hi), t, pop, label, alpha, warm)
    if avoid is not None and r: avoid.append(r)
    return a

def charge(t, t0, p0, p1, dur=0.6): return p0 + (p1 - p0) * ease((t - t0) / dur)

def head_boxes(A, avoid):
    for name, a in A.items():
        if a[3] and -200 < a[0] < W + 200:
            s = a[2]; avoid.append((a[0] - 0.8 * s, a[1], a[0] + 0.8 * s, a[1] + 1.9 * s))

# ------------------------------------------------------------------ per-shot overlay
def ov(i, c, t, A, avoid):
    if i == 0:   # hook: 1% blinking, red pulse
        hud(c, A, "dad", 1, t, pop=(t - 0.25) / 0.25, k=1.3, hi=240, avoid=avoid)
        pulse = 0.5 + 0.5 * math.sin(t * 2.4 * 2 * math.pi)
        vignette(c, 0.18 * pulse, (0.8, 0.05, 0.05))
    elif i == 1:  # batteries pop over everyone
        for j, (nm, p) in enumerate((("lady", 72), ("oldman", 14), ("teen", 95))):
            hud(c, A, nm, p, t, pop=(t - wt(1, "everyone") - j * 0.16) / 0.22, k=1.6, lo=95, hi=180, avoid=avoid)
        a = anchor(A, "kid")
        if a and t > wt(1, "only"):
            glint(c, a[0] - 0.3 * a[2], a[1] + 0.75 * a[2], wt(1, "only") + 0.05, t, 60)
            glint(c, a[0] + 0.3 * a[2], a[1] + 0.75 * a[2], wt(1, "only") + 0.1, t, 60)
    elif i == 2:
        hud(c, A, "jogger", 94, t, pop=(t - wt(2, "green")) / 0.22, avoid=avoid, lo=120)
        hud(c, A, "worker", 4, t, pop=(t - wt(2, "red")) / 0.22, avoid=avoid, lo=120)
    elif i == 3:
        a = anchor(A, "kid")
        if a and t > wt(3, "charge"): sparkles(c, a[0] + 1.2 * a[2], a[1] - 0.3 * a[2], t, 8, 130, (1, 0.95, 0.5), 2)
    elif i == 4:
        five = wt(4, "five"); a = hud(c, A, "dad", charge(t, five, 1, 6), t, avoid=avoid)
        if a: float_text(c, "+5%", a[0] + 230, a[1] - 40, five, t, GRN, 120)
    elif i == 5:
        ten = wt(5, "ten"); a = hud(c, A, "dad", charge(t, ten, 6, 16), t, avoid=avoid)
        if a: float_text(c, "+10%", a[0] - 250, a[1] - 40, ten, t, GRN, 120)
    elif i == 6:
        tw = wt(6, "twenty"); a = hud(c, A, "dad", charge(t, tw, 16, 36), t, avoid=avoid)
        if a: float_text(c, "+20%", a[0] + 250, a[1] - 40, tw, t, YEL, 120)
        k = anchor(A, "kid")
        if k and wt(6, "boring") - 0.2 < t: zzz(c, k[0] + 0.6 * k[2], k[1] + 0.1 * k[2], t, clamp((t - wt(6, "boring")) / 0.4))
    elif i == 7:
        stamp(c, "FRIDAY", B[7] + 0.05, t, y=820, size=250, col=hx("#FFE14D"), dur=0.62, rot=-5)
        hit = wt(7, "hundred") - 0.1
        rays(c, W / 2, 900, t, (1, 1, 0.75), 0.16 * ease((t - hit) / 0.3))
        a = hud(c, A, "dad", charge(t, B[7] + 0.5, 36, 52, 0.4) if t < hit else charge(t, hit, 52, 100, 0.35), t, avoid=avoid, k=1.5, hi=260)
        if t > hit:
            if a: sparkles(c, a[0], a[1] - 60, t, 18, 340, (0.7, 1, 0.7), 4)
            confetti(c, hit, t)
            if t - hit < 0.1: c.set_source_rgba(1, 1, 1, 0.75 * (1 - (t - hit) / 0.1)); c.paint()
    elif i == 8:  # music cuts: cooler, quieter frame
        c.set_source_rgba(0.1, 0.2, 0.35, 0.12); c.paint()
    elif i == 9:  # the reveal in the mirror
        t0, t1 = wt(9, "every"), wt(9, "lost") + 0.1
        p = 40 if t < t0 else max(2, 40 - 38 * ease((t - t0) / (t1 - t0)))
        # drain in visible steps
        if t0 <= t < t1: p = max(2, round(p / 4) * 4)
        a = hud(c, A, "kidR", p, t, pop=(t - B[9] - 0.05) / 0.2, k=1.6, hi=230, avoid=avoid)
        c.set_source_rgba(0.1, 0.2, 0.35, 0.12); c.paint()
        if t > t0: vignette(c, 0.3 * clamp((t - t0) / 1.2), (0.6, 0.0, 0.0))
    elif i == 10:
        hud(c, A, "kid", 2, t, avoid=avoid, k=1.5, lo=100, hi=200)
        a = anchor(A, "dad"); see = wt(10, "see")
        if a and t > see - 0.1:
            for sx in (-0.3, 0.3): glint(c, a[0] + sx * a[2], a[1] + 0.95 * a[2], see - 0.05, t, 0.35 * a[2])
    elif i == 11:  # warmth returns
        sat = wt(11, "sat")
        p = 2 if t < sat else min(45, 2 + 43 * ease((t - sat) / 2.2))
        a = hud(c, A, "kid", p, t, warm=t > sat, avoid=avoid, k=1.6, hi=200)
        if a and t > sat: sparkles(c, a[0], a[1] - 40, t, 10, 200, (1, 0.8, 0.45), 7, clamp((t - sat) / 0.5))
        g = cairo.RadialGradient(W / 2, 1100, 100, W / 2, 1100, 1100)
        g.add_color_stop_rgba(0, 1, 0.75, 0.35, 0.12 * clamp((t - sat) / 1.5)); g.add_color_stop_rgba(1, 1, 0.75, 0.35, 0)
        c.set_source(g); c.paint()
    elif i == 12:  # fog + the man with no battery
        fog(c, 0.42)
        a = anchor(A, "stranger"); no = wt(12, "no")
        if a and t > wt(12, "saw"):
            al = 1.0 if t < wt(12, "all") + 0.2 else clamp(1 - (t - wt(12, "all") - 0.2) / 0.3)
            if al > 0: empty_battery(c, a[0], max(a[1] - 10, 230), bw(a, 1.7, 120, 220), t, al)
        vignette(c, 0.45)

def draw(i, img, t, A):
    surf = cairo.ImageSurface.create_for_data(img, cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    avoid = []
    head_boxes(A, avoid)
    ov(i, c, t, A, avoid)
    if i not in (0, 12, 9): vignette(c, 0.22)
    caption(c, PHRASES, t, avoid)
    if t >= END_BLACK:
        c.set_source_rgb(0, 0, 0); c.paint()
    surf.flush()

def load(i, f):
    p = os.path.join(HERE, "frames", f"S{i:02d}", f"f_{f:04d}.jpg")
    im = Image.open(p).convert("RGB")
    r, g, b = im.split(); a = Image.new("L", im.size, 255)
    return bytearray(Image.merge("RGBA", (b, g, r, a)).tobytes())

def render_shot(i):
    n = round((B[i + 1] - B[i]) * FPS)
    A = json.load(open(os.path.join(HERE, "frames", f"S{i:02d}", "anchors.json")))
    out = os.path.join(HERE, "comp", f"S{i:02d}.mp4"); tmp = out[:-4] + ".part.mp4"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
    for f in range(1, n + 1):
        img = load(i, f); t = B[i] + (f - 1) / FPS
        draw(i, img, t, A.get(str(f), {})); p.stdin.write(bytes(img))
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)
    print("composited", i, n)

if __name__ == "__main__":
    if sys.argv[1] == "still":
        i, f = int(sys.argv[2]), int(sys.argv[3])
        A = json.load(open(os.path.join(HERE, "frames", f"S{i:02d}", "anchors.json")))
        img = load(i, f); draw(i, img, B[i] + (f - 1) / FPS, A.get(str(f), {}))
        Image.frombytes("RGBA", (W, H), bytes(img)).convert("RGB").save(os.path.join(HERE, "stills", f"C{i:02d}_{f:03d}.jpg"))
        # (channels are BGRA in memory; swap for preview)
        im = Image.open(os.path.join(HERE, "stills", f"C{i:02d}_{f:03d}.jpg")); r, g, b = im.split(); Image.merge("RGB", (b, g, r)).save(os.path.join(HERE, "stills", f"C{i:02d}_{f:03d}.jpg"))
    else:
        render_shot(int(sys.argv[1]))
