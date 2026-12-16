"""Episode 3 compositor. usage: python3 compose.py <shot> | still <shot> <frame>"""
import sys, os, json, math, subprocess
sys.path.insert(0, os.environ.get("BLOCKY_KIT", "/home/claude/kit"))
import cairocffi as cairo
from PIL import Image
from overlay import *

HERE = os.path.dirname(os.path.abspath(__file__))
WORDS = json.load(open(os.path.join(HERE, "voice.wav.words.json")))
LINES = json.load(open(os.path.join(HERE, "voice.wav.json")))
B = [0, 2.67, 5.35, 8.70, 10.51, 12.50, 15.09, 17.42, 19.22, 21.65, 23.25, 25.96, 28.80, 31.42, 33.31, 36.20, 39.10, 40.84, 42.14, 44.33, 47.53, 49.13, 50.90, 54.87, 57.07, 60.57]
FPS = 30
PHRASES = build_phrases(WORDS, LINES)
END_BLACK = 60.2

def wt(line, word, nth=0):
    ws = [w for w in WORDS if w[3] == line and w[2].lower() == word.lower()]
    return max(ws[min(nth, len(ws) - 1)][0], LINES[line]["start"])

def anchor(A, name):
    a = A.get(name)
    if not a or not a[3] or not (-200 < a[0] < W + 200) or a[1] > H + 100: return None
    return a

def head_boxes(A, avoid):
    for name, a in A.items():
        if a[3] and -200 < a[0] < W + 200:
            s = a[2]; avoid.append((a[0] - 0.8 * s, a[1], a[0] + 0.8 * s, a[1] + 1.9 * s))

def ft(i, f): return B[i] + (f - 1) / FPS

def ov(i, c, t, f, A, M, avoid):
    if "boops" in M:
        a = anchor(A, M["who"])
        for b in M["boops"]:
            if a: boop(c, a[0], a[1] + 0.4 * a[2], t, ft(i, b), 120 if i != 7 else 140)
        if any(0 <= t - ft(i, b) < 0.06 for b in M["boops"]): c.set_source_rgba(1, 0.6, 0.9, 0.25); c.paint()
    if i == 0:
        a = anchor(A, "oldman")
        if a: r = bubble(c, "I'm 39!", a[0], a[1], t, 0.3, ft(0, M["boops"][0]) + 0.5, 92, 1); r and avoid.append(r)
    elif i == 1:
        a = anchor(A, "teacher")
        if a: r = bubble(c, "I LOVE it!", a[0], a[1], t, B[1] + 0.2, wt(1, "boop") + 0.4, 84, 1); r and avoid.append(r)
    elif i == 2:
        a = anchor(A, "friend")
        if a: r = bubble(c, "I'm NOT scared!", a[0], a[1], t, B[2] + 0.2, wt(2, "boop", 1) + 0.4, 78, 1); r and avoid.append(r)
    elif i == 3:
        a = anchor(A, "kid")
        if a: sparkles(c, a[0], a[1] + 0.6 * a[2], t, 12, 260, (1, 1, 0.6), 4)
        counter(c, "LIES: 0", W / 2, 330, 130, hx("#35D45A"))
    elif i == 4:
        a = anchor(A, "dad")
        if a and t > wt(4, "made"): stink(c, a[0], a[1] + 2.6 * a[2], t, clamp((t - wt(4, "made")) / 0.4))
    elif i == 5:
        stink(c, 820, 1520, t, 1.0)
    elif i == 6:
        a = anchor(A, "kid")
        if a: sweat(c, a[0] + 0.75 * a[2], a[1] + 0.5 * a[2], a[2] * 0.9, t, ft(6, M.get("sweat", 30)))
    elif i == 8:
        stink(c, 300, 1300, t, 1.0)
        a = anchor(A, "dad")
        if a and t > wt(8, "then") + 0.25: outlined_text(c, "...", a[0] + 0.9 * a[2], a[1] - 30, 110, (1, 1, 1))
    elif i == 9:
        a = anchor(A, "kid")
        if a: sparkles(c, a[0], a[1] + 1.5 * a[2], t, 10, 200, (1, 0.9, 0.5), 6)
    elif i == 24:
        a = anchor(A, "mom")
        lb = ft(24, M.get("lie_bubble", 20))
        if a: r = bubble(c, "Mmm, I LOVE meatloaf!", a[0], a[1], t, lb, ft(24, M["boops"][0]) + 0.3, 76, -1); r and avoid.append(r)
    if "pops" in M:
        a = anchor(A, M["who"])
        for b in M["pops"]:
            if a: puff(c, a[0], a[1] + 0.6 * a[2], t, ft(i, b)); float_text(c, "POP!", a[0] + 150, a[1] - 40, ft(i, b), t, hx("#35D45A"), 130)
        if any(0 <= t - ft(i, b) < 0.06 for b in M["pops"]): c.set_source_rgba(0.5, 1, 0.6, 0.22); c.paint()
    if "say" in M:
        txt, f0, f1 = M["say"]; a = anchor(A, "kid")
        if a: r = bubble(c, txt, a[0], a[1], t, ft(i, f0), ft(i, f1), 74 if len(txt) < 22 else 64, 1); r and avoid.append(r)
    if i == 10:
        counter(c, "LIES: 1", W / 2, 330, 120, hx("#FF4B4B"))
    elif i == 12 and "bulb" in M:
        a = anchor(A, "kid"); t0 = ft(12, M["bulb"])
        if a and t >= t0: bulb(c, clamp(a[0] - 1.5 * a[2], 140, W - 140), clamp(a[1] + 0.5 * a[2], 300, H - 300), t, t0)
    elif i == 13:
        a = anchor(A, "kid"); t0 = ft(13, M.get("arrow", 10)) - 0.4
        if a and t >= t0: up_arrow(c, a[0] - 1.6 * a[2], a[1] + 1.2 * a[2], a[2] * 1.6, t, t0)
        counter(c, "TRUTH = TALLER?", W / 2, 330, 96, hx("#35D45A"))
    elif i == 16:
        a = anchor(A, "friend")
        if a: outlined_text(c, "!!", a[0] + 0.9 * a[2], a[1] - 20 + 8 * math.sin(t * 9), 130, hx("#FF4B4B"))
    elif i == 17:
        a = anchor(A, "kid")
        if a: spotlight(c, a[0], a[1] + 1.3 * a[2], 2.2 * a[2], 0.6)
        counter(c, "TRUTHS LEFT: 1", W / 2, 330, 110, hx("#FFD23D"))
    elif i in (18, 19):
        a = anchor(A, "dad")
        if i == 18 and a and t > wt(18, "made"): stink(c, a[0], a[1] + 2.6 * a[2], t, clamp((t - wt(18, "made")) / 0.4))
        if i == 19: stink(c, 560, 1500, t, 0.8)
    elif i == 21:
        a = anchor(A, "dad")
        if a and t > wt(21, "laughed") + 0.3: tears(c, a[0], a[1] + 0.9 * a[2], a[2], t, clamp((t - wt(21, "laughed") - 0.3) / 0.3))
    elif i == 22:
        a = anchor(A, "dad")
        for (f0, f1, txt) in M.get("whisper", []):
            if a: r = bubble(c, txt, a[0], a[1], t, ft(22, f0), ft(22, f1), 66 if len(txt) < 12 else 58, -1); r and avoid.append(r)
    elif i == 23 and "sting" in M:
        t0 = wt(23, "mom")
        for nm in ("kid", "dad"):
            a = anchor(A, nm)
            if a and t > t0: outlined_text(c, "!", a[0] + 0.7 * a[2], a[1] - 30, int(150 * min(1, (t - t0) / 0.12)), hx("#FFD23D"))

def bulb(c, x, y, t, t0):
    k = clamp((t - t0) / 0.2); s = back_out(k) * 1.7
    c.save(); c.translate(x, y); c.scale(s, s)
    c.arc(0, 0, 70, 0, 7); c.set_source_rgb(1, 0.9, 0.3); c.fill_preserve(); c.set_source_rgb(0, 0, 0); c.set_line_width(8); c.stroke()
    rrect(c, -34, 60, 68, 50, 10); c.set_source_rgb(0.75, 0.75, 0.8); c.fill_preserve(); c.set_source_rgb(0, 0, 0); c.stroke()
    c.restore()

def up_arrow(c, x, y, h, t, t0):
    k = back_out(clamp((t - t0) / 0.25)); hh = h * k; w = h * 0.28; bob = 10 * math.sin(t * 7)
    c.move_to(x - w / 2, y + bob); c.line_to(x - w / 2, y - hh * 0.6 + bob); c.line_to(x - w, y - hh * 0.6 + bob); c.line_to(x, y - hh + bob)
    c.line_to(x + w, y - hh * 0.6 + bob); c.line_to(x + w / 2, y - hh * 0.6 + bob); c.line_to(x + w / 2, y + bob); c.close_path()
    c.set_source_rgb(0.21, 0.83, 0.35); c.fill_preserve(); c.set_source_rgb(0, 0, 0); c.set_line_width(8); c.stroke()

def draw(i, img, t, f, A, M):
    surf = cairo.ImageSurface.create_for_data(img, cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf); avoid = []
    head_boxes(A, avoid); ov(i, c, t, f, A, M, avoid)
    vignette(c, 0.22 if i != 2 else 0.4)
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
