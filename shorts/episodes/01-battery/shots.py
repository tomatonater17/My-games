"""Episode 1 v3 'He Could See Everyone's Battery' - storyboard as code.
usage: python3.11 shots.py <shot_index>   -> renders frames/S<i>/f_####.jpg + frames/S<i>/anchors.json
Every action is keyed to the narration via word times (voice.wav.words.json)."""
import sys, os, json, math
sys.path.insert(0, "/home/claude/kit")
import bpy
from kit import *
from sets import *

HERE = os.path.dirname(os.path.abspath(__file__))
WORDS = json.load(open(os.path.join(HERE, "voice.wav.words.json")))
LINES = json.load(open(os.path.join(HERE, "voice.wav.json")))
B = [0, 3.09, 5.38, 8.39, 10.82, 12.66, 15.03, 17.93, 20.71, 22.50, 24.92, 28.36, 31.76, 36.40]

def wt(line, word, nth=0):
    ws = [w for w in WORDS if w[3] == line and w[2].lower() == word.lower()]
    return max(ws[min(nth, len(ws) - 1)][0], LINES[line]["start"])

class Shot:
    def __init__(self, i):
        self.i = i; self.t0 = B[i]; self.n = round((B[i + 1] - B[i]) * FPS)
    def f(self, t):  # global seconds -> local frame
        return max(1, min(self.n, round((t - self.t0) * FPS) + 1))

# ------------------------------------------------------------------ shots
def s0(S):  # HOOK: Dad close-up, 1% for three years
    living("evening")
    dad = Character("dad", (-1, -1.2, 0)); dad.face("tired", 1)
    dad.idle(1, S.n, amp=0.6)
    dad.pose(1, head=(8, 0, 0), armL=(2, 3), armR=(-2, 3))
    dad.pose(30, head=(12, -6, 0), armR=(15, 160), armL=(2, 3))      # rubs the back of his neck
    dad.pose(42, head=(14, -4, 0), armR=(10, 150))
    dad.pose(54, head=(12, -8, 0), armR=(15, 162))
    dad.pose(66, head=(4, 0, 0), armR=(0, 3), armL=(2, 3))
    dad.pose(S.f(wt(0, "years")), head=(-2, 0, 0))                     # looks up at us on "years"
    dad.blink([20, 72])
    cam = Camera(50)
    cam.at(1, (-0.1, -10.5, 5.6), (-1, -1.2, 4.55)); cam.at(S.n, (-0.6, -7.4, 5.1), (-1, -1.2, 4.6))
    return dict(chars=[dad], bg="#8E78B8", exposure=-0.25)

def s1(S):  # STREET: everyone has one / only I can see them
    street("day")
    lady = Character("lady"); old = Character("oldman"); teen = Character("teen")
    lady.walk(1, S.n, (-15, -1.0, 0), (-5, -1.0, 0), stride_frames=10)
    old.walk(1, S.n, (13, -0.4, 0), (5, -0.4, 0), stride_frames=12, arm=18, leg=22)
    teen.walk(1, S.n, (-6, 12.2, 0), (4, 12.2, 0), stride_frames=9)
    kid = Character("kid", (0.4, -6.8, 0)); kid.face("wow", 1); kid.idle(1, S.n)
    only = S.f(wt(1, "only"))
    kid.pose(1, head=(0, -50, 0)); kid.pose(only - 8, head=(0, -42, 0)); kid.pose(only, head=(0, 0, 0))
    kid.face("smile", only + 2)
    cam = Camera(30)
    cam.at(1, (0, -30, 13), (0, 4, 3.0), lens=28)
    cam.at(only - 4, (1.0, -19, 6.5), (0, -2, 3.4), lens=32)
    cam.at(S.n, (1.3, -12.6, 4.1), (0.4, -6.8, 3.6), lens=42)
    return dict(chars=[lady, old, teen, kid], bg="#9ED8FF", set_shadows=False)

def s2(S):  # GREEN means happy / RED means running on empty
    street("day")
    jog = Character("jogger"); jog.face("happy", 1)
    jog.walk(1, 50, (-14, -1.0, 0), (6, -1.0, 0), stride_frames=6, arm=45, leg=45, bounce=0.3)
    jog.walk(50, S.n, (6, -1.0, 0), (18, -1.0, 0), stride_frames=6, arm=45, leg=45, bounce=0.3)
    jog.wave(22, cycles=1, side="L")
    bench(10, 0.9)
    wk = Character("worker", (10, 0.4, 0)); wk.sit(1, 1.75); wk.face("tired", 1)
    red = S.f(wt(2, "red"))
    wk.pose(1, head=(14, 0, 0), armL=(30, 6), armR=(30, 6), torso=(10, 0, 0))
    wk.pose(red + 10, head=(26, 4, 0), armL=(35, 6), armR=(35, 6), torso=(16, 0, 0))
    wk.pose(S.n, head=(30, 6, 0), armL=(38, 6), armR=(38, 6), torso=(18, 0, 0))
    wk.blink([red + 25])
    cam = Camera(26)
    cam.at(1, (-9, -13.5, 4.6), (-12, -1, 3.2))
    cam.at(30, (-3, -13.5, 4.6), (-1, -1, 3.3))
    cam.at(red - 3, (3.5, -13.0, 4.5), (6.5, -0.5, 3.0))
    cam.at(S.n, (7.0, -10.8, 4.2), (10, 0.4, 3.0), lens=34)
    return dict(chars=[jog, wk], bg="#9ED8FF", set_shadows=False)

def s3(S):  # PLAN: operation charge dad
    kid_room(False)
    kid = Character("kid", (-2.6, 5.4, 0), rotz=180); kid.face("determined", 1)
    poster = plane_tex("plan", 2.2, 2.8, os.path.join(TEX, "plan.png"), (-2.6, 4.6, 4.2))
    key(poster, "location", 1, Vector((-2.6, 4.6, 4.2))); key(poster, "location", 18, Vector((-2.6, 7.58, 6.9)))
    kid.pose(1, armL=(120, 8), armR=(120, 8), head=(-15, 0, 0))
    kid.pose(18, armL=(160, 8), armR=(160, 8), head=(-20, 0, 0))
    kid.pose(24, armL=(150, 10), armR=(150, 10), head=(-18, 0, 0))
    kid.pose(30, armL=(0, 4), armR=(0, 4), head=(-10, 0, 0))
    kid.at(30, rotz=180); kid.at(40, rotz=0)               # turns to us
    ch = S.f(wt(3, "charge"))
    kid.pose(ch - 4, armR=(20, 20), armL=(0, 4), head=(0, 0, 0))
    kid.pose(ch + 2, armR=(30, 165), armL=(0, 4), head=(-6, 0, 0))   # fist pump
    kid.pose(ch + 8, armR=(30, 150), head=(-4, 0, 0))
    kid.pose(S.n, armR=(30, 158), head=(-6, 0, 0))
    cam = Camera(26)
    cam.at(1, (-0.6, -4.8, 2.4), (-2.6, 6.0, 5.6)); cam.at(S.n, (-1.4, -1.6, 2.6), (-2.6, 6.0, 5.2))
    return dict(chars=[kid], bg="#BFDDF7")

def s4(S):  # BREAKFAST IN BED  +5
    dad_room()
    dad = Character("dad", (0, 4.4, 0)); dad.sit(1, 2.05); dad.face("tired", 1)
    part("blanket_lump", (3.9, 3.6, 1.5), (0, 1.9, 2.1), "#9AA3AF", bevel=0.35)
    dad.pose(1, head=(6, 0, 0), armL=(30, 8), armR=(30, 8))
    kid = Character("kid"); kid.face("happy", 1)
    arrive = S.f(wt(4, "bed"))
    kid.walk(1, arrive, (8, -3.0, 0), (2.9, 1.6, 0), stride_frames=8, carry=True)
    kid.at(arrive + 6, rotz=-60)
    tray = part("tray", (2.0, 1.3, 0.15), (0, -1.55, 0.25), "#C9A46B", kid.torso, bevel=0.04)
    part("plate", (1.0, 1.0, 0.1), (-0.3, 0, 0.12), "#FFFFFF", tray, bevel=0.03)
    part("toast", (0.6, 0.6, 0.2), (-0.3, 0, 0.25), "#D89A4A", tray, bevel=0.05)
    part("oj", (0.4, 0.4, 0.6), (0.55, 0.1, 0.38), "#FFA51E", tray, bevel=0.06)
    five = S.f(wt(4, "five"))
    dad.face("soft", arrive); dad.pose(arrive, head=(0, 30, 0), armL=(40, 10), armR=(40, 10))
    dad.pose(five, head=(-4, 28, 0), armL=(50, 12), armR=(50, 12))
    cam = Camera(32)
    cam.at(1, (-5.5, -7.5, 6.6), (1.0, 2.8, 3.4)); cam.at(S.n, (-4.6, -6.2, 6.2), (1.2, 3.0, 3.6))
    return dict(chars=[dad, kid], bg="#3E4E73")

def s5(S):  # CHORES  +10
    kitchen()
    kid = Character("kid", (-4.0, 4.9, 0), rotz=180); kid.face("happy", 1)
    for k in range(0, S.n, 6):  # scrubbing
        kid.pose(k + 1, armL=(70, -10 if (k // 6) % 2 else 10), armR=(70, 10 if (k // 6) % 2 else -10), head=(14, 0, 0))
    dad = Character("dad"); dad.face("blank", 1)
    stop = S.f(wt(5, "before"))
    dad.walk(1, stop, (11.5, 0.0, 0), (1.2, 1.0, 0), stride_frames=10)
    dad.at(stop + 5, rotz=-120 + 90)
    asked = S.f(wt(5, "asked"))
    dad.face("wow", asked - 4); dad.pose(asked - 4, head=(0, -10, 0), armL=(25, 25), armR=(25, 25))
    ten = S.f(wt(5, "ten"))
    dad.face("happy", ten); dad.pose(ten + 6, head=(-4, -10, 0), armL=(0, 4), armR=(10, 150))
    kid.pose(ten - 2, armL=(70, 0), armR=(70, 0), head=(6, 40, 0))
    cam = Camera(24)
    cam.at(1, (0.2, -11.5, 6.4), (-1.4, 2.4, 3.4)); cam.at(S.n, (-0.2, -10.0, 6.0), (-1.5, 2.6, 3.5))
    return dict(chars=[dad, kid], bg="#CFEAD9")

def s6(S):  # GOLF  +20
    living("day")
    dad = Character("dad", (-2.6, 5.6, 0)); dad.sit(1, 1.45); dad.face("happy", 1)
    kid = Character("kid", (0.9, 5.6, 0)); kid.sit(1, 1.45); kid.face("bored", 1)
    for k in range(1, S.n, 14):
        dad.pose(k, head=(-2, 4 * math.sin(k / 9), 0), armL=(-8, 6), armR=(25 + 10 * math.sin(k / 5), 12))
    boring = S.f(wt(6, "boring"))
    kid.pose(1, head=(0, 0, 0), armL=(-10, 5), armR=(-10, 5))
    kid.pose(boring, head=(6, 0, 10), torso=(0, 0, 4))
    kid.pose(S.n - 10, head=(16, 0, 26), torso=(4, 0, 10))
    kid.blink([12, 40])
    twenty = S.f(wt(6, "twenty"))
    dad.pose(twenty, armR=(30, 165), head=(-6, 0, 0))   # fist pump at the TV
    cam = Camera(32)
    cam.at(1, (-0.8, -7.4, 4.4), (-0.8, 5.5, 3.6)); cam.at(S.n, (-0.8, -4.9, 4.0), (-0.8, 5.5, 3.5))
    return dict(chars=[dad, kid], bg="#BFA6E0")

def s7(S):  # FRIDAY 100%
    living("day")
    dad = Character("dad", (-2.4, 0.2, 0)); dad.face("smile", 1)
    kid = Character("kid", (0.9, -0.4, 0)); kid.face("smile", 1)
    dad.idle(1, S.n); kid.idle(1, S.n)
    hund = S.f(wt(7, "hundred"))
    dad.face("happy", hund - 2); kid.face("happy", hund)
    dad.jump(hund - 2, 1.8, 16); kid.jump(hund + 2, 1.6, 14)
    dad.jump(hund + 18, 1.2, 14); kid.jump(hund + 20, 1.3, 14)
    dad.pose(S.n, armL=(0, 150), armR=(0, 150)); kid.pose(S.n, armL=(0, 150), armR=(0, 150))
    cam = Camera(40)
    cam.at(1, (4.6, 6.6, 7.6), (5.5, 9.65, 7.6), lens=40)
    cam.at(13, (4.9, 7.2, 7.6), (5.5, 9.65, 7.5), lens=40)
    cam.at(20, (2.4, -6.9, 2.4), (-0.8, 0, 4.4), lens=24)
    cam.at(S.n, (-3.4, -6.6, 2.2), (-0.8, 0, 4.8), lens=24)
    return dict(chars=[dad, kid], bg="#BFA6E0")

def s8(S):  # BATHROOM: but I never checked mine
    info = bathroom()
    my = info["mirror_y"]
    kid = Character("kid"); refl = Character("kid", name="kidR")
    stop = S.f(wt(8, "checked"))
    kid.walk(1, stop, (-4.5, -2.6, 0), (0, 3.6, 0), stride_frames=9)
    refl.walk(1, stop, mirror_pos((-4.5, -2.6, 0), my), mirror_pos((0, 3.6, 0), my), stride_frames=9)
    kid.at(stop + 6, rotz=180); refl.at(stop + 6, rotz=0)
    refl.face("blank", 1)
    cam = Camera(30)
    cam.at(1, (2.2, -9.0, 5.6), (0, 5.0, 4.0)); cam.at(S.n, (1.0, -4.6, 5.0), (0, 8.0, 4.0))
    return dict(chars=[kid, refl], bg="#EAF6FA")

def s9(S):  # MIRROR: every percent I gave him, I lost
    info = bathroom()
    my = info["mirror_y"]
    kid = Character("kid", (0, 3.6, 0), rotz=180); refl = Character("kid", mirror_pos((0, 3.6, 0), my), rotz=0, name="kidR")
    refl.face("blank", 1)
    refl.face("worried", S.f(wt(9, "every")) + 4)
    refl.face("sad", S.f(wt(9, "lost")))
    for c in (kid, refl):
        c.pose(1, head=(0, 0, 0)); c.pose(S.f(wt(9, "lost")) + 6, head=(14, 0, 0), armL=(0, 2), armR=(0, 2)); c.pose(S.n, head=(16, 0, 0))
    refl.blink([10])
    cam = Camera(32)
    cam.at(1, (2.9, -1.2, 5.9), (-0.3, 10.4, 4.3)); cam.at(S.n, (2.2, 0.4, 5.5), (-0.3, 10.4, 4.1))
    return dict(chars=[refl], bg="#EAF6FA")

def s10(S):  # DAD SEES IT TOO
    info = bathroom()
    kid = Character("kid", (0, 3.4, 0), rotz=180); kid.face("sad", 1)
    dad = Character("dad"); dad.face("blank", 1)
    looked = S.f(wt(10, "looked"))
    dad.walk(1, looked, (-11.5, -2.6, 0), (-6.2, -1.6, 0), stride_frames=10)
    dad.at(looked + 6, rotz=129)  # faces the kid
    kid.pose(looked, head=(6, 0, 0)); kid.pose(looked + 10, head=(6, -35, 0))
    see = S.f(wt(10, "see"))
    dad.face("worried", S.f(wt(10, "first")))
    dad.face("wow", see - 3)
    dad.pose(see - 3, head=(-4, 0, 0), armL=(10, 6), armR=(10, 6))
    dad.blink([S.f(wt(10, "time"))])
    cam = Camera(26)
    cam.at(1, (6.8, -10.8, 6.4), (-3.2, 0.9, 3.9), lens=24)
    cam.at(S.f(wt(10, "and")), (5.6, -9.6, 6.0), (-3.8, 0.4, 4.0), lens=26)
    cam.at(S.f(wt(10, "time")), (-3.0, 1.2, 5.0), (-6.2, -1.6, 4.55), lens=33)
    cam.at(S.n, (-3.5, 0.7, 4.95), (-6.2, -1.6, 4.6), lens=38)
    return dict(chars=[kid, dad], bg="#EAF6FA")

def s11(S):  # HE JUST SAT DOWN NEXT TO ME
    info = kid_room(night=True)
    kid = Character("kid", (-7.4, 0.5, 0)); kid.sit(1, 2.05); kid.face("sad", 1)
    kid.pose(1, head=(18, 0, 0), armL=(20, 4), armR=(20, 4), torso=(8, 0, 0))
    dad = Character("dad"); dad.face("soft", 1)
    sat = S.f(wt(11, "sat"))
    dad.walk(1, sat - 6, (7, -4.0, 0), (-4.6, -0.6, 0), stride_frames=11, arm=18, leg=24)
    dad.at(sat - 1, (-4.8, 0.5, 0), 0)
    dad.sit(sat + 6, 2.05)
    dad.pose(sat + 6, armL=(0, 4), armR=(0, 4), head=(6, -20, 0))
    dad.pose(sat + 20, armL=(-38, 64), armR=(0, 4), head=(8, -28, 0))   # arm around his back
    dad.pose(S.n, armL=(-40, 66), head=(10, -30, 0))
    kid.pose(sat + 24, head=(10, 0, 0), torso=(4, 0, 0))
    kid.pose(S.n - 6, head=(4, 18, -8), torso=(2, 0, -4))     # leans into dad
    kid.face("soft", sat + 30)
    cam = Camera(35)
    cam.at(1, (-3.0, -10.5, 4.6), (-5.6, 0.5, 3.4)); cam.at(S.n, (-4.6, -7.6, 4.2), (-6.0, 0.5, 3.3))
    return dict(chars=[kid, dad], bg="#3A4670", exposure=-0.55)

def s12(S):  # THE MAN WITH NO BATTERY
    street("fog")
    man = Character("stranger", (5.5, 12.2, 0), rotz=180); man.face("blank", 1)   # POV shot: we are the kid
    no = S.f(wt(12, "no"))
    man.pose(1, head=(0, 0, 0))
    # he turns to look straight at us (the camera): head first, then the body
    man.pose(no, head=(0, 0, 0)); man.pose(no + 20, head=(4, -70, 0))
    man.at(no + 14, rotz=180); man.at(no + 46, rotz=-20)
    man.pose(no + 46, head=(6, 0, 0)); man.pose(S.n, head=(8, 0, 0))
    cam = Camera(40)
    cam.at(1, (-0.6, -2.0, 3.7), (5.0, 12.2, 4.0), lens=34)
    cam.at(S.n, (0.4, 1.0, 3.8), (5.4, 12.2, 4.6), lens=44)
    return dict(chars=[man], bg="#C9D2DA", exposure=0.05, set_shadows=False)

SHOTS = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12]

if __name__ == "__main__":
    i = int(sys.argv[1]); only_still = len(sys.argv) > 2
    S = Shot(i); sc = reset()
    cfg = SHOTS[i](S)
    out = os.path.join(HERE, "frames", f"S{i:02d}"); os.makedirs(out, exist_ok=True)
    setup_render(sc, 1, S.n, out, bg=cfg.get("bg", "#9ED8FF"), exposure=cfg.get("exposure", 0.0))
    print("shadow-culled", cull_camera_shadows(sc, cfg["chars"]))
    n_obj = len(bpy.data.objects); merge_static(cfg["chars"], max_caster=7.5 if cfg.get("set_shadows", True) else 0)
    print("objects", n_obj, "->", len(bpy.data.objects))
    if only_still:
        f = int(sys.argv[2]); sc.frame_set(f); sc.render.filepath = os.path.join(HERE, "stills", f"S{i:02d}_{f:03d}.jpg")
        os.makedirs(os.path.dirname(sc.render.filepath), exist_ok=True); bpy.ops.render.render(write_still=True)
    else:
        export_anchors(sc, cfg["chars"], os.path.join(out, "anchors.json"))
        bpy.ops.render.render(animation=True)
        print("DONE", i, S.n)
