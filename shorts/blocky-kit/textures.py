"""Procedural textures for sets (skies, screens, posters, tiles). Run once; outputs to tex/."""
import cairocffi as cairo, math, os, random
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex")
def surf(w, h): s = cairo.ImageSurface(cairo.FORMAT_RGB24, w, h); return s, cairo.Context(s)
def hx(h): h = h.lstrip("#"); return tuple(int(h[i:i+2], 16)/255 for i in (0, 2, 4))
def font(c, size, bold=True): c.select_font_face("Anton", 0, 1 if bold else 0); c.set_font_size(size)
def center_text(c, txt, cx, cy, size, col, stroke=None, sw=0):
    font(c, size); e = c.text_extents(txt); c.move_to(cx - e[2]/2 - e[0], cy + e[3]/2)
    if stroke: c.text_path(txt); c.set_source_rgb(*hx(stroke)); c.set_line_width(sw); c.stroke_preserve(); c.set_source_rgb(*hx(col)); c.fill()
    else: c.set_source_rgb(*hx(col)); c.show_text(txt)

def sky(name, top, bot, clouds=True, sun=None, fog=False):
    s, c = surf(1024, 600)
    g = cairo.LinearGradient(0, 0, 0, 600); g.add_color_stop_rgb(0, *hx(top)); g.add_color_stop_rgb(1, *hx(bot)); c.set_source(g); c.paint()
    if sun: c.set_source_rgb(*hx(sun)); c.arc(760, 170, 55, 0, 7); c.fill()
    if clouds:
        random.seed(len(name))
        for _ in range(7):
            x, y = random.random()*1000, 60 + random.random()*250
            c.set_source_rgba(1, 1, 1, 0.9 if not fog else 0.5)
            for k in range(3): c.rectangle(x + k*40, y - (k == 1)*18, 70, 34); c.fill()
    if fog:
        g = cairo.LinearGradient(0, 250, 0, 600); g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(1, 0.9, 0.92, 0.95, 0.9); c.set_source(g); c.paint()
    s.write_to_png(os.path.join(OUT, f"sky_{name}.png"))

def tv_golf():
    s, c = surf(640, 380)
    g = cairo.LinearGradient(0, 0, 0, 380); g.add_color_stop_rgb(0, *hx("#8FD3FF")); g.add_color_stop_rgb(0.55, *hx("#CDEBFF")); g.add_color_stop_rgb(0.56, *hx("#4FB34F")); g.add_color_stop_rgb(1, *hx("#2E8B3A")); c.set_source(g); c.paint()
    c.set_source_rgb(*hx("#6FCF5F")); c.arc(420, 330, 160, math.pi, 2*math.pi); c.fill()
    c.set_source_rgb(1, 1, 1); c.rectangle(455, 150, 6, 110); c.fill(); c.set_source_rgb(*hx("#E8473C")); c.move_to(461, 150); c.line_to(510, 165); c.line_to(461, 180); c.fill()
    c.set_source_rgb(0.1, 0.1, 0.1); c.arc(458, 262, 10, 0, 7); c.fill()
    c.set_source_rgba(0, 0, 0, 0.65); c.rectangle(0, 300, 640, 80); c.fill()
    center_text(c, "GOLF  -  HOUR 6", 200, 340, 40, "#FFFFFF")
    c.set_source_rgb(*hx("#E8473C")); c.rectangle(470, 312, 150, 56); c.fill(); center_text(c, "LIVE", 545, 340, 36, "#FFFFFF")
    s.write_to_png(os.path.join(OUT, "tv_golf.png"))

def plan_poster():
    s, c = surf(600, 760)
    c.set_source_rgb(*hx("#FFF8E1")); c.paint()
    center_text(c, "OPERATION:", 300, 90, 70, "#E8473C")
    center_text(c, "CHARGE DAD", 300, 175, 92, "#1E2733")
    c.set_source_rgb(*hx("#1E2733")); c.set_line_width(6)
    items = ["1. BREAKFAST", "2. CHORES", "3. GOLF (ugh)"]
    for i, t in enumerate(items):
        font(c, 52, False); c.move_to(70, 300 + i*110); c.show_text(t)
        c.rectangle(470, 255 + i*110, 50, 50); c.stroke()
    # battery doodle
    c.set_line_width(8); c.rectangle(170, 610, 220, 100); c.stroke(); c.rectangle(390, 640, 20, 40); c.fill()
    c.set_source_rgb(*hx("#35D45A")); c.rectangle(182, 622, 196, 76); c.fill()
    center_text(c, "100%", 280, 662, 50, "#1E2733")
    s.write_to_png(os.path.join(OUT, "plan.png"))

def poster(name, bg, fg, txt, shape):
    s, c = surf(400, 560); c.set_source_rgb(*hx(bg)); c.paint()
    c.set_source_rgb(*hx(fg))
    if shape == "rocket":
        c.move_to(200, 70); c.line_to(260, 200); c.line_to(260, 380); c.line_to(140, 380); c.line_to(140, 200); c.close_path(); c.fill()
        c.set_source_rgb(*hx("#E8473C")); c.move_to(140, 330); c.line_to(90, 420); c.line_to(140, 400); c.fill(); c.move_to(260, 330); c.line_to(310, 420); c.line_to(260, 400); c.fill()
        c.set_source_rgb(*hx("#9ED8FF")); c.arc(200, 240, 32, 0, 7); c.fill()
    elif shape == "dino":
        for (x, y, w, h) in ((110, 230, 190, 120), (250, 150, 90, 100), (300, 170, 70, 50), (130, 350, 40, 70), (240, 350, 40, 70), (60, 250, 60, 40)):
            c.rectangle(x, y, w, h); c.fill()
    center_text(c, txt, 200, 490, 64, "#FFFFFF")
    s.write_to_png(os.path.join(OUT, f"poster_{name}.png"))

def photo():
    s, c = surf(400, 300); c.set_source_rgb(*hx("#BFE6FF")); c.paint()
    c.set_source_rgb(*hx("#4CAF50")); c.rectangle(0, 210, 400, 90); c.fill()
    for (x, h, col) in ((150, 150, "#3E7BD6"), (250, 110, "#E8473C")):
        c.set_source_rgb(*hx(col)); c.rectangle(x - 30, 260 - h + 40, 60, h - 40); c.fill()
        c.set_source_rgb(*hx("#F5CD30")); c.rectangle(x - 22, 260 - h, 44, 40); c.fill()
    s.write_to_png(os.path.join(OUT, "photo.png"))

def tiles(name, a, b, n=8, grout="#FFFFFF", checker=True):
    s, c = surf(512, 512); c.set_source_rgb(*hx(grout)); c.paint(); t = 512 / n
    for i in range(n):
        for j in range(n):
            c.set_source_rgb(*hx(a if (not checker or (i + j) % 2 == 0) else b)); c.rectangle(i*t + 3, j*t + 3, t - 6, t - 6); c.fill()
    s.write_to_png(os.path.join(OUT, f"tiles_{name}.png"))

def planks(name, base):
    s, c = surf(512, 512); random.seed(4)
    for i in range(8):
        col = hx(base); f = 0.9 + random.random()*0.2
        c.set_source_rgb(*(min(1, v*f) for v in col)); c.rectangle(0, i*64, 512, 62); c.fill()
        c.set_source_rgba(0, 0, 0, 0.25); c.rectangle(0, i*64 + 62, 512, 2); c.fill()
        x = random.random()*512; c.rectangle(x, i*64, 2, 62); c.fill()
    s.write_to_png(os.path.join(OUT, f"planks_{name}.png"))

def calendar():
    s, c = surf(400, 460); c.set_source_rgb(1, 1, 1); c.paint()
    c.set_source_rgb(*hx("#E8473C")); c.rectangle(0, 0, 400, 90); c.fill(); center_text(c, "THIS WEEK", 200, 45, 54, "#FFFFFF")
    days = ["MON", "TUE", "WED", "THU", "FRI"]
    for i, d in enumerate(days):
        font(c, 46, False); c.set_source_rgb(0.15, 0.15, 0.15); c.move_to(60, 150 + i*65); c.show_text(d)
        if i < 4:
            c.set_source_rgb(*hx("#E8473C")); c.set_line_width(8); c.move_to(220, 120 + i*65); c.line_to(300, 150 + i*65); c.move_to(300, 120 + i*65); c.line_to(220, 150 + i*65); c.stroke()
    c.set_source_rgb(*hx("#35D45A")); c.set_line_width(8); c.arc(260, 400, 40, 0, 7); c.stroke()
    s.write_to_png(os.path.join(OUT, "calendar.png"))

if __name__ == "__main__":
    sky("day", "#5DB7FF", "#D6F0FF", sun="#FFF6C8")
    sky("dusk", "#3A3F7A", "#F29C6B", clouds=False)
    sky("fog", "#B8C4CF", "#E6EAEE", clouds=True, fog=True)
    sky("night", "#0B1030", "#27306B", clouds=False)
    tv_golf(); plan_poster(); photo(); calendar()
    poster("rocket", "#1E2A5A", "#F4F4F4", "SPACE!", "rocket"); poster("dino", "#2F9E5B", "#1E4A2E", "RAWR", "dino")
    tiles("bath", "#DDEFF5", "#BFDCE8", 8); tiles("kitchen", "#F4F4F4", "#2A2F3A", 8, grout="#888888")
    planks("oak", "#9C6B43"); planks("dark", "#6E4A2E")
    print(sorted(os.listdir(OUT)))

def quiz(name, grade, col):
    s, c = surf(400, 520); c.set_source_rgb(1, 1, 1); c.paint()
    c.set_source_rgb(0.75, 0.85, 1); c.set_line_width(3)
    for y in range(120, 520, 40): c.move_to(20, y); c.line_to(380, y); c.stroke()
    font(c, 40, False); c.set_source_rgb(0.2, 0.2, 0.3); c.move_to(30, 80); c.show_text("MATH QUIZ")
    c.set_source_rgb(0.3, 0.3, 0.35)
    for i in range(5): c.rectangle(40, 150 + i * 70, 160 + (i * 37) % 120, 14); c.fill()
    center_text(c, grade, 290, 330, 230, col)
    c.set_source_rgb(*hx(col)); c.set_line_width(10); c.arc(290, 330, 120, 0, 7); c.stroke()
    s.write_to_png(os.path.join(OUT, f"quiz_{name}.png"))

def board():
    s, c = surf(1000, 400); c.set_source_rgb(*hx("#24533B")); c.paint()
    font(c, 90, False); c.set_source_rgba(1, 1, 1, 0.9); c.move_to(60, 140); c.show_text("QUIZ TODAY!")
    c.move_to(60, 280); c.show_text("7 x 8 = ?")
    s.write_to_png(os.path.join(OUT, "board.png"))

def banner():
    s, c = surf(940, 130); c.set_source_rgb(*hx("#F2C14E")); c.paint()
    center_text(c, "SCHOOL TALENT SHOW", 470, 65, 92, "#8E1E2C")
    s.write_to_png(os.path.join(OUT, "banner.png"))

if __name__ == "__main__" and "ep2" in os.environ.get("TEX_SET", ""):
    quiz("F", "F", "#E8312B"); quiz("A", "A+", "#2F9E5B"); board(); banner(); print("ep2 textures")

def drawing():
    s, c = surf(400, 300); c.set_source_rgb(1, 1, 1); c.paint(); random.seed(9)
    c.set_line_width(7); c.set_line_cap(1)
    for col in ("#3E7BD6", "#E8473C", "#2F9E5B", "#F2C14E"):
        c.set_source_rgb(*hx(col)); c.move_to(random.random() * 400, random.random() * 300)
        for _ in range(7): c.line_to(random.random() * 400, random.random() * 300)
        c.stroke()
    c.set_source_rgb(0, 0, 0); c.arc(200, 110, 40, 0, 7); c.stroke(); c.move_to(200, 150); c.line_to(200, 240); c.stroke()
    center_text(c, "DAD", 300, 270, 40, "#B04FD1")
    s.write_to_png(os.path.join(OUT, "drawing.png"))

def pizza():
    s, c = surf(400, 400); c.set_source_rgb(*hx("#E0A84A")); c.paint()
    c.set_source_rgb(*hx("#F4D06F")); c.rectangle(25, 25, 350, 350); c.fill()
    c.set_source_rgb(*hx("#E8473C")); random.seed(3)
    for _ in range(14): c.rectangle(40 + random.random() * 300, 40 + random.random() * 300, 34, 34); c.fill()
    c.set_source_rgb(*hx("#B9762F")); c.set_line_width(5)
    for k in (133, 266): c.move_to(k, 25); c.line_to(k, 375); c.move_to(25, k); c.line_to(375, k)
    c.stroke()
    s.write_to_png(os.path.join(OUT, "pizza.png"))

if __name__ == "__main__" and "ep3" in os.environ.get("TEX_SET", ""):
    drawing(); pizza(); print("ep3 textures")
