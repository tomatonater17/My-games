"""2D overlay layer (reusable): battery HUDs, phrase captions, float text, stamps, confetti, fog, glitch.
Composited on top of the Blender frames using the per-frame 3D anchors."""
import cairocffi as cairo, math, random

W, H = 1080, 1920
def hx(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
RED, YEL, GRN = hx("#FF3B3B"), hx("#FFC52E"), hx("#35D45A")
def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def ease(t): t = clamp(t); return t * t * (3 - 2 * t)
def back_out(t):
    t = clamp(t); c = 1.7; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2

def rrect(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2); c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()

def outlined_text(c, txt, x, y, size, col, stroke=(0, 0, 0), sw=None, anchor="center", alpha=1.0, font="Anton"):
    c.select_font_face(font, 0, 0); c.set_font_size(size)
    e = c.text_extents(txt)
    tx = x - e[2] / 2 - e[0] if anchor == "center" else x
    ty = y - (e[1] + e[3] / 2)
    c.move_to(tx, ty); c.text_path(txt); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgba(*stroke, alpha); c.set_line_width(sw or size * 0.17); c.stroke_preserve()
    c.set_source_rgba(*col, alpha); c.fill()
    return e

def bat_color(p): return RED if p <= 20 else (YEL if p <= 60 else GRN)

def battery(c, cx, bottom, pct, w=170, t=0.0, pop=1.0, label=True, alpha=1.0, warm=False):
    if pop <= 0 or alpha <= 0: return None
    s = back_out(pop); w = w * s; h = w * 0.48
    x, y = cx - w / 2, bottom - h
    col = bat_color(pct)
    blink = pct <= 3 and (t * 2.4) % 1 > 0.55
    g = cairo.RadialGradient(cx, y + h / 2, 4, cx, y + h / 2, w)
    gc = (1.0, 0.75, 0.35) if warm else col
    g.add_color_stop_rgba(0, *gc, 0.55 * alpha * (0.35 if blink else 1)); g.add_color_stop_rgba(1, *gc, 0)
    c.set_source(g); c.arc(cx, y + h / 2, w, 0, 7); c.fill()
    rrect(c, x, y, w, h, h * 0.2); c.set_source_rgba(0.06, 0.07, 0.09, 0.92 * alpha); c.fill_preserve()
    c.set_source_rgba(*(RED if blink else (1, 1, 1)), alpha); c.set_line_width(max(4, w * 0.05)); c.stroke()
    rrect(c, x + w + w * 0.01, y + h * 0.3, w * 0.08, h * 0.4, w * 0.025); c.set_source_rgba(1, 1, 1, alpha); c.fill()
    pad = w * 0.075
    fw = max(w * 0.03, (w - 2 * pad) * clamp(pct / 100))
    if not blink:
        rrect(c, x + pad, y + pad, fw, h - 2 * pad, w * 0.035); c.set_source_rgba(*col, alpha); c.fill()
        c.rectangle(x + pad, y + pad, fw, (h - 2 * pad) * 0.3); c.set_source_rgba(1, 1, 1, 0.22 * alpha); c.fill()
    if label:
        outlined_text(c, f"{int(round(pct))}%", cx, y - w * 0.2, w * 0.36, col if not blink else (1, 1, 1), alpha=alpha)
    return (x - 10, y - w * 0.45, x + w + 20, y + h + 10)

def empty_battery(c, cx, bottom, w, t, alpha=1.0):
    """The stranger: an outline that can't find anything to show."""
    random.seed(int(t * 24))
    jx = (random.random() - 0.5) * 14 * alpha; jy = (random.random() - 0.5) * 6 * alpha
    h = w * 0.48; x, y = cx - w / 2 + jx, bottom - h + jy
    c.set_dash([w * 0.08, w * 0.06]); rrect(c, x, y, w, h, h * 0.2)
    c.set_source_rgba(0.85, 0.9, 1, 0.85 * alpha); c.set_line_width(w * 0.04); c.stroke(); c.set_dash([])
    if random.random() < 0.5:
        outlined_text(c, "?", cx + jx, y + h / 2, w * 0.42, (0.85, 0.9, 1), alpha=alpha)
    for _ in range(3):  # glitch slices
        yy = y + random.random() * h; c.rectangle(x - 20, yy, w + 40, 3 + random.random() * 6)
        c.set_source_rgba(random.random(), 1, 1, 0.35 * alpha); c.fill()

def float_text(c, txt, x, y, t0, t, col=GRN, size=120):
    a = t - t0
    if a < 0 or a > 1.5: return
    yy = y - a * 110; al = 1 if a < 1.1 else 1 - (a - 1.1) / 0.4
    sc = back_out(a / 0.22)
    c.save(); c.translate(x, yy); c.scale(sc, sc); outlined_text(c, txt, 0, 0, size, col, alpha=al); c.restore()

def stamp(c, txt, t0, t, y=760, size=230, col=(1, 1, 1), dur=1.0, rot=-6):
    a = t - t0
    if a < 0 or a > dur: return
    s = 1.9 - 0.9 * ease(a / 0.12); al = 1 if a < dur - 0.2 else (dur - a) / 0.2
    c.save(); c.translate(W / 2, y); c.rotate(math.radians(rot)); c.scale(s, s)
    outlined_text(c, txt, 0, 0, size, col, sw=size * 0.14, alpha=al); c.restore()

def confetti(c, t0, t, n=90, seed=3):
    a = t - t0
    if a < 0: return
    random.seed(seed)
    cols = [hx("#FF3B3B"), hx("#FFC52E"), hx("#35D45A"), hx("#3E7BD6"), hx("#B04FD1"), (1, 1, 1)]
    for i in range(n):
        x0 = random.random() * W; vy = 500 + random.random() * 700; vx = (random.random() - 0.5) * 300
        y = -60 + vy * a + 0.5 * 300 * a * a - random.random() * 500
        x = x0 + vx * a + 40 * math.sin(a * 6 + i)
        if y < -80 or y > H + 80: continue
        c.save(); c.translate(x, y); c.rotate(a * (3 + i % 5) + i)
        c.rectangle(-14, -7, 28, 14); c.set_source_rgb(*random.choice(cols)); c.fill(); c.restore()

def rays(c, cx, cy, t, col, alpha):
    if alpha <= 0: return
    c.save(); c.translate(cx, cy); c.rotate(t * 0.5)
    for i in range(18):
        c.move_to(0, 0); c.arc(0, 0, 2200, i * math.pi / 9, i * math.pi / 9 + math.pi / 22); c.close_path()
    c.set_source_rgba(*col, alpha); c.fill(); c.restore()

def sparkles(c, cx, cy, t, n=16, r=300, col=(1, 1, 0.7), seed=1, alpha=1.0):
    random.seed(seed)
    for i in range(n):
        a = random.random() * 6.28 + t * (0.5 + random.random())
        rr = r * (0.35 + random.random() * 0.75)
        x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.8
        s = 8 + 14 * abs(math.sin(t * 5 + i))
        c.save(); c.translate(x, y); c.rotate(t * 2 + i)
        c.move_to(0, -s); c.line_to(s * .25, -s * .25); c.line_to(s, 0); c.line_to(s * .25, s * .25)
        c.line_to(0, s); c.line_to(-s * .25, s * .25); c.line_to(-s, 0); c.line_to(-s * .25, -s * .25); c.close_path()
        c.set_source_rgba(*col, 0.9 * alpha); c.fill(); c.restore()

def glint(c, x, y, t0, t, size=70):
    a = t - t0
    if a < 0 or a > 0.6: return
    k = math.sin(clamp(a / 0.6) * math.pi); s = size * k
    c.save(); c.translate(x, y); c.rotate(a * 2)
    for ang in (0, math.pi / 2):
        c.save(); c.rotate(ang); c.move_to(-s, 0); c.line_to(0, -s * 0.12); c.line_to(s, 0); c.line_to(0, s * 0.12); c.close_path()
        c.set_source_rgba(1, 1, 1, 0.95); c.fill(); c.restore()
    c.restore()

def zzz(c, x, y, t, alpha=1.0):
    for i in range(3):
        a = (t * 0.8 + i / 3) % 1
        outlined_text(c, "z", x + i * 34 + a * 30, y - a * 160, 56 + i * 12, (1, 1, 1), alpha=alpha * math.sin(a * math.pi))

def vignette(c, strength=0.35, col=(0, 0, 0)):
    g = cairo.RadialGradient(W / 2, H / 2, 650, W / 2, H / 2, 1300)
    g.add_color_stop_rgba(0, *col, 0); g.add_color_stop_rgba(1, *col, strength)
    c.set_source(g); c.paint()

def fog(c, amount=0.35):
    g = cairo.LinearGradient(0, 600, 0, H)
    g.add_color_stop_rgba(0, 0.9, 0.93, 0.96, amount * 0.6); g.add_color_stop_rgba(1, 0.92, 0.94, 0.97, amount)
    c.set_source(g); c.paint()
    c.set_source_rgba(0.9, 0.93, 0.96, amount * 0.35); c.paint()

# ------------------------------------------------------------------ phrase captions
EMPH = {"one", "percent", "three", "years", "everyone", "only", "green", "happy", "red", "empty", "plan", "charge",
        "five", "ten", "twenty", "friday", "hundred", "mine", "lost", "too", "no", "battery", "plus", "breakfast", "chores", "golf"}

def build_phrases(words, lines, max_words=4, max_dur=1.35):
    """words: [(start, end, text, line)] -> phrases [(start, end, [(start, end, text)])]. Breaks at punctuation."""
    out, cur = [], []
    raw = {}
    for li, L in enumerate(lines): raw[li] = L["text"].replace('"', "").split()
    idx = {li: 0 for li in raw}
    for (s, e, w, li) in words:
        tok = raw[li][idx[li]] if idx[li] < len(raw[li]) else w; idx[li] += 1
        s = max(s, lines[li]["start"])
        cur.append((s, e, w, li))
        brk = tok[-1] in ".,?!" or len(cur) >= max_words or (cur[-1][1] - cur[0][0]) > max_dur
        if brk:
            out.append(cur); cur = []
    if cur: out.append(cur)
    phrases = []
    for i, p in enumerate(out):
        start = p[0][0]; end = p[-1][1] + 0.12
        if i + 1 < len(out): end = min(end, out[i + 1][0][0])
        phrases.append((start, end, [(a, b, w) for (a, b, w, _) in p]))
    return phrases

def caption(c, phrases, t, avoid=(), safe_top=230, safe_bottom=1560):
    ph = next((p for p in phrases if p[0] <= t < p[1]), None)
    if not ph: return
    start, end, ws = ph
    size = 104
    c.select_font_face("Anton", 0, 0); c.set_font_size(size)
    words = [w if w in ("I", "I'm", "I'd", "Dad", "Friday") else w.lower() for (_, _, w) in ws]
    space = max(c.text_extents(" ")[4], size * 0.36)
    widths = [c.text_extents(w)[4] for w in words]
    lines, cur, cw = [], [], 0
    for i, wd in enumerate(widths):
        if cur and cw + space + wd > W - 140: lines.append(cur); cur, cw = [], 0
        cur.append(i); cw += (space if len(cur) > 1 else 0) + wd
    lines.append(cur)
    lh = size * 1.12; block = lh * len(lines)
    def cost(y):
        y0, y1 = y - block / 2 - 20, y + block / 2 + 20
        return sum(max(0, min(y1, r[3]) - max(y0, r[1])) for r in avoid if r[2] > 140 and r[0] < W - 140)
    cands = [1300, 1420, 1180, 1520, 1060, 940]
    cy = min([y for y in cands if safe_top + block / 2 < y < safe_bottom - block / 2] or [1300], key=lambda y: (cost(y), cands.index(y)))
    pop = back_out((t - start) / 0.1)
    c.save(); c.translate(W / 2, cy); s = 0.82 + 0.18 * pop; c.scale(s, s)
    for li, ln in enumerate(lines):
        lw = sum(widths[i] for i in ln) + space * (len(ln) - 1)
        x = -lw / 2; y = -block / 2 + lh * (li + 0.5)
        for i in ln:
            a, b, w = ws[i]
            active = a - 0.02 <= t
            emph = w.lower().strip("'s") in EMPH or w.lower() in EMPH
            col = hx("#FFE14D") if (emph and active) else (1, 1, 1)
            c.save(); c.translate(x + widths[i] / 2, y)
            if a <= t < b + 0.05: c.scale(1.08, 1.08)
            outlined_text(c, words[i], 0, 0, size, col, sw=size * 0.2)
            c.restore()
            x += widths[i] + space
    c.restore()

# ------------------------------------------------------------------ ep2 additions (reusable)
PURPLE = hx("#B05CFF"); CYAN = hx("#38D8FF")

def undo_icon(c, cx, cy, r, col=(1, 1, 1), lw=None, spin=0.0):
    lw = lw or r * 0.28
    c.save(); c.translate(cx, cy); c.rotate(spin)
    c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgb(*col)
    c.arc(0, 0, r, math.radians(-200), math.radians(60)); c.stroke()
    a = math.radians(-200); hx_, hy_ = r * math.cos(a), r * math.sin(a)
    c.move_to(hx_ - lw * 1.3, hy_ - lw * 0.2); c.line_to(hx_ + lw * 0.2, hy_ + lw * 1.4); c.line_to(hx_ + lw * 1.1, hy_ - lw * 0.9); c.close_path(); c.fill()
    c.restore()

def undo_hud(c, cx, bottom, w, count=1, t=0.0, pop=1.0, col=CYAN, alpha=1.0, spin=0.0, label=None):
    """Ability HUD: rounded tile with an undo arrow and a count badge."""
    if pop <= 0 or alpha <= 0: return None
    s = back_out(pop); w *= s; x, y = cx - w / 2, bottom - w
    g = cairo.RadialGradient(cx, y + w / 2, 4, cx, y + w / 2, w * 1.1)
    g.add_color_stop_rgba(0, *col, 0.55 * alpha); g.add_color_stop_rgba(1, *col, 0); c.set_source(g); c.arc(cx, y + w / 2, w * 1.1, 0, 7); c.fill()
    rrect(c, x, y, w, w, w * 0.22); c.set_source_rgba(0.07, 0.08, 0.12, 0.92 * alpha); c.fill_preserve()
    c.set_source_rgba(*col, alpha); c.set_line_width(w * 0.06); c.stroke()
    undo_icon(c, cx, y + w * 0.52, w * 0.26, (1, 1, 1), spin=spin)
    bx, by, br = x + w * 0.92, y + w * 0.08, w * 0.24
    c.arc(bx, by, br, 0, 7); c.set_source_rgba(*(RED if count == 0 else GRN), alpha); c.fill_preserve()
    c.set_source_rgba(0, 0, 0, alpha); c.set_line_width(w * 0.04); c.stroke()
    outlined_text(c, str(count), bx, by, br * 1.4, (1, 1, 1), sw=br * 0.25, alpha=alpha)
    if label: outlined_text(c, label, cx, y - w * 0.22, w * 0.34, col, alpha=alpha)
    return (x - 10, y - w * 0.5, x + w + 30, y + w + 10)

def vhs(c, src, t, strength=1.0, label="REWIND"):
    """Rewind look: shear bands of the frame sideways, scanlines, tint, REWIND tag. src = copy of the frame."""
    if strength <= 0: return
    random.seed(int(t * 30))
    for _ in range(int(7 * strength)):
        y = random.random() * H; hh = 20 + random.random() * 90; dx = (random.random() - 0.5) * 120 * strength
        c.save(); c.rectangle(0, y, W, hh); c.clip(); c.set_source_surface(src, dx, 0); c.paint(); c.restore()
    c.set_source_rgba(0.2, 0.4, 1.0, 0.10 * strength); c.paint()
    for y in range(0, H, 6): c.rectangle(0, y, W, 2)
    c.set_source_rgba(0, 0, 0, 0.18 * strength); c.fill()
    y = (t * 2400) % (H + 200) - 100; c.rectangle(0, y, W, 14); c.set_source_rgba(1, 1, 1, 0.35 * strength); c.fill()
    if (t * 3) % 1 < 0.7:
        c.save(); c.translate(80, 200)
        for k in range(2):
            c.move_to(k * 46 + 40, 0); c.line_to(k * 46, 30); c.line_to(k * 46 + 40, 60); c.close_path()
        c.set_source_rgba(1, 1, 1, strength); c.fill()
        outlined_text(c, label, 120, 30, 64, (1, 1, 1), anchor="left", alpha=strength, sw=8)
        c.restore()

def spotlight(c, x, y, r, dark=0.55):
    g = cairo.RadialGradient(x, y, r * 0.5, x, y, r * 1.6)
    g.add_color_stop_rgba(0, 1, 0.97, 0.85, 0.10); g.add_color_stop_rgba(0.45, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, dark)
    c.set_source(g); c.paint()

def rising_words(c, words, t, t0, t1, seed=5, size=80, col=(1, 1, 1), area=(80, 700, W - 80, 1500)):
    if t < t0 or t > t1 + 1.2: return
    random.seed(seed)
    for i in range(len(words) * 3):
        st = t0 + random.random() * (t1 - t0); a = t - st
        if a < 0 or a > 1.2: continue
        x = area[0] + random.random() * (area[2] - area[0]); y = area[3] - (area[3] - area[1]) * random.random() - a * 160
        c.save(); c.translate(x, y); c.rotate((random.random() - 0.5) * 0.5); s = back_out(a / 0.2)
        c.scale(s, s); outlined_text(c, random.choice(words), 0, 0, size, col, alpha=clamp(1.3 - a)); c.restore()

def notes(c, x, y, t, t0, alpha=1.0, seed=2, col=(1, 0.9, 0.4)):
    if t < t0: return
    random.seed(seed)
    for i in range(6):
        a = ((t - t0) * 0.7 + i / 6) % 1
        nx = x + math.sin(a * 6 + i) * 70 + (i - 3) * 30; ny = y - a * 320
        al = alpha * math.sin(a * math.pi)
        c.save(); c.translate(nx, ny); c.set_source_rgba(*col, al)
        c.arc(0, 0, 16, 0, 7); c.fill(); c.rectangle(12, -60, 6, 60); c.fill()
        if i % 2: c.rectangle(12, -60, 30, 8); c.fill()
        c.restore()

def tears(c, x, y, s, t, alpha=1.0):
    for k, sx in enumerate((-0.32, 0.32)):
        a = (t * 1.6 + k * 0.5) % 1
        c.save(); c.translate(x + sx * s, y + a * s * 0.8)
        c.move_to(0, -s * 0.12); c.curve_to(s * 0.09, 0, s * 0.09, s * 0.1, 0, s * 0.1); c.curve_to(-s * 0.09, s * 0.1, -s * 0.09, 0, 0, -s * 0.12)
        c.set_source_rgba(0.45, 0.75, 1, alpha * (1 - a)); c.fill(); c.restore()

def counter(c, txt, x, y, size=150, col=(1, 1, 1), alpha=1.0):
    outlined_text(c, txt, x, y, size, col, alpha=alpha, sw=size * 0.16)

# ------------------------------------------------------------------ ep3 additions (reusable)
def bubble(c, txt, hx_, hy_, t, t0, t1, size=64, side=1, alpha=1.0):
    """Speech bubble near a head anchor (hx_, hy_ = point above head); tail points at the head."""
    if t < t0 or t > t1: return None
    a = clamp((t - t0) / 0.12) * clamp((t1 - t) / 0.12); s = back_out((t - t0) / 0.15)
    c.select_font_face("Anton", 0, 0); c.set_font_size(size); e = c.text_extents(txt)
    w, h = e[2] + 60, size * 1.5
    bx = clamp(hx_ + side * 60 - (0 if side > 0 else w), 40, W - 40 - w); by = max(240, hy_ - h - 70)
    c.save(); c.translate(bx + w / 2, by + h / 2); c.scale(s, s); c.translate(-(bx + w / 2), -(by + h / 2))
    rrect(c, bx, by, w, h, h * 0.4)
    c.move_to(clamp(hx_, bx + 30, bx + w - 30) - 18, by + h - 2); c.line_to(hx_, hy_ - 10); c.line_to(clamp(hx_, bx + 30, bx + w - 30) + 18, by + h - 2)
    c.set_source_rgba(1, 1, 1, a); c.fill_preserve(); c.set_source_rgba(0, 0, 0, a); c.set_line_width(6); c.stroke()
    c.select_font_face("Anton", 0, 0); c.set_font_size(size); c.move_to(bx + 30 - e[0], by + h / 2 - (e[1] + e[3] / 2))
    c.set_source_rgba(0.1, 0.1, 0.12, a); c.show_text(txt); c.restore()
    return (bx, by, bx + w, by + h)

def puff(c, x, y, t, t0, r=90):
    a = t - t0
    if a < 0 or a > 0.45: return
    k = a / 0.45
    for i in range(9):
        ang = i * 6.283 / 9; d = r * (0.4 + k)
        c.arc(x + math.cos(ang) * d, y + math.sin(ang) * d * 0.7, r * 0.32 * (1 - k * 0.7), 0, 7)
        c.set_source_rgba(1, 1, 1, 0.85 * (1 - k)); c.fill()

def boop(c, x, y, t, t0, size=120, col=None):
    col = col or hx("#FF5AB3")
    puff(c, x, y + 60, t, t0)
    float_text(c, "BOOP!", min(x + 140, W - 270), y - 40, t0, t, col, size)

def stink(c, x, y, t, alpha=1.0, n=3, col=(0.55, 0.75, 0.3)):
    c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        ph = (t * 0.9 + i / n) % 1; x0 = x + (i - (n - 1) / 2) * 55
        c.move_to(x0, y - ph * 220)
        for k in range(1, 9): c.line_to(x0 + 16 * math.sin(k * 1.3 + t * 6 + i), y - ph * 220 - k * 18)
        c.set_source_rgba(*col, alpha * math.sin(ph * math.pi)); c.stroke()

def sweat(c, x, y, s, t, t0):
    a = t - t0
    if a < 0: return
    k = min(1, a / 0.3); yy = y + (a % 0.8) * s * 0.4
    c.save(); c.translate(x, yy); c.scale(s / 100, s / 100)
    c.move_to(0, -30); c.curve_to(22, 0, 22, 26, 0, 26); c.curve_to(-22, 26, -22, 0, 0, -30)
    c.set_source_rgba(0.55, 0.85, 1, 0.95 * k); c.fill_preserve(); c.set_source_rgba(0, 0, 0, 0.6 * k); c.set_line_width(4); c.stroke(); c.restore()
