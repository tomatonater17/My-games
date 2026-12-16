"""Draw face textures (one PNG per expression) for the blocky characters."""
import cairocffi as cairo, math, os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex")
S = 256
SKIN = (0xF5/255, 0xCD/255, 0x30/255)
def rr(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x+w-r, y+r, r, -math.pi/2, 0); c.arc(x+w-r, y+h-r, r, 0, math.pi/2)
    c.arc(x+r, y+h-r, r, math.pi/2, math.pi); c.arc(x+r, y+r, r, math.pi, 1.5*math.pi); c.close_path()
def face(name, eyes="open", mouth="smile", brows=None, cheeks=False):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S); c = cairo.Context(s)
    c.set_source_rgb(*SKIN); c.paint()
    c.set_source_rgb(0.07, 0.07, 0.08)
    for sx in (-1, 1):
        cx = S/2 + sx*58
        if eyes == "open": rr(c, cx-16, 70, 32, 56, 15); c.fill()
        elif eyes == "wide":
            rr(c, cx-20, 60, 40, 70, 18); c.fill(); c.set_source_rgb(1,1,1); c.arc(cx-6, 80, 8, 0, 7); c.fill(); c.set_source_rgb(0.07,0.07,0.08)
        elif eyes == "closed": c.set_line_width(10); c.set_line_cap(1); c.arc(cx, 105, 20, math.pi*1.1, math.pi*1.9); c.stroke()
        elif eyes == "tired": rr(c, cx-18, 96, 36, 14, 6); c.fill()
        elif eyes == "happy": c.set_line_width(11); c.set_line_cap(1); c.arc(cx, 110, 20, math.pi*1.15, math.pi*1.85); c.stroke()
        elif eyes == "sad": rr(c, cx-15, 82, 30, 46, 14); c.fill()
    if brows:
        c.set_line_width(10); c.set_line_cap(1)
        for sx in (-1, 1):
            cx = S/2 + sx*58
            if brows == "sad": c.move_to(cx-22, 52 + (12 if sx<0 else 0)); c.line_to(cx+22, 52 + (0 if sx<0 else 12))  # inner ends raised = worried/sad
            elif brows == "determined": c.move_to(cx-22, 50 + (0 if sx<0 else 14)); c.line_to(cx+22, 50 + (14 if sx<0 else 0))
            elif brows == "up": c.move_to(cx-20, 42); c.line_to(cx+20, 38)
            c.stroke()
    c.set_line_width(12); c.set_line_cap(1)
    if mouth == "smile": c.arc(S/2, 150, 46, math.radians(25), math.radians(155)); c.stroke()
    elif mouth == "small": c.arc(S/2, 165, 26, math.radians(30), math.radians(150)); c.stroke()
    elif mouth == "flat": c.move_to(S/2-30, 192); c.line_to(S/2+30, 192); c.stroke()
    elif mouth == "frown": c.arc(S/2, 222, 36, math.radians(-150), math.radians(-30)); c.stroke()
    elif mouth == "open":
        c.move_to(S/2-52, 168); c.line_to(S/2+52, 168); c.arc(S/2, 168, 52, 0, math.pi); c.close_path(); c.fill()
        c.set_source_rgb(0.93, 0.36, 0.42); c.arc(S/2, 205, 22, math.pi, 2*math.pi); c.arc(S/2, 205, 22, 0, math.pi); c.fill()
    elif mouth == "o": c.arc(S/2, 190, 20, 0, 7); c.fill()
    elif mouth == "grit": c.move_to(S/2-34, 186); c.line_to(S/2+34, 180); c.stroke()
    if cheeks:
        c.set_source_rgba(1, 0.45, 0.45, 0.45)
        for sx in (-1, 1): c.arc(S/2 + sx*92, 160, 18, 0, 7); c.fill()
    s.write_to_png(os.path.join(OUT, f"face_{name}.png"))
FACES = dict(smile=dict(), happy=dict(eyes="happy", mouth="open", cheeks=True), big=dict(mouth="open"),
             tired=dict(eyes="tired", mouth="small"), sad=dict(eyes="sad", mouth="frown", brows="sad"),
             wow=dict(eyes="wide", mouth="o", brows="up"), bored=dict(eyes="tired", mouth="flat"),
             determined=dict(mouth="grit", brows="determined"), blink=dict(eyes="closed", mouth="smile"),
             worried=dict(eyes="wide", mouth="flat", brows="sad"), soft=dict(eyes="happy", mouth="small", cheeks=True),
             blank=dict(eyes="open", mouth="flat"))
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for k, v in FACES.items(): face(k, **v)
    print(len(FACES), "faces")
