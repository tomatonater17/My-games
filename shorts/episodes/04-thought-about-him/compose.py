"""Episode 4 compositor: thought-count bubbles over heads, captions, extras.
usage: python3 compose.py <shot> | still <shot> <frame>"""
import sys, os, json, math, subprocess
sys.path.insert(0, os.environ.get("BLOCKY_KIT", "/home/claude/kit"))
import cairocffi as cairo
from PIL import Image
from overlay import *

HERE = os.path.dirname(os.path.abspath(__file__))
WORDS = json.load(open(os.path.join(HERE, "voice.wav.words.json")))
LINES = json.load(open(os.path.join(HERE, "voice.wav.json")))
B = [0, 4.17, 5.68, 8.39, 10.14, 12.77, 15.62, 18.33, 20.6, 22.38, 25.54, 29.37, 31.13, 32.78, 34.4,
     35.72, 37.58, 38.34, 39.95, 41.46, 43.47, 46.23, 47.47, 51.21, 53.29, 55.0, 57.3, 59.3, 60.93, 64.03]
FPS = 30
PHRASES = build_phrases(WORDS, LINES)
END_BLACK = 63.75
GOLD, GREY = hx("#FFD23D"), hx("#9AA3AF")

def ft(i, f): return B[i] + (f - 1) / FPS

def anchor(A, name):
    a = A.get(name)
    if not a or not a[3] or not (-200 < a[0] < W + 200) or a[1] > H + 100: return None
    return a

def value_at(keys, f, full=False):
    """Keys [[frame, value], ...]: hidden before the first key, counts up into each later key over 14 frames."""
    if not keys or f < keys[0][0]: return None, 0.0
    v = keys[0][1]; since = f - keys[0][0]
    for (f0, v0), (f1, v1) in zip(keys, keys[1:]):
        if f >= f1: v = v1; since = f - f1; continue
        span = max(1, f1 - f0) if full else 14
        if f >= f1 - span: v = round(v0 + (v1 - v0) * ease((f - (f1 - span)) / span)); since = 99
        else: v = v0
        break
    return v, since

def thought(c, x, y, v, s=1.0, pop=1.0, glow=0.0, t=0.0):
    """A thought cloud with a number. 0 = grey, normal = white, 100+ = gold."""
    txt = str(v); size = 92 * s
    c.select_font_face("Anton", 0, 0); c.set_font_size(size); e = c.text_extents(txt)
    w = max(e[2] + 70 * s, 130 * s); h = size * 1.35
    bg = GREY if v == 0 else (GOLD if v >= 100 else (1, 1, 1))
    c.new_path(); c.save(); c.translate(x, y); c.scale(pop, pop)
    if glow > 0: rays(c, 0, 0, t, (1, 0.9, 0.4), 0.28 * glow)
    for (dx, dy, r) in ((-w * 0.18, h * 0.72, 14 * s), (-w * 0.3, h * 0.98, 8 * s)):   # little trail circles toward the head
        c.new_path(); c.arc(dx, dy, r, 0, 7); c.set_source_rgb(*bg); c.fill_preserve(); c.set_source_rgb(0, 0, 0); c.set_line_width(5 * s); c.stroke()
    c.new_path(); rrect(c, -w / 2, -h / 2, w, h, h * 0.48)
    c.set_source_rgb(*bg); c.fill_preserve(); c.set_source_rgb(0, 0, 0); c.set_line_width(7 * s); c.stroke()
    col = (1, 1, 1) if v == 0 else (0.12, 0.1, 0.12)
    c.move_to(-e[2] / 2 - e[0], -(e[1] + e[3] / 2)); c.set_source_rgb(*col); c.show_text(txt)
    c.restore(); c.new_path()
    return (x - w / 2 * pop, y - h / 2 * pop, x + w / 2 * pop, y + h / 2 * pop)

def ov(i, c, t, f, A, M, avoid):
    big = M.get("big")
    for name, keys in M.get("nums", {}).items():
        a = anchor(A, name); v, since = value_at(keys, f, full=(name == big))
        if a is None or v is None: continue
        s = 1.55 if name == big else max(0.8, min(1.0, a[2] / 120))
        pop = back_out(min(1, (f - keys[0][0]) / 6)) if f - keys[0][0] < 6 else 1.0
        glow = clamp((t - ft(i, M["glow"])) / 0.3) if "glow" in M else 0.0
        y = a[1] - 70 * s
        r = thought(c, a[0], max(150, y), v, s, pop, glow if name == big else 0.0, t); avoid.append(r)
        if M.get("plus") == name:   # "+1" thoughts floating up
            for k in range(6):
                t0 = B[i] + 0.15 + k * 0.32
                float_text(c, "+1", a[0] + (-170, 160, -110, 190, -200, 120)[k] * s, y - 20 - (k % 3) * 40, t0, t, GOLD, 70)
    if "counter" in M:
        txt, fr = M["counter"]
        if f >= fr:
            if "tally" in M:
                (f0, v0), (f1, v1) = M["tally"][0], M["tally"][-1]
                txt = txt + str(round(v0 + (v1 - v0) * clamp((f - f0) / max(1, f1 - f0))))
            k = back_out(min(1, (f - fr) / 6)); c.save(); c.translate(W / 2, 330); c.scale(k, k)
            counter(c, txt, 0, 0, 100, GOLD if "tally" in M else (1, 1, 1)); c.restore()
    if "confetti" in M: confetti(c, ft(i, M["confetti"]), t)
    if i == 0 and t > 3.3:
        pass

def draw(i, img, t, f, A, M):
    surf = cairo.ImageSurface.create_for_data(img, cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf); avoid = []
    for name, a in A.items():
        if a[3] and -200 < a[0] < W + 200 and name not in M.get("nums", {}):
            s = a[2]; avoid.append((a[0] - 0.8 * s, a[1], a[0] + 0.8 * s, a[1] + 1.9 * s))
    ov(i, c, t, f, A, M, avoid)
    vignette(c, 0.45 if M.get("dark") else 0.22)
    caption(c, PHRASES, t, avoid)
    if t >= END_BLACK: c.set_source_rgb(0, 0, 0); c.paint()
    surf.flush()

def load(i, f):
    im = Image.open(os.path.join(HERE, "frames", f"S{i:02d}", f"f_{f:04d}.jpg")).convert("RGB")
    r, g, b = im.split(); return bytearray(Image.merge("RGBA", (b, g, r, Image.new("L", im.size, 255))).tobytes())

def meta(i):
    p = os.path.join(HERE, "frames", f"S{i:02d}", "meta.json"); return json.load(open(p)) if os.path.exists(p) else {}

def render_shot(i):
    n = round((B[i + 1] - B[i]) * FPS)
    A = json.load(open(os.path.join(HERE, "frames", f"S{i:02d}", "anchors.json"))); M = meta(i)
    out = os.path.join(HERE, "comp", f"S{i:02d}.mp4"); tmp = out[:-4] + ".part.mp4"; os.makedirs(os.path.dirname(out), exist_ok=True)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
    for f in range(1, n + 1):
        img = load(i, f); draw(i, img, ft(i, f), f, A.get(str(f), {}), M); p.stdin.write(bytes(img))
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)
    print("composited", i, n)

if __name__ == "__main__":
    if sys.argv[1] == "still":
        i, f = int(sys.argv[2]), int(sys.argv[3])
        A = json.load(open(os.path.join(HERE, "frames", f"S{i:02d}", "anchors.json")))
        img = load(i, f); draw(i, img, ft(i, f), f, A.get(str(f), {}), meta(i))
        im = Image.frombytes("RGBA", (W, H), bytes(img)); b, g, r, _ = im.split()
        Image.merge("RGB", (r, g, b)).save(os.path.join(HERE, "stills", f"C{i:02d}_{f:03d}.jpg"))
    else:
        render_shot(int(sys.argv[1]))
