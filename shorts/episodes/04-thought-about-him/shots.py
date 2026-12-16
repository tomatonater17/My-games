"""Episode 4 'He Could See How Many Times People Thought About Him' - storyboard as code.
usage: python3.11 shots.py <shot> [frame]"""
import sys, os, json, math
sys.path.insert(0, os.environ.get("BLOCKY_KIT", "/home/claude/kit"))
import bpy
from kit import *
from sets import *

HERE = os.path.dirname(os.path.abspath(__file__))
WORDS = json.load(open(os.path.join(HERE, "voice.wav.words.json")))
LINES = json.load(open(os.path.join(HERE, "voice.wav.json")))
B = [0, 4.17, 5.68, 8.39, 10.14, 12.77, 15.62, 18.33, 20.6, 22.38, 25.54, 29.37, 31.13, 32.78, 34.4,
     35.72, 37.58, 38.34, 39.95, 41.46, 43.47, 46.23, 47.47, 51.21, 53.29, 55.0, 57.3, 59.3, 60.93, 64.03]

def wt(line, word, nth=0):
    ws = [w for w in WORDS if w[3] == line and w[2].lower() == word.lower()]
    return max(ws[min(nth, len(ws) - 1)][0], LINES[line]["start"])

class Shot:
    def __init__(self, i): self.i = i; self.t0 = B[i]; self.n = round((B[i + 1] - B[i]) * FPS)
    def f(self, t): return max(1, min(self.n, round((t - self.t0) * FPS) + 1))

def seat(ch, x, y, rotz, z=1.7, static=False):
    ch.at(1, (x, y, 0), rotz); ch.sit(1, z, static=static)

def tray(parent, n=6):
    t = part("tray", (2.2, 1.4, 0.12), (0, -1.5, 0.2), "#C9CDD4", parent, bevel=0.03)
    for k in range(n): cyl("cookie", 0.28, 0.1, ((k % 3 - 1) * 0.6, (k // 3 - 0.5) * 0.55, 0.12), "#C98B4A", t, 12)
    return t

def briefcase(parent):
    return part("case", (1.2, 0.35, 0.9), (0, 0, -1.9), "#5A3A22", parent, bevel=0.06)

def phone(parent, loc=(0, -0.55, 0.2)):
    return part("phone", (0.35, 0.12, 0.65), loc, "#1E1E1E", parent, bevel=0.04)

def convertible(x, y, col="#3E7BD6"):
    g = empty("conv", (x, y, 0))
    part("cv_body", (6.5, 3.0, 1.4), (0, 0, 1.2), col, g, bevel=0.25)
    part("cv_hood", (2.2, 2.9, 0.2), (2.0, 0, 2.0), col, g, bevel=0.08)
    part("cv_glass", (0.15, 2.6, 0.9), (0.8, 0, 2.4), "#BFE6FF", g, bevel=0.04)
    part("cv_seat", (1.2, 2.4, 0.4), (-0.8, 0, 1.75), "#2A2A2A", g, bevel=0.06)
    part("cv_wheelr", (0.25, 0.8, 0.8), (0.3, 0.6, 2.4), "#1E1E1E", g, bevel=0.1)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl("wheel", 0.7, 0.5, (sx * 2.1, sy * 1.45, 0.7), "#1E1E1E", g, rot=(math.pi / 2, 0, 0))
    return g

def meeting_room():
    room(22, 16, 15, wall="#D9DDE3", floor="#8B8F99")
    floor_lines(22, 16, "#8B8F99", "#6E727C", 1.6)
    table(0, 1.5, 7.0, 3.4, col="#6B4A2A")
    part("chart", (5.0, 0.2, 3.2), (0, 7.6, 6.4), "#FFFFFF", bevel=0.04)
    for k, (h, c) in enumerate(((1.0, "#E8473C"), (1.6, "#F2C14E"), (2.3, "#35D45A"))):
        part("bar", (0.9, 0.1, h), (-1.4 + k * 1.4, 7.45, 5.0 + h / 2), c, bevel=0.02)
    window(-7.0, 7.7, 7.5, 3.6, 3.6)
    plant(9.0, 6.0, 1.0)

def flip(ch, f0, dur=18, height=2.2, rotz=0):
    ch.jump(f0, height, dur)
    key(ch.root, "rotation_euler", f0, (0, 0, math.radians(rotz)), "LINEAR")
    key(ch.root, "rotation_euler", f0 + dur, (-2 * math.pi, 0, math.radians(rotz)), "LINEAR")

# ------------------------------------------------------------------ shots
def s0(S):  # ABOVE EVERYONE'S HEAD, I CAN SEE HOW MANY TIMES THEY THOUGHT ABOUT ME TODAY
    street("day")
    kid = Character("kid"); kid.face("smile", 1)
    kid.walk(1, S.n - 10, (0, 4.0, 0), (0, -1.0, 0), stride_frames=10)
    ppl = [Character(w, (x, y, 0), rotz=r, name=n) for (w, x, y, r, n) in
           (("jogger", -4.2, 0.6, 30, "p1"), ("lady", 3.8, 0.2, -30, "p2"), ("worker", -7.0, 3.0, 40, "p3"), ("oldman", 6.6, 2.6, -40, "p4"))]
    for p in ppl: p.face("smile", 1); p.idle(1, S.n, 0.8)
    cam = Camera(28)
    cam.at(1, (0.4, -14.5, 4.4), (0, 1.0, 3.6)); cam.at(S.n, (0.2, -10.5, 4.0), (0, 0.0, 3.6))
    h = S.f(wt(0, "head"))
    nums = {"p1": [[h, 0]], "p2": [[h + 6, 1]], "p3": [[h + 12, 0]], "p4": [[h + 18, 0]], "kid": []}
    return dict(chars=[kid] + ppl, bg="#9ED8FF", set_shadows=False, meta=dict(nums=nums))

def s1(S):  # MY BEST FRIEND? TWO.
    classroom()
    fr = Character("teen", (-1.0, -2.0, 0), rotz=-15, name="friend"); fr.face("happy", 1)
    fr.wave(S.f(wt(1, "friend")) - 4, 2)
    cam = Camera(32)
    cam.at(1, (-0.2, -9.0, 4.2), (-1.0, -2.0, 3.4)); cam.at(S.n, (-0.4, -7.6, 4.0), (-1.0, -2.0, 3.4))
    return dict(chars=[fr], bg="#F3E6C8", meta=dict(nums={"friend": [[S.f(wt(1, "two")), 2]]}))

def s2(S):  # MY TEACHER? JUST ONE, WHEN SHE MARKED ME ABSENT.
    classroom()
    t = Character("lady", (-1.6, 6.0, 0), rotz=10, name="teacher"); t.face("blank", 1)
    part("clip", (1.0, 0.1, 1.3), (0, -0.7, 0.3), "#8B5A33", t.torso, bevel=0.04)
    t.pose(1, armL=(70, 4), armR=(60, -10))
    for f in range(1, S.n, 8): t.pose(f, armR=(60 + (8 if (f // 8) % 2 else 0), -10))
    ab = S.f(wt(2, "absent"))
    t.face("bored", ab)
    cam = Camera(30)
    cam.at(1, (0.4, -2.0, 4.6), (-1.6, 6.0, 4.0)); cam.at(S.n, (0.0, -0.6, 4.5), (-1.6, 6.0, 4.0))
    return dict(chars=[t], bg="#F3E6C8", meta=dict(nums={"teacher": [[S.f(wt(2, "one")), 1]]}, absent=ab))

def s3(S):  # THE GIRL I LIKE? ZERO.
    classroom()
    g = Character("mia", (0.6, -1.6, 0), rotz=-15, name="crush"); g.face("smile", 1); g.idle(1, S.n, 0.8)
    kid = Character("kid", (-1.4, -5.6, 0), rotz=165); kid.face("soft", 1)
    z = S.f(wt(3, "zero"))
    kid.face("sad", z + 4); kid.pose(z + 4, head=(12, 0, 0))
    cam = Camera(30)
    cam.at(1, (2.8, -10.4, 4.8), (0.0, -1.8, 3.6)); cam.at(S.n, (2.4, -9.2, 4.6), (0.2, -1.8, 3.7))
    return dict(chars=[g, kid], bg="#F3E6C8", meta=dict(nums={"crush": [[z, 0]]}, trombone=z))

def s4(S):  # SO I SPENT THE WHOLE WEEK TRYING TO RAISE MY NUMBERS.
    kid_room()
    kid = Character("kid", (0, -1.0, 0)); kid.face("determined", 1)
    r = S.f(wt(4, "raise"))
    kid.pose(1, armL=(-15, 40), armR=(-15, 40)); kid.pose(r, armR=(10, 165), armL=(-15, 40), head=(-8, 0, 0))
    cam = Camera(30)
    cam.at(1, (0.6, -8.8, 3.2), (0, -1.0, 3.2)); cam.at(S.n, (0.3, -6.8, 3.0), (0, -1.0, 3.3))
    return dict(chars=[kid], bg="#BFDDF7", meta=dict(counter=("OPERATION: GET NOTICED", r)))

def crowd(names=("teen", "mia", "jogger", "lady")):
    out = []
    for k, w in enumerate(names):
        x = -5.4 + k * 3.6; c = Character(w, (x, 2.8 + (k % 2) * 1.2, 0), rotz=180 + (x * 4), name=f"c{k}")
        c.face("smile", 1); out.append(c)
    return out

def s5(S):  # I DID A BACKFLIP AT RECESS. EVERYONE HIT FOURTEEN.
    street("day")
    kid = Character("kid", (0, -1.2, 0)); kid.face("big", 1)
    cs = crowd()
    bf = S.f(wt(5, "backflip"))
    flip(kid, bf, 18)
    f14 = S.f(wt(5, "fourteen"))
    for c in cs: c.face("wow", bf + 8); c.pose(bf + 10, armL=(10, 150), armR=(10, 150))
    cam = Camera(26)
    cam.at(1, (2.4, -12.5, 3.6), (0, 1.0, 3.6)); cam.at(S.n, (1.6, -11.0, 3.4), (0, 1.0, 3.6))
    nums = {f"c{k}": [[1, 0], [f14 - 6, 14]] for k in range(4)}
    return dict(chars=[kid] + cs, bg="#9ED8FF", set_shadows=False, meta=dict(nums=nums))

def s6(S):  # THEN I LANDED ON MY FACE. BACK TO ZERO.
    street("day")
    kid = Character("kid", (0, -1.2, 0)); kid.face("big", 1)
    cs = crowd()
    for c in cs: c.face("wow", 1)
    land = S.f(wt(6, "face"))
    key(kid.root, "location", 1, Vector((0, -1.2, 2.4))); key(kid.root, "rotation_euler", 1, (-math.radians(250), 0, 0))
    key(kid.root, "location", land, Vector((0, -1.2, 0.55))); key(kid.root, "rotation_euler", land, (-math.radians(270), 0, 0))
    kid.face("worried", land)
    bk = S.f(wt(6, "back"))
    for c in cs: c.face("bored", bk); c.pose(bk + 4, armL=(0, 6), armR=(0, 6))
    cam = Camera(30)
    cam.at(1, (3.0, -12.5, 5.0), (0, 0.4, 1.8)); cam.at(S.n, (2.4, -11.0, 4.6), (0, 0.4, 1.6))
    nums = {f"c{k}": [[1, 14], [bk, 0]] for k in range(4)}
    return dict(chars=[kid] + cs, bg="#9ED8FF", set_shadows=False, meta=dict(nums=nums, shake=land))

RING = ((-3.8, -5.0), (-3.0, -7.2), (3.0, -7.2), (3.8, -5.0))
def ring_rot(x, y, kx=0.0, ky=-3.6): return math.degrees(math.atan2(kx - x, -(ky - y)))
def s7(S):  # I HANDED OUT FREE COOKIES. TWENTY THREE!
    classroom()
    kid = Character("kid", (0, -3.6, 0), rotz=0); kid.face("happy", 1)
    tray(kid.torso); kid.pose(1, armL=(75, 2), armR=(75, 2))
    cs = []
    for k, (w, (x, y)) in enumerate(zip(("teen", "mia", "worker", "jogger"), RING)):
        c = Character(w, (x, y, 0), rotz=ring_rot(x, y), name=f"c{k}"); c.face("happy", 1); cs.append(c)
        c.pose(1, armR=(60, 0))
    tw = S.f(wt(7, "twenty"))
    cam = Camera(30)
    cam.at(1, (0.8, -15.0, 5.6), (0, -5.2, 3.4)); cam.at(S.n, (0.4, -13.4, 5.4), (0, -5.0, 3.4))
    nums = {f"c{k}": [[1, 2], [tw - 4, 23]] for k in range(4)}
    return dict(chars=[kid] + cs, bg="#F3E6C8", meta=dict(nums=nums))

def s8(S):  # UNTIL THE COOKIES RAN OUT.
    classroom()
    kid = Character("kid", (0, -3.6, 0), rotz=0); kid.face("happy", 1)
    t = part("tray", (2.2, 1.4, 0.12), (0, -1.5, 0.2), "#C9CDD4", kid.torso, bevel=0.03)
    kid.pose(1, armL=(75, 2), armR=(75, 2))
    ro = S.f(wt(8, "ran"))
    kid.face("worried", ro)
    cs = []
    for k, (w, (x, y)) in enumerate(zip(("teen", "mia", "worker", "jogger"), RING)):
        c = Character(w, (x, y, 0), rotz=ring_rot(x, y), name=f"c{k}"); c.face("bored", 1); cs.append(c)
        c.walk(ro - 4, S.n, (x, y, 0), (x * 4, y - 2, 0), stride_frames=8)
    cam = Camera(30)
    cam.at(1, (0.8, -15.0, 5.6), (0, -5.2, 3.4)); cam.at(S.n, (0.2, -12.4, 5.0), (0, -4.6, 3.4))
    nums = {f"c{k}": [[1, 23], [ro, 0]] for k in range(4)}
    return dict(chars=[kid] + cs, bg="#F3E6C8", meta=dict(nums=nums))

def s9(S):  # I EVEN TRIED BEING MYSTERIOUS. NOBODY NOTICED.
    street("day")
    kid = Character("kid", (-1.0, -1.6, 0), rotz=20); kid.face("blank", 1)
    part("shades", (1.36, 0.1, 0.32), (0, -0.66, 0.86), "#111111", kid.head, bevel=0.04)
    kid.pose(1, armL=(40, -30), armR=(40, -30), head=(-6, 15, 0))
    ps = []
    for k, (w, d) in enumerate((("jogger", 1), ("lady", -1), ("worker", 1))):
        p = Character(w, name=f"p{k}"); p.face("smile", 1); ps.append(p)
        f0 = 1 + k * 22; p.walk(f0, f0 + 50, (-9 * d, 1.4 + k * 0.9, 0), (9 * d, 1.4 + k * 0.9, 0), stride_frames=9)
    no = S.f(wt(9, "nobody")); kid.face("sad", no + 6)
    cam = Camera(30)
    cam.at(1, (0.4, -10.0, 3.6), (-0.6, -1.0, 3.2)); cam.at(S.n, (0.2, -8.4, 3.5), (-0.8, -1.0, 3.3))
    nums = {f"p{k}": [[1, 0]] for k in range(3)}
    return dict(chars=[kid] + ps, bg="#9ED8FF", set_shadows=False, meta=dict(nums=nums))

def s10(S):  # THAT NIGHT I DECIDED NOBODY REALLY THINKS ABOUT ME. NOT FOR REAL.
    info = kid_room(night=True)
    kid = Character("kid", (info["bed_x"] + 2.0, info["bed_y"] - 1.0, 0)); kid.sit(1, info["bed_seat"]); kid.face("sad", 1)
    kid.pose(1, head=(14, 0, 0), armL=(30, 10), armR=(30, 10))
    cam = Camera(30)
    cam.at(1, (-3.0, -6.0, 4.0), (-4.5, 2.8, 2.8)); cam.at(S.n, (-3.6, -3.8, 3.6), (-4.5, 2.8, 2.6))
    return dict(chars=[kid], bg="#3A4670", exposure=-0.4, meta=dict(dark=True))

def s11(S):  # THEN DAD CAME HOME FROM WORK.
    living("evening")
    dad = Character("dad"); dad.face("tired", 1); briefcase(dad.arm_r)
    dad.walk(1, S.n - 8, (10.0, 7.6, 0), (6.0, 2.0, 0), stride_frames=10)
    kid = Character("kid", (-1.0, 6.0, 0), rotz=0); kid.sit(1, 1.45, static=True); kid.face("sad", 1)
    cam = Camera(28)
    cam.at(1, (2.0, -8.0, 5.0), (6.0, 4.0, 3.6)); cam.at(S.n, (2.6, -6.4, 4.8), (5.6, 3.0, 3.6))
    return dict(chars=[dad, kid], bg="#8E78B8", meta=dict(nums={"dad": []}))

def s12(S):  # AND I SAW HIS NUMBER.
    living("evening")
    kid = Character("kid", (-1.0, 5.4, 0), rotz=-20); kid.sit(1, 1.45); kid.face("sad", 1)
    sw = S.f(wt(12, "saw"))
    kid.pose(1, head=(10, 0, 0)); kid.pose(sw, head=(-22, 25, 0)); kid.face("wow", sw + 2)
    cam = Camera(32)
    cam.at(1, (1.4, -0.6, 3.0), (-1.0, 5.4, 3.5)); cam.at(S.n, (1.0, 0.2, 3.0), (-1.0, 5.4, 3.6))
    return dict(chars=[kid], bg="#8E78B8")

def s13(S):  # THREE HUNDRED FORTY SEVEN.
    living("evening")
    dad = Character("dad", (4.4, 2.6, 0), rotz=-25); dad.face("soft", 1); briefcase(dad.arm_r)
    th = S.f(wt(13, "three"))
    cam = Camera(30)
    cam.at(1, (2.0, -4.4, 2.8), (4.4, 2.6, 5.0)); cam.at(S.n, (2.4, -3.2, 2.8), (4.4, 2.6, 5.2))
    return dict(chars=[dad], bg="#8E78B8", meta=dict(nums={"dad": [[1, 0], [S.n - 4, 347]]}, big="dad", glow=th))

def s14(S):  # ON A TUESDAY.
    living("evening")
    kid = Character("kid", (-1.0, 5.4, 0), rotz=-20); kid.sit(1, 1.45); kid.face("wow", 1)
    kid.pose(1, head=(-22, 25, 0)); kid.pose(S.n, head=(-24, 25, 0))
    cam = Camera(40)
    cam.at(1, (0.6, 1.0, 3.9), (-1.0, 5.4, 3.7)); cam.at(S.n, (0.3, 1.8, 3.85), (-1.0, 5.4, 3.7))
    return dict(chars=[kid], bg="#8E78B8", meta=dict(counter=("TUESDAY", S.f(wt(14, "tuesday")))))

def s15(S):  # HE THOUGHT ABOUT ME ON THE DRIVE TO WORK.
    street("day")
    car = convertible(-14, 4.2)
    dad = Character("dad", (-14.8, 4.2, 0), rotz=90); dad.sit(1, 1.95); dad.face("soft", 1)
    dad.pose(1, armL=(70, 0), armR=(70, 0))
    key(car, "location", 1, Vector((-14, 4.2, 0)), "LINEAR"); key(car, "location", S.n, Vector((-4, 4.2, 0)), "LINEAR")
    loc = dad.root.location.copy()
    key(dad.root, "location", 1, loc, "LINEAR"); key(dad.root, "location", S.n, loc + Vector((10, 0, 0)), "LINEAR")
    cam = Camera(26)
    cam.at(1, (-11.0, -9.5, 4.6), (-14, 4.2, 3.4)); cam.at(S.n, (-3.0, -9.5, 4.6), (-4, 4.2, 3.4))
    return dict(chars=[dad], bg="#9ED8FF", set_shadows=False, meta=dict(nums={"dad": [[1, 120], [S.n, 141]]}, plus="dad"))

def s16(S):  # AT LUNCH.
    kitchen()
    dad = Character("dad", (-6.0, 0.6, 0), rotz=0); dad.face("soft", 1)
    part("sandwich", (1.2, 0.5, 0.45), (0, -1.1, 0.2), "#F2C14E", dad.torso, bevel=0.08)
    dad.pose(1, armL=(80, 10), armR=(80, -10))
    cam = Camera(30)
    cam.at(1, (-4.6, -7.4, 4.8), (-6.0, 0.6, 4.0)); cam.at(S.n, (-5.0, -6.4, 4.7), (-6.0, 0.6, 4.1))
    return dict(chars=[dad], bg="#CFEAD9", meta=dict(nums={"dad": [[1, 214], [S.n, 226]]}, plus="dad"))

def s17(S):  # IN EVERY BORING MEETING.
    meeting_room()
    dad = Character("dad", (0, -1.0, 0), rotz=180)
    ppl = [Character(w, name=n) for (w, n) in (("worker", "m1"), ("lady", "m2"), ("oldman", "m3"))]
    seat(dad, 0, -1.4, 0, 1.7); dad.face("soft", 1)
    for c, (x, y, r) in zip(ppl, ((-3.0, 1.5, -90), (3.0, 1.5, 90), (0, 4.4, 180))): seat(c, x, y, r, 1.7, static=True); c.face("tired", 1)
    cam = Camera(30)
    cam.at(1, (2.0, -11.4, 6.4), (0, 1.0, 3.4)); cam.at(S.n, (1.4, -10.0, 6.0), (0, 0.6, 3.6))
    return dict(chars=[dad] + ppl, bg="#D9DDE3", meta=dict(nums={"dad": [[1, 290], [S.n, 312]]}, plus="dad"))

def s18(S):  # EVERY SINGLE DAY.
    info = dad_room()
    dad = Character("dad", (1.6, 1.6, 0), rotz=0); dad.sit(1, 1.8); dad.face("soft", 1)
    part("photo", (0.8, 0.1, 1.0), (0, -1.0, 0.4), "#F2C14E", dad.torso, bevel=0.04)
    dad.pose(1, armL=(70, 4), armR=(70, 4), head=(12, 0, 0))
    cam = Camera(30)
    cam.at(1, (2.4, -6.4, 3.6), (1.6, 1.6, 3.2)); cam.at(S.n, (2.0, -5.0, 3.5), (1.6, 1.6, 3.2))
    return dict(chars=[dad], bg="#3E4E73", exposure=-0.3, meta=dict(nums={"dad": [[1, 347]]}, plus="dad"))

def s19(S):  # EVEN THE DAY I BROKE HIS PHONE.
    living()
    dad = Character("dad", (2.6, 1.0, 0), rotz=-20); dad.face("wow", 1)
    kid = Character("kid", (-0.6, 0.2, 0), rotz=20); kid.face("worried", 1)
    part("ph_a", (0.35, 0.65, 0.12), (0.8, -0.6, 0.08), "#1E1E1E", bevel=0.04, rot=(0, 0, 0.4))
    part("ph_b", (0.35, 0.5, 0.12), (1.3, -0.2, 0.08), "#1E1E1E", bevel=0.04, rot=(0, 0, -0.7))
    br = S.f(wt(17, "phone"))
    dad.pose(1, armL=(20, 20), armR=(20, 20)); dad.face("soft", br + 8); dad.pose(br + 8, armR=(60, 60))
    cam = Camera(30)
    cam.at(1, (0.6, -7.0, 4.2), (1.0, 0.6, 2.8)); cam.at(S.n, (0.8, -6.0, 4.0), (1.0, 0.6, 2.9))
    return dict(chars=[dad, kid], bg="#BFA6E0", meta=dict(nums={"dad": [[1, 347], [br + 8, 348]]}, plus="dad"))

def mirror_kid(S, walk_to=None, face="blank"):
    info = bathroom(); my = info["mirror_y"]
    kid = Character("kid", (0, 3.6, 0), rotz=180); refl = Character("kid", mirror_pos((0, 3.6, 0), my), rotz=0, name="kidR")
    kid.face(face, 1); refl.face(face, 1)
    return kid, refl, my

def s20(S):  # THEN I LOOKED IN THE MIRROR, AND SAW MY NUMBER FOR HIM.
    info = bathroom(); my = info["mirror_y"]
    kid = Character("kid"); refl = Character("kid", name="kidR")
    stop = S.f(wt(18, "mirror")) + 6
    kid.walk(1, stop, (-4.5, -2.6, 0), (0, 3.6, 0), stride_frames=9)
    refl.walk(1, stop, mirror_pos((-4.5, -2.6, 0), my), mirror_pos((0, 3.6, 0), my), stride_frames=9)
    kid.at(stop + 6, rotz=180); refl.at(stop + 6, rotz=0)
    kid.face("sad", 1); refl.face("sad", 1)
    cam = Camera(30)
    cam.at(1, (2.2, -9.0, 5.6), (0, 5.0, 4.0)); cam.at(S.n, (1.0, -4.6, 5.0), (0, 8.0, 4.0))
    return dict(chars=[kid, refl], bg="#EAF6FA", meta=dict(nums={"kidR": [[S.f(wt(18, "number")), 0]]}))

def s21(S):  # ZERO.
    kid, refl, my = mirror_kid(S, face="sad")
    kid.pose(1, head=(8, 0, 0)); refl.pose(1, head=(8, 0, 0))
    cam = Camera(36)
    cam.at(1, (2.2, 1.0, 4.8), (-0.3, 10.4, 4.6)); cam.at(S.n, (2.0, 1.6, 4.8), (-0.3, 10.4, 4.6))
    return dict(chars=[kid, refl], bg="#EAF6FA", meta=dict(nums={"kidR": [[1, 0]]}, big="kidR", trombone=4))

def s22(S):  # I WAS SO BUSY COUNTING EVERYONE ELSE, I NEVER ONCE THOUGHT ABOUT HIM.
    kid, refl, my = mirror_kid(S, face="sad")
    for f in (1, S.n): kid.pose(f, head=(14, 0, 0)); refl.pose(f, head=(14, 0, 0))
    cam = Camera(30)
    cam.at(1, (3.2, -2.4, 5.0), (0, 7.0, 4.4)); cam.at(S.n, (1.8, 0.0, 4.8), (0, 7.5, 4.5))
    return dict(chars=[kid, refl], bg="#EAF6FA", meta=dict(nums={"kidR": [[1, 0]]}, dark=True))

def s23(S):  # SO THE NEXT MORNING, I MADE HIM BREAKFAST.
    kitchen()
    dad = Character("dad", (-6.0, 0.8, 0), rotz=-15); dad.face("tired", 1)
    kid = Character("kid"); kid.face("happy", 1)
    bf = S.f(wt(21, "breakfast"))
    kid.walk(1, bf - 2, (-1.5, -4.0, 0), (-5.6, -2.6, 0), stride_frames=8, carry=True)
    pl = part("plate", (1.6, 1.6, 0.1), (0, -1.5, 0.2), "#FFFFFF", kid.torso, bevel=0.03)
    for k in range(3): cyl("pancake", 0.6, 0.14, (0, 0, 0.12 + k * 0.15), "#E2A65A", pl, 14)
    dad.face("happy", bf + 6); dad.pose(bf + 6, armL=(10, 140))
    cam = Camera(28)
    cam.at(1, (-2.2, -11.0, 7.0), (-5.6, -0.6, 3.0)); cam.at(S.n, (-2.8, -9.8, 6.6), (-5.8, -0.6, 3.0))
    return dict(chars=[dad, kid], bg="#CFEAD9", meta=dict(counter=("ME > DAD: ", 1), tally=[[1, 1], [S.n, 9]]))

def s24(S):  # I SNUCK A NOTE INTO HIS LUNCH.
    kitchen()
    kid = Character("kid", (-1.0, 5.0, 0), rotz=180); kid.face("happy", 1)
    part("lunchbox", (1.8, 1.0, 1.1), (-1.0, 6.4, 3.65), "#E8473C", bevel=0.1)
    nt = S.f(wt(22, "note"))
    kid.pose(1, armR=(40, 10)); kid.pose(nt, armR=(85, 5)); kid.pose(nt + 10, armR=(60, 5))
    part("note", (0.7, 0.05, 0.5), (0, -0.2, -2.0), "#FFFFFF", kid.arm_r, bevel=0.02)
    cam = Camera(30)
    cam.at(1, (6.0, 0.8, 5.8), (-1.0, 5.8, 3.6)); cam.at(S.n, (5.2, 1.4, 5.6), (-1.0, 5.8, 3.6))
    return dict(chars=[kid], bg="#CFEAD9", meta=dict(counter=("ME > DAD: ", 1), tally=[[1, 9], [S.n, 30]]))

def s25(S):  # I CALLED HIM AT WORK JUST TO SAY HI.
    living()
    kid = Character("kid", (-1.0, 5.4, 0), rotz=-20); kid.sit(1, 1.45); kid.face("happy", 1)
    phone(kid.arm_r, (0, -0.6, -1.9)); kid.pose(1, armR=(150, -25), head=(0, 0, 6))
    hi = S.f(wt(23, "hi")); kid.face("big", hi)
    cam = Camera(30)
    cam.at(1, (1.6, -1.2, 3.9), (-1.0, 5.4, 3.4)); cam.at(S.n, (1.2, -0.4, 3.8), (-1.0, 5.4, 3.4))
    return dict(chars=[kid], bg="#BFA6E0", meta=dict(counter=("ME > DAD: ", 1), tally=[[1, 30], [S.n, 120]]))

def s26(S):  # THAT NIGHT, I CHECKED THE MIRROR AGAIN.
    info = bathroom(); my = info["mirror_y"]
    kid = Character("kid"); refl = Character("kid", name="kidR")
    stop = S.f(wt(24, "mirror")) + 4
    kid.walk(1, stop, (-4.5, -2.6, 0), (0, 3.6, 0), stride_frames=9)
    refl.walk(1, stop, mirror_pos((-4.5, -2.6, 0), my), mirror_pos((0, 3.6, 0), my), stride_frames=9)
    kid.at(stop + 6, rotz=180); refl.at(stop + 6, rotz=0)
    kid.face("worried", 1); refl.face("worried", 1)
    cam = Camera(30)
    cam.at(1, (-2.2, -9.0, 5.6), (0, 5.0, 4.0)); cam.at(S.n, (-1.0, -4.6, 5.0), (0, 8.0, 4.0))
    return dict(chars=[kid, refl], bg="#EAF6FA", exposure=-0.25)

def s27(S):  # THREE HUNDRED FORTY EIGHT.
    kid, refl, my = mirror_kid(S, face="wow")
    e = S.f(wt(25, "eight"))
    kid.face("happy", e + 2); refl.face("happy", e + 2)
    cam = Camera(36)
    cam.at(1, (2.2, 1.0, 4.8), (-0.3, 10.4, 4.8)); cam.at(S.n, (2.0, 1.8, 4.8), (-0.3, 10.4, 4.9))
    return dict(chars=[kid, refl], bg="#EAF6FA", exposure=-0.25, meta=dict(nums={"kidR": [[1, 0], [e, 348]]}, big="kidR", glow=e, confetti=e))

def s28(S):  # DAD IS STILL MAD THAT I'M WINNING.
    info = living()
    kid = Character("kid", (-2.4, 6.0, 0), rotz=0); kid.sit(1, info["couch_seat"]); kid.face("big", 1)
    dad = Character("dad", (0.4, 6.0, 0), rotz=0); dad.sit(1, info["couch_seat"]); dad.face("determined", 1)
    dad.pose(1, armL=(40, -30), armR=(40, -30), head=(0, 20, 0))
    mad = S.f(wt(26, "mad")); wn = S.f(wt(26, "winning"))
    kid.pose(wn, armL=(10, 160), armR=(10, 160)); dad.face("soft", S.n - 18); dad.pose(S.n - 18, head=(0, -20, 0))
    cam = Camera(30)
    cam.at(1, (-1.0, -6.0, 4.4), (-1.0, 6.0, 3.4)); cam.at(S.n, (-1.0, -4.0, 4.2), (-1.0, 6.0, 3.6))
    return dict(chars=[kid, dad], bg="#BFA6E0", meta=dict(nums={"dad": [[1, 347]], "kid": [[1, 348]]}))

SHOTS = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19, s20, s21, s22, s23, s24, s25, s26, s27, s28]

if __name__ == "__main__":
    i = int(sys.argv[1]); only_still = len(sys.argv) > 2
    S = Shot(i); sc = reset()
    cfg = SHOTS[i](S)
    check_zfight()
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
