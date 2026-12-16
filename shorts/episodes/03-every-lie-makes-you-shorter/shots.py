"""Episode 3 'Every Lie Makes You Shorter' - storyboard as code. usage: python3.11 shots.py <shot> [frame]"""
import sys, os, json, math
sys.path.insert(0, os.environ.get("BLOCKY_KIT", "/home/claude/kit"))
import bpy
from kit import *
from sets import *

HERE = os.path.dirname(os.path.abspath(__file__))
WORDS = json.load(open(os.path.join(HERE, "voice.wav.words.json")))
LINES = json.load(open(os.path.join(HERE, "voice.wav.json")))
B = [0, 2.67, 5.35, 8.70, 10.51, 12.50, 15.09, 17.42, 19.22, 21.65, 23.25, 25.96, 28.80, 31.42, 33.31, 36.20, 39.10, 40.84, 42.14, 44.33, 47.53, 49.13, 50.90, 54.87, 57.07, 60.57]

def wt(line, word, nth=0):
    ws = [w for w in WORDS if w[3] == line and w[2].lower() == word.lower()]
    return max(ws[min(nth, len(ws) - 1)][0], LINES[line]["start"])

class Shot:
    def __init__(self, i): self.i = i; self.t0 = B[i]; self.n = round((B[i + 1] - B[i]) * FPS)
    def f(self, t): return max(1, min(self.n, round((t - self.t0) * FPS) + 1))

def cut(cam, frame, pos, look, lens=None):
    for o in (cam.cam, cam.target):
        if o.animation_data and o.animation_data.action:
            for fc in o.animation_data.action.fcurves:
                last = None
                for kp in fc.keyframe_points:
                    if kp.co.x < frame: last = kp
                if last: last.interpolation = "CONSTANT"
    cam.at(frame, pos, look, lens)

def chef(dad):
    part("chef_hat", (1.5, 1.4, 1.2), (0, 0, 1.95), "#FFFFFF", dad.head, bevel=0.25)
    part("chef_band", (1.5, 1.42, 0.3), (0, 0, 1.45), "#F4F4F4", dad.head, bevel=0.06)
    part("apron", (1.7, 0.12, 2.6), (0, -0.56, -0.35), "#FFFFFF", dad.torso, bevel=0.05)

def meatloaf(loc, parent=None):
    g = empty("meatloaf", loc, parent)
    part("ml_plate", (2.4, 1.8, 0.12), (0, 0, 0.06), "#FFFFFF", g, bevel=0.04)
    part("ml_loaf", (1.7, 1.0, 0.75), (0, 0, 0.5), "#6B4A2A", g, bevel=0.2)
    part("ml_glaze", (1.6, 0.9, 0.12), (0, 0, 0.9), "#6E8B3D", g, bevel=0.05)
    return g

KT = dict(kid=(-8.0, -1.5), dad=(-6.0, 0.8))   # kitchen table seats

def table_scene(with_loaf=True):
    kitchen()
    kid = Character("kid", (KT["kid"][0], KT["kid"][1], 0), rotz=90); kid.sit(1, 1.75)
    loaf = meatloaf((-6.0, -1.5, 2.75)) if with_loaf else None
    return kid, loaf

# ------------------------------------------------------------------ shots
def s0(S):  # IN MY TOWN, EVERY LIE MAKES YOU AN INCH SHORTER
    street("day")
    old = Character("oldman", (-1.4, -1.0, 0), rotz=30); old.face("smile", 1)
    lady = Character("lady", (1.6, -1.0, 0), rotz=-35); lady.face("smile", 1)
    lie = S.f(wt(0, "lie"))
    old.pose(1, armR=(30, 20), head=(-4, 0, 0)); old.pose(lie - 6, armR=(60, 40), head=(-8, 0, 0))
    old.shrink(lie + 3, 0.9)
    old.face("wow", lie + 4); lady.face("wow", lie + 6)
    old.shrink(S.f(wt(0, "shorter")) + 2, 0.9)
    cam = Camera(30)
    cam.at(1, (0.4, -9.5, 4.2), (0.1, -1.0, 3.2)); cam.at(S.n, (0.3, -7.4, 3.9), (0.1, -1.0, 3.1))
    return dict(chars=[old, lady], bg="#9ED8FF", set_shadows=False, meta=dict(boops=[lie + 3, S.f(wt(0, "shorter")) + 2], who="oldman"))

def s1(S):  # MY TEACHER SAID SHE LOVED MY DRAWING. BOOP.
    classroom()
    t = Character("lady", (0.6, 4.4, 0), name="teacher"); t.face("happy", 1)
    pic = plane_tex("drawing", 2.0, 1.5, os.path.join(TEX, "drawing.png"), (0, -1.45, 0.5), parent=t.torso)
    t.pose(1, armL=(70, 4), armR=(70, 4))
    kid = Character("kid", (-2.4, 2.6, 0), rotz=-30); kid.face("smile", 1)
    boop = S.f(wt(1, "boop"))
    t.shrink(boop, 0.88); t.face("wow", boop + 2); kid.face("wow", boop + 4)
    cam = Camera(30)
    cam.at(1, (-0.6, -4.5, 4.6), (-0.6, 3.8, 3.6)); cam.at(S.n, (-0.6, -2.8, 4.3), (-0.4, 3.8, 3.4))
    return dict(chars=[t, kid], bg="#F3E6C8", meta=dict(boops=[boop], who="teacher"))

def s2(S):  # MY BEST FRIEND WASN'T SCARED OF THE DARK. BOOP. BOOP.
    kid_room(night=True)
    fr = Character("teen", (-5.2, 0.6, 0), name="friend"); fr.sit(1, 2.05); fr.face("worried", 1)
    fr.pose(1, armL=(40, 30), armR=(40, 30))
    for f in range(1, S.n, 2): fr.pose(f, head=(0, (1 if (f // 2) % 2 else -1) * 3, 0))
    kid = Character("kid", (-8.0, 0.6, 0)); kid.sit(1, 2.05); kid.face("smile", 1); kid.pose(1, head=(0, 30, 0))
    b1, b2 = S.f(wt(2, "boop", 0)), S.f(wt(2, "boop", 1))
    fr.shrink(b1, 0.88, seat_z=2.05); fr.shrink(b2, 0.88, seat_z=2.05)
    fr.face("wow", b1 + 2); kid.face("wow", b1 + 4)
    cam = Camera(30)
    cam.at(1, (-6.4, -8.6, 4.4), (-6.4, 0.6, 3.1)); cam.at(S.n, (-6.4, -6.6, 4.1), (-6.2, 0.6, 3.0))
    return dict(chars=[fr, kid], bg="#3A4670", exposure=-0.5, meta=dict(boops=[b1, b2], who="friend"))

def s3(S):  # SO I NEVER LIED. NOT ONCE.
    street("day")
    kid = Character("kid", (0, -1.2, 0)); kid.face("determined", 1)
    others = [Character(w, (x, 0.4, 0), rotz=r, name=n) for (w, x, r, n) in (("teen", -3.0, 20, "c1"), ("jogger", 3.0, -20, "c2"), ("lady", -5.6, 25, "c3"))]
    for c_, sc in zip(others, (0.55, 0.6, 0.62)): c_.root.scale = (sc, sc, sc)
    kid.pose(1, armL=(0, 4), armR=(0, 4)); kid.pose(S.f(wt(3, "not")), armL=(-15, 40), armR=(-15, 40), head=(-8, 0, 0))   # hands on hips, proud
    kid.face("smile", S.f(wt(3, "not")))
    cam = Camera(28)
    cam.at(1, (0.4, -8.8, 1.6), (0, -1.2, 3.2)); cam.at(S.n, (0.3, -7.4, 1.6), (0, -1.2, 3.4))
    return dict(chars=[kid], bg="#9ED8FF", set_shadows=False)

def s4(S):  # THEN DAD MADE HIS FAMOUS MEATLOAF
    kid, _ = table_scene(with_loaf=False); kid.face("smile", 1)
    dad = Character("dad"); dad.face("happy", 1); chef(dad)
    put = S.f(wt(4, "meatloaf"))
    dad.walk(1, put - 4, (3.0, 2.0, 0), (-6.0, 0.9, 0), stride_frames=9, carry=True)
    dad.at(put, rotz=0)
    loaf = meatloaf((0, -1.6, 0.2), dad.torso)
    loaf.parent = dad.torso
    dad.pose(put + 2, armL=(75, 2), armR=(75, 2))
    kid.face("wow", put + 4)
    cam = Camera(28)
    cam.at(1, (-5.6, -10.4, 5.2), (-5.6, -0.4, 3.2)); cam.at(S.n, (-6.4, -9.0, 5.0), (-6.6, -0.6, 3.2))
    return dict(chars=[kid, dad], bg="#CFEAD9", meta=dict(stink=True))

def s5(S):  # BE HONEST. IS IT GOOD?
    kid, loaf = table_scene(); kid.face("smile", 1)
    dad = Character("dad", (KT["dad"][0], KT["dad"][1], 0), rotz=-49); dad.face("soft", 1); chef(dad)
    dad.pose(1, armL=(60, -20), armR=(60, -20), head=(4, 0, 0))
    good = S.f(wt(5, "good"))
    dad.pose(good, armL=(65, -25), armR=(65, -25), head=(6, 0, -10)); dad.blink([good + 12])
    cam = Camera(30)
    cam.at(1, (-7.6, -4.6, 4.6), (-6.0, 0.8, 4.5), lens=30); cam.at(S.n, (-7.4, -4.0, 4.6), (-6.0, 0.8, 4.55), lens=32)
    return dict(chars=[dad], bg="#CFEAD9", meta=dict(stink=True))

def s6(S):  # "IT'S THE BEST THING I'VE EVER EATEN."
    kid, loaf = table_scene(); kid.face("bored", 1)
    dad = Character("dad", (KT["dad"][0], KT["dad"][1], 0), rotz=-49); dad.face("soft", 1); chef(dad)
    best = S.f(wt(6, "best"))
    for f in range(1, best, 5): kid.pose(f, head=(4 if (f // 5) % 2 else -2, 0, 0))   # chewing
    kid.face("big", best); kid.pose(best, armR=(20, 150), head=(-4, 0, 0))     # thumbs-up arm
    cam = Camera(32)
    cam.at(1, (-5.2, -3.8, 4.2), (-8.0, -1.5, 3.3)); cam.at(S.n, (-5.6, -3.4, 4.1), (-8.0, -1.5, 3.35))
    return dict(chars=[kid], bg="#CFEAD9", meta=dict(sweat=best))

def s7(S):  # BOOP BOOP BOOP BOOP
    kid, loaf = table_scene(); kid.face("big", 1)
    kid.pose(1, armR=(20, 150))
    boops = [S.f(wt(7, "boop", k)) for k in range(4)]
    for k, b in enumerate(boops):
        kid.shrink(b, 0.82, seat_z=1.75); kid.face("wow" if k % 2 == 0 else "worried", b + 2)
    kid.pose(boops[1], armR=(0, 20)); kid.pose(boops[3], armL=(0, 40), armR=(0, 40))
    cam = Camera(30)
    cam.at(1, (-4.8, -4.4, 3.8), (-8.0, -1.5, 2.9)); cam.at(S.n, (-5.4, -3.6, 3.4), (-8.0, -1.5, 2.4))
    return dict(chars=[kid], bg="#CFEAD9", meta=dict(boops=boops, who="kid"))

def s8(S):  # DAD STARED AT ME. THEN AT THE MEATLOAF.
    kid, loaf = table_scene(); kid.face("worried", 1)
    kid.root.scale = (0.37, 0.37, 0.37); key(kid.root, "location", 1, Vector((KT["kid"][0], KT["kid"][1], 1.75 - 1.5 * 0.37)))
    dad = Character("dad", (KT["dad"][0], KT["dad"][1], 0), rotz=-49); dad.face("wow", 1); chef(dad)
    then = S.f(wt(8, "then"))
    dad.pose(1, head=(14, 0, 0)); dad.pose(then, head=(14, 0, 0)); dad.pose(then + 8, head=(22, 40, 0))   # looks down at the loaf
    dad.face("blank", then + 6); dad.blink([then + 26])
    cam = Camera(28)
    cam.at(1, (-3.2, -5.0, 4.8), (-6.2, 0.4, 4.0)); cam.at(S.n, (-3.6, -4.4, 4.7), (-6.2, 0.4, 3.9))
    return dict(chars=[dad], bg="#CFEAD9", meta=dict(stink=True))

def s9(S):  # WE ORDERED PIZZA.
    kitchen()
    kid = Character("kid", (-7.4, -1.0, 2.9)); kid.root.scale = (0.37, 0.37, 0.37)   # tiny, standing ON the table
    kid.face("happy", 1)
    part("pbox", (3.0, 3.0, 0.25), (-5.2, -1.2, 2.88), "#E9D6B0", bevel=0.04)
    plane_tex("pizza", 2.7, 2.7, os.path.join(TEX, "pizza.png"), (-5.2, -1.2, 3.02), rot=(0, 0, 0))
    sl = part("slice", (2.6, 0.3, 2.2), (0.0, -1.4, 0.6), "#F4D06F", kid.torso, bevel=0.1)
    for px, pz in ((-0.6, 0.3), (0.5, -0.2), (0.1, 0.7)): part("pep", (0.5, 0.06, 0.5), (px, -0.17, pz), "#E8473C", sl, bevel=0.04)
    kid.pose(1, armL=(80, 4), armR=(80, 4))
    dad = Character("dad", (KT["dad"][0], KT["dad"][1], 0), rotz=-30); dad.face("happy", 1); chef(dad)
    for k, f in enumerate(range(1, S.n, 6)): dad.pose(f, torso=(-6 if k % 2 else 2, 0, 0), head=(-12 if k % 2 else -4, 0, 0))
    cam = Camera(30)
    cam.at(1, (-6.4, -8.0, 5.0), (-6.4, -0.6, 3.6)); cam.at(S.n, (-6.6, -6.8, 4.8), (-6.6, -0.6, 3.6))
    return dict(chars=[kid, dad], bg="#CFEAD9")

def s_mom(S):  # AND THAT'S WHY MOM IS FOUR FEET TALL.
    kitchen()
    dad = Character("dad", (-4.6, -0.8, 0), rotz=-35); dad.face("smile", 1); chef(dad)
    mom = Character("mom"); mom.face("happy", 1)
    mom.root.scale = (0.5, 0.5, 0.5); mom.cur_scale = 0.5
    mom_t = S.f(wt(24, "mom"))
    mom.walk(1, mom_t + 6, (5.5, 0.0, 0), (0.0, -2.2, 0), stride_frames=6, arm=30, leg=34)
    mom.at(mom_t + 10, rotz=0)
    tall = S.f(wt(24, "tall"))
    mom.shrink(tall + 8, 0.85)
    mom.face("wow", tall + 10); dad.face("wow", tall + 12)
    cam = Camera(26)
    cam.at(1, (0.6, -10.4, 4.2), (0.6, -0.6, 2.8)); cam.at(mom_t + 6, (-1.8, -11.2, 4.1), (-1.8, -1.0, 2.6)); cam.at(S.n, (-2.0, -10.2, 4.0), (-2.0, -1.0, 2.5), lens=24)
    return dict(chars=[mom, dad], bg="#CFEAD9", meta=dict(boops=[tall + 8], who="mom", lie_bubble=mom_t))


TABLE_Z = 2.75
def ketchup(loc):
    g = empty("ketchup", loc)
    part("k_body", (0.95, 0.95, 2.3), (0, 0, 1.15), "#D7261E", g, bevel=0.3)
    part("k_label", (0.98, 0.98, 0.75), (0, 0, 1.1), "#F4EEDC", g, bevel=0.1)
    part("k_cap", (0.6, 0.6, 0.45), (0, 0, 2.5), "#FFFFFF", g, bevel=0.1)
    return g

def bike(loc, broken=True):
    g = empty("bike", loc)
    for x in ((-1.3, 1.3) if not broken else (-1.3,)):
        cyl("wheel", 0.85, 0.18, (x, 0, 0.2), "#1E1E1E", g, 20, (0, 0, 0)); cyl("hub", 0.25, 0.22, (x, 0, 0.25), "#BBBBBB", g, 12)
    part("frame1", (2.4, 0.18, 0.18), (0, 0, 0.35), "#E8473C", g, bevel=0.04)
    part("frame2", (0.18, 0.18, 1.2), (0.5, 0, 0.5), "#E8473C", g, bevel=0.04, rot=(0, 0.5, 0))
    part("seat", (0.6, 0.3, 0.15), (-0.3, 0, 0.6), "#2A2A2A", g, bevel=0.04)
    if broken: cyl("wheel2", 0.85, 0.18, (2.6, 0.9, 0.12), "#1E1E1E", g, 20)
    return g

def tiny_on(kid, x, y, z, s, rotz=None):
    kid.root.scale = (s, s, s); kid.cur_scale = s; key(kid.root, "location", 1, Vector((x, y, z)))
    if rotz is not None: kid.at(1, rotz=rotz)

def grow(ch, frame, factor, seat_z=None):   # truth: the reverse of a boop
    return ch.shrink(frame, factor, seat_z)

def s10(S):  # BY BEDTIME, I WAS SHORTER THAN THE KETCHUP BOTTLE
    kitchen()
    ketchup((-5.0, -1.4, TABLE_Z))
    part("plate_n", (1.6, 1.6, 0.1), (-7.0, -0.6, TABLE_Z + 0.05), "#FFFFFF", bevel=0.03)
    kid = Character("kid"); tiny_on(kid, -6.6, -1.6, TABLE_Z, 0.3, rotz=-20); kid.face("worried", 1)
    b = S.f(wt(10, "bottle"))
    kid.pose(1, head=(-10, 0, 0)); kid.pose(b - 6, head=(-28, 20, 0), armR=(10, 30)); kid.pose(b, armR=(10, 160), head=(-30, 20, 0))   # reaches up to measure
    kid.face("sad", b + 4)
    cam = Camera(30)
    cam.at(1, (-6.2, -6.4, 3.3), (-5.9, -1.4, 3.7)); cam.at(S.n, (-6.0, -5.4, 3.2), (-5.9, -1.4, 3.8))
    return dict(chars=[kid], bg="#22305A", exposure=-0.35, meta=dict(who="kid", night=True))

def s11(S):  # AT SCHOOL, I HAD TO STAND ON MY DESK TO SEE THE BOARD
    classroom()
    t = Character("lady", (1.4, 6.4, 0), name="teacher", rotz=10); t.face("smile", 1); t.pose(1, armR=(60, 60))
    mates = []
    for (w, x, y, n) in (("teen", -6, 1.0, "m1"), ("jogger", 6, 1.0, "m2"), ("worker", -6, -4.0, "m3"), ("lady", 6, -4.0, "m4")):
        m = Character(w, (x, y - 1.9, 0), rotz=180, name=n); m.sit(1, 1.7, static=True); mates.append(m)
    kid = Character("kid"); tiny_on(kid, 0, -4.0, 2.53, 0.3, rotz=180); kid.face("determined", 1)
    bd = S.f(wt(11, "board"))
    kid.pose(1, armL=(0, 10), armR=(0, 10)); kid.jump(S.f(wt(11, "stand")), 0.5, 12); kid.jump(bd - 2, 0.6, 12)
    cam = Camera(26)
    cam.at(1, (3.4, -11.5, 4.8), (0, -3.6, 3.0)); cam.at(S.n, (2.4, -9.8, 4.2), (0, -3.6, 3.0))
    return dict(chars=[kid, t], bg="#F3E6C8")

def s12(S):  # THEN I HAD AN IDEA. IF LIES MAKE YOU SHORTER...
    classroom()
    kid = Character("kid"); tiny_on(kid, 0, -4.0, 2.53, 0.3, rotz=0); kid.face("tired", 1)
    idea = S.f(wt(12, "idea"))
    kid.pose(1, head=(6, 0, 0), armR=(0, 8)); kid.face("wow", idea); kid.pose(idea, head=(-12, 0, 0), armR=(10, 165))
    kid.pose(S.f(wt(12, "shorter")), head=(-6, 15, 0), armR=(40, 40))
    cam = Camera(34)
    cam.at(1, (0.3, -7.0, 3.3), (0, -4.0, 3.15)); cam.at(S.n, (0.2, -6.3, 3.25), (0, -4.0, 3.15))
    return dict(chars=[kid], bg="#F3E6C8", meta=dict(bulb=idea, who="kid"))

def s13(S):  # MAYBE THE TRUTH MAKES YOU TALLER.
    classroom()
    kid = Character("kid"); tiny_on(kid, 0, -4.0, 2.53, 0.3, rotz=0); kid.face("determined", 1)
    tl = S.f(wt(13, "taller"))
    kid.pose(1, armL=(-15, 40), armR=(-15, 40)); kid.pose(tl, armL=(0, 165), armR=(0, 165), head=(-10, 0, 0)); kid.face("happy", tl)
    cam = Camera(30)
    cam.at(1, (-0.4, -6.2, 2.6), (0, -4.0, 3.2)); cam.at(S.n, (-0.2, -5.6, 2.5), (0, -4.0, 3.3))
    return dict(chars=[kid], bg="#F3E6C8", meta=dict(arrow=tl, who="kid"))

def s14(S):  # I TOLD MY TEACHER I COPIED MY HOMEWORK. POP.
    classroom()
    t = Character("lady", (-7.6, 7.4, 0), name="teacher", rotz=-20); t.face("smile", 1)
    kid = Character("kid"); tiny_on(kid, -5.6, 5.0, 2.6, 0.3, rotz=150); kid.face("worried", 1)
    pop = S.f(wt(14, "pop"))
    t.face("wow", S.f(wt(14, "copied")) + 4); t.pose(S.f(wt(14, "copied")) + 4, armL=(-15, 40), armR=(-15, 40))
    grow(kid, pop, 1.33); kid.face("happy", pop + 3); kid.pose(pop + 3, armL=(0, 150), armR=(0, 150))
    cam = Camera(28)
    cam.at(1, (-3.0, -3.6, 4.4), (-6.6, 6.0, 3.8)); cam.at(S.n, (-3.4, -2.6, 4.3), (-6.6, 6.0, 3.8))
    return dict(chars=[kid, t], bg="#F3E6C8", meta=dict(pops=[pop], who="kid", say=("I copied my homework!", S.f(wt(14, "told")), pop - 2)))

def s15(S):  # I TOLD MY FRIEND I BROKE HIS BIKE. POP. POP.
    street("day")
    bike((1.6, 0.2, 0))
    fr = Character("teen", (2.6, -1.6, 0), rotz=-30, name="friend"); fr.face("smile", 1)
    kid = Character("kid"); tiny_on(kid, -1.0, -1.6, 0, 0.4, rotz=35); kid.face("worried", 1)
    p1, p2 = S.f(wt(15, "pop", 0)), S.f(wt(15, "pop", 1))
    fr.face("wow", S.f(wt(15, "broke")) + 4); fr.pose(S.f(wt(15, "broke")) + 4, head=(10, 25, 0))
    grow(kid, p1, 1.22); grow(kid, p2, 1.22); kid.face("happy", p2 + 3)
    cam = Camera(28)
    cam.at(1, (0.6, -10.5, 3.2), (0.6, -1.0, 2.2)); cam.at(S.n, (0.5, -9.2, 3.0), (0.6, -1.0, 2.2))
    return dict(chars=[kid, fr], bg="#9ED8FF", set_shadows=False, meta=dict(pops=[p1, p2], who="kid", say=("I broke your bike!", S.f(wt(15, "told")), p1 - 2)))

def s16(S):  # HE WAS MAD. BUT I WAS TALLER.
    street("day")
    bike((1.6, 0.2, 0))
    fr = Character("teen", (2.6, -1.6, 0), rotz=-30, name="friend"); fr.face("determined", 1)
    fr.pose(1, armL=(40, -30), armR=(40, -30), head=(-4, 20, 0))   # arms crossed, glaring
    kid = Character("kid"); tiny_on(kid, -1.0, -1.6, 0, 0.6, rotz=35); kid.face("worried", 1)
    tl = S.f(wt(16, "taller"))
    kid.face("happy", tl - 4); kid.pose(tl, armL=(-15, 40), armR=(-15, 40), head=(-8, 0, 0))
    cam = Camera(30)
    cam.at(1, (-3.4, -8.4, 2.6), (0.6, -1.4, 2.4)); cam.at(S.n, (-2.4, -7.4, 2.5), (0.4, -1.4, 2.3))
    return dict(chars=[kid, fr], bg="#9ED8FF", set_shadows=False, meta=dict(mad=True))

def s17(S):  # ONE TRUTH LEFT.
    kitchen()
    kid = Character("kid"); tiny_on(kid, 6.0, -1.0, 0, 0.6, rotz=-10); kid.face("determined", 1)
    kid.pose(1, armL=(0, 6), armR=(0, 6)); kid.pose(S.n, armL=(0, 10), armR=(0, 10), head=(-6, 0, 0))
    cam = Camera(36)
    cam.at(1, (6.2, -8.4, 1.8), (6.0, -1.0, 1.55)); cam.at(S.n, (6.1, -6.6, 1.7), (6.0, -1.0, 1.6))
    return dict(chars=[kid], bg="#22305A", exposure=-0.25, meta=dict(spot=True, who="kid"))

def kid_seat(s):
    kitchen()
    kid = Character("kid", (KT["kid"][0], KT["kid"][1], 0), rotz=90); kid.root.scale = (s, s, s); kid.cur_scale = s
    kid.sit(1, 1.75); key(kid.root, "location", 1, Vector((KT["kid"][0], KT["kid"][1], 1.75 - 1.5 * s)))
    return kid

def s18(S):  # THE NEXT NIGHT, DAD MADE MEATLOAF AGAIN.
    kid = kid_seat(0.6); kid.face("smile", 1)
    dad = Character("dad"); dad.face("happy", 1); chef(dad)
    put = S.f(wt(18, "meatloaf"))
    dad.walk(1, put - 4, (3.0, 2.0, 0), (-6.0, 0.9, 0), stride_frames=9, carry=True)
    dad.at(put, rotz=0)
    meatloaf((0, -1.6, 0.2), dad.torso)
    dad.pose(put + 2, armL=(75, 2), armR=(75, 2))
    kid.face("worried", put + 2)
    cam = Camera(28)
    cam.at(1, (-5.6, -10.4, 5.2), (-5.6, -0.4, 3.2)); cam.at(S.n, (-6.4, -9.0, 5.0), (-6.6, -0.6, 3.2))
    return dict(chars=[kid, dad], bg="#22305A", exposure=-0.2, meta=dict(stink=True))

def table_two(kid_s):
    kid = kid_seat(kid_s)
    meatloaf((-6.0, -1.5, TABLE_Z))
    dad = Character("dad", (KT["dad"][0], KT["dad"][1], 0), rotz=-49); chef(dad)
    return kid, dad

def s19(S):  # I LOOKED HIM IN THE EYE AND SAID, "DAD. I HATE YOUR MEATLOAF."
    kid, dad = table_two(0.6); kid.face("determined", 1); dad.face("soft", 1)
    hate = S.f(wt(19, "hate"))
    kid.pose(1, head=(-10, 0, 0)); kid.pose(hate, head=(-14, 0, 0), armR=(70, 10))
    dad.pose(1, head=(14, 0, 0)); dad.face("wow", hate + 4); dad.pose(hate + 4, head=(6, 0, 0), armL=(30, 30), armR=(30, 30))
    cam = Camera(30)
    cam.at(1, (-6.6, -9.0, 4.4), (-7.0, -0.6, 3.5)); cam.at(S.n, (-6.8, -7.8, 4.3), (-7.0, -0.6, 3.6))
    return dict(chars=[kid, dad], bg="#22305A", exposure=-0.2, meta=dict(say=("Dad. I HATE your meatloaf.", S.f(wt(19, "dad")), S.n)))

def s20(S):  # POP POP POP POP
    kid, dad = table_two(0.6); kid.face("wow", 1); dad.face("wow", 1)
    pops = [S.f(wt(20, "pop", k)) for k in range(4)]
    for k, b in enumerate(pops):
        grow(kid, b, 1.08, seat_z=1.75); kid.face("happy" if k % 2 else "wow", b + 2)
    kid.pose(pops[3] + 2, armL=(0, 160), armR=(0, 160))
    cam = Camera(30)
    cam.at(1, (-5.6, -7.0, 3.6), (-7.8, -1.2, 3.1)); cam.at(S.n, (-5.4, -9.0, 4.4), (-7.6, -1.0, 4.0))
    return dict(chars=[kid], bg="#22305A", exposure=-0.2, meta=dict(pops=pops, who="kid"))

def s21(S):  # DAD LAUGHED SO HARD HE CRIED.
    kid, dad = table_two(0.6 * 1.08 ** 4); kid.face("worried", 1); dad.face("happy", 1)
    for k, f in enumerate(range(1, S.n, 5)): dad.pose(f, torso=(-10 if k % 2 else 4, 0, 0), head=(-16 if k % 2 else -4, 0, 0), armL=(20, 40 if k % 2 else 30), armR=(20, 40 if k % 2 else 30))
    kid.face("smile", S.f(wt(21, "cried")))
    cam = Camera(30)
    cam.at(1, (-3.2, -5.0, 4.6), (-6.2, 0.6, 4.3)); cam.at(S.n, (-3.8, -4.4, 4.6), (-6.2, 0.6, 4.4))
    return dict(chars=[dad], bg="#22305A", exposure=-0.2, meta=dict(tears=True, who="dad"))

def s22(S):  # THEN HE WHISPERED, "ME TOO. I ONLY MAKE IT BECAUSE YOUR MOM SAYS SHE LOVES IT."
    kid, dad = table_two(0.6 * 1.08 ** 4); kid.face("smile", 1); dad.face("soft", 1)
    wh = S.f(wt(22, "whispered"))
    dad.pose(1, torso=(0, 0, 0)); dad.pose(wh, torso=(9, 0, 0), head=(4, -20, 8), armR=(130, 20))
    kid.pose(1, head=(0, 0, 0)); kid.face("wow", S.f(wt(22, "mom")) + 2)
    cam = Camera(28)
    cam.at(1, (-6.6, -10.2, 5.0), (-7.0, -0.4, 4.2)); cam.at(S.n, (-6.8, -9.0, 4.9), (-7.0, -0.4, 4.3))
    return dict(chars=[kid, dad], bg="#22305A", exposure=-0.2, meta=dict(whisper=[(S.f(wt(22, "me")), S.f(wt(22, "i")) - 3, "Me too."), (S.f(wt(22, "i")), S.n, "Your mom says she LOVES it.")]))

def s23(S):  # WE BOTH TURNED AND LOOKED AT MOM.
    kid, dad = table_two(0.6 * 1.08 ** 4); kid.face("smile", 1); dad.face("soft", 1)
    tn = S.f(wt(23, "turned"))
    dad.pose(1, head=(0, 0, 0)); dad.pose(tn + 6, head=(0, 75, 0), torso=(0, 20, 0)); dad.face("wow", tn + 8)
    kid.pose(1, head=(0, 0, 0)); kid.pose(tn + 8, head=(0, -40, 0)); kid.face("wow", tn + 10)
    cam = Camera(30)
    cam.at(1, (-6.8, -9.6, 5.0), (-7.0, -0.4, 4.3)); cam.at(S.n, (-6.8, -8.2, 4.8), (-7.0, -0.4, 4.3))
    return dict(chars=[kid, dad], bg="#22305A", exposure=-0.2, meta=dict(sting=tn))

SHOTS = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19, s20, s21, s22, s23, s_mom]

if __name__ == "__main__":
    i = int(sys.argv[1]); only_still = len(sys.argv) > 2
    S = Shot(i); sc = reset()
    cfg = SHOTS[i](S)
    check_zfight()   # refuse to render if any character parts would flicker
    out = os.path.join(HERE, "frames", f"S{i:02d}"); os.makedirs(out, exist_ok=True)
    setup_render(sc, 1, S.n, out, bg=cfg.get("bg", "#9ED8FF"), exposure=cfg.get("exposure", 0.0))
    cull_camera_shadows(sc, cfg["chars"])
    merge_static(cfg["chars"], max_caster=7.5 if cfg.get("set_shadows", True) else 0)
    json.dump(cfg.get("meta", {}), open(os.path.join(out, "meta.json"), "w"))
    if only_still:
        f = int(sys.argv[2]); sc.frame_set(f); sc.render.filepath = os.path.join(HERE, "stills", f"S{i:02d}_{f:03d}.jpg")
        os.makedirs(os.path.dirname(sc.render.filepath), exist_ok=True); bpy.ops.render.render(write_still=True)
    else:
        export_anchors(sc, cfg["chars"], os.path.join(out, "anchors.json"))
        bpy.ops.render.render(animation=True)
        print("DONE", i, S.n)
