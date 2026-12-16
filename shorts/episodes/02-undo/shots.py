"""Episode 2 'The Kid Who Could Undo One Thing A Day' - storyboard as code.
usage: python3.11 shots.py <shot> [frame]"""
import sys, os, json, math
sys.path.insert(0, os.environ.get("BLOCKY_KIT", "/home/claude/kit"))
import bpy
from kit import *
from sets import *

HERE = os.path.dirname(os.path.abspath(__file__))
WORDS = json.load(open(os.path.join(HERE, "voice.wav.words.json")))
LINES = json.load(open(os.path.join(HERE, "voice.wav.json")))
B = [0, 1.60, 3.18, 5.81, 8.08, 10.80, 13.90, 16.28, 17.74, 19.76, 23.57, 25.57, 28.63, 31.50]

def wt(line, word, nth=0):
    ws = [w for w in WORDS if w[3] == line and w[2].lower() == word.lower()]
    return max(ws[min(nth, len(ws) - 1)][0], LINES[line]["start"])

class Shot:
    def __init__(self, i): self.i = i; self.t0 = B[i]; self.n = round((B[i + 1] - B[i]) * FPS)
    def f(self, t): return max(1, min(self.n, round((t - self.t0) * FPS) + 1))

def cut(cam, frame, pos, look, lens=None):
    """Hard cut inside a shot: hold previous key, jump at `frame`."""
    for o in (cam.cam, cam.target):
        if o.animation_data and o.animation_data.action:
            for fc in o.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    if kp.co.x < frame: last = kp
                last.interpolation = "CONSTANT"
    cam.at(frame, pos, look, lens)

def audience(laugh=None, skip=(), keep_anim=()):
    """Seated audience facing the stage (+Y). laugh=(f0, f1) makes the extras laugh."""
    spots = {"kid": (-3, 1.0), "dad": (0, 1.0), "mom": (3, 1.0), "oldman": (-9, -3.5), "teen": (-6, -3.5),
             "jogger": (3, -3.5), "worker": (6, -8.0), "lady": (-3, -8.0), "n_teen2": (9, -3.5)}
    cs = {}
    for who, (x, y) in spots.items():
        if who in skip: continue
        cw = "teen" if who == "n_teen2" else who
        c = Character(cw, (x, y - 0.2, 0), rotz=180, name=who)
        animated = laugh is not None or who in keep_anim
        c.sit(1, 1.4, static=not animated)
        cs[who] = c
        if laugh and who not in ("kid", "dad", "mom"):
            c.face("happy", laugh[0])
            for k, f in enumerate(range(laugh[0], laugh[1], 5)):
                c.pose(f, torso=(-6 if k % 2 else 4, 0, 0), head=(-10 if k % 2 else 0, 0, 0), armR=(40, 10) if k % 3 == 0 else (10, 4))
    return cs

# ------------------------------------------------------------------ shots
def s0(S):  # SPILLED JUICE? UNDO.
    kitchen()
    kid = Character("kid", (-6, 0.6, 0)); kid.face("smile", 1)
    g = empty("glass", (-5.0, -1.4, 2.75))
    part("glass", (0.7, 0.7, 1.0), (0, 0, 0.5), "#CFEFFF", g, bevel=0.08)
    part("juice", (0.6, 0.6, 0.75), (0, 0, 0.42), "#FFA51E", g, bevel=0.06)
    pud = part("puddle", (2.6, 1.8, 0.06), (-4.6, -2.1, 2.78), "#FFA51E", bevel=0.03)
    undo = S.f(wt(0, "undo")); back = undo + 9
    # forward: arm swipe knocks the glass, it tips, juice spreads
    kid.pose(1, armR=(10, 5)); kid.pose(5, armR=(70, 25)); kid.pose(9, armR=(40, 10))
    key(g, "rotation_euler", 1, (0, 0, 0)); key(g, "rotation_euler", 6, (0, 0, 0)); key(g, "rotation_euler", 12, (math.radians(95), 0, 0))
    key(pud, "scale", 1, (0.02, 0.02, 1)); key(pud, "scale", 9, (0.05, 0.05, 1)); key(pud, "scale", 20, (1, 1, 1))
    kid.face("wow", 8); kid.pose(10, head=(8, 10, 0), armL=(30, 20))
    # hold, then REWIND (exact reverse) on "Undo"
    key(g, "rotation_euler", undo, (math.radians(95), 0, 0)); key(pud, "scale", undo, (1, 1, 1)); kid.pose(undo, armR=(40, 10), head=(8, 10, 0))
    key(g, "rotation_euler", back, (0, 0, 0)); key(pud, "scale", back, (0.02, 0.02, 1)); kid.pose(back, armR=(10, 5), armL=(0, 3), head=(0, 0, 0))
    kid.face("big", back + 1); kid.pose(back + 6, armR=(20, 150))
    cam = Camera(32)
    cam.at(1, (-2.6, -9.2, 4.6), (-5.4, -0.8, 3.1)); cam.at(S.n, (-3.2, -7.6, 4.3), (-5.4, -0.8, 3.2))
    return dict(chars=[kid], bg="#CFEAD9", meta=dict(rewind=(undo, back)))

def s1(S):  # FAILED A QUIZ? UNDO.
    classroom()
    kid = Character("kid", (0, -1.0, 0), rotz=180); kid.sit(1, 1.7); kid.face("sad", 1)
    t = Character("lady", (-6.0, 6.8, 0)); t.face("smile", 1); t.idle(1, S.n)
    pf = plane_tex("quizF", 1.9, 2.45, os.path.join(TEX, "quiz_F.png"), (0, -1.35, 0.15), parent=kid.torso)
    pa = plane_tex("quizA", 1.9, 2.45, os.path.join(TEX, "quiz_A.png"), (0, -1.35, 0.15), parent=kid.torso)
    undo = S.f(wt(1, "undo")); back = undo + 7
    for o, show in ((pf, 1), (pa, 0)):
        o.hide_render = not show; key(o, "hide_render", 1, interp="CONSTANT")
        o.hide_render = bool(show); key(o, "hide_render", back, interp="CONSTANT")
    kid.pose(1, armL=(70, 4), armR=(70, 4), head=(10, 0, 0))
    kid.pose(back, armL=(70, 4), armR=(70, 4), head=(-4, 0, 0))
    kid.face("happy", back); kid.pose(back + 8, armL=(110, 10), armR=(110, 10), head=(-8, 0, 0))
    cam = Camera(30)
    cam.at(1, (-1.4, 3.8, 5.0), (0, -1.0, 3.4)); cam.at(S.n, (-1.1, 3.1, 4.8), (0, -1.0, 3.5))
    return dict(chars=[kid, t], bg="#F3E6C8", meta=dict(rewind=(undo, back)))

def s2(S):  # I CAN UNDO ONE THING EVERY DAY. JUST ONE.
    kid_room(False)
    kid = Character("kid", (-1.0, 1.0, 0)); kid.face("smile", 1)
    one = S.f(wt(2, "just")); kid.idle(1, one - 4)
    kid.pose(one, armR=(165, 8), head=(-4, 0, 0)); kid.pose(S.n, armR=(168, 8), head=(-4, 0, 0))
    kid.face("determined", one)
    cam = Camera(34)
    cam.at(1, (-0.6, -9.5, 4.6), (-1.0, 1.0, 3.4)); cam.at(S.n, (-0.9, -6.0, 4.0), (-1.0, 1.0, 3.6))
    return dict(chars=[kid], bg="#BFDDF7")

def s3(S):  # SO I STARTED SAVING IT. JUST IN CASE.
    street("day")
    kid = Character("kid"); kid.face("smile", 1)
    trip = S.f(wt(3, "saving"))
    kid.walk(1, trip, (-7, -1.0, 0), (0.5, -1.0, 0), stride_frames=8)
    key(kid.root, "rotation_euler", trip, (0, 0, math.radians(90)))
    key(kid.root, "rotation_euler", trip + 6, (math.radians(80), 0, math.radians(90)))   # faceplant
    kid.face("wow", trip); kid.pose(trip + 6, armL=(150, 10), armR=(150, 10))
    up = S.f(wt(3, "just"))
    key(kid.root, "rotation_euler", up - 6, (math.radians(80), 0, math.radians(90)))
    key(kid.root, "rotation_euler", up + 4, (0, 0, math.radians(30)))
    kid.pose(up + 4, armL=(0, 4), armR=(0, 4), legL=0, legR=0)
    kid.face("determined", up + 4)
    for k in range(3): kid.pose(up + 6 + k * 5, head=(0, 25 if k % 2 else -25, 0))   # shakes head: no
    kid.pose(S.n, head=(0, 0, 0))
    cam = Camera(30)
    cam.at(1, (-5.5, -9.5, 3.6), (-4.5, -1.0, 2.6)); cam.at(trip, (-0.8, -8.8, 3.2), (0.8, -1.0, 2.2)); cam.at(S.n, (0.2, -8.2, 3.4), (1.2, -1.0, 2.6))
    return dict(chars=[kid], bg="#9ED8FF", set_shadows=False)

def s4(S):  # FOR 364 DAYS, NOTHING HAPPENED.
    kid_room(False)
    kid = Character("kid", (6.5, 4.0, 0), rotz=180); kid.sit(1, 1.75); kid.face("bored", 1)
    for k, f in enumerate(range(1, S.n, 7)):
        kid.pose(f, head=(14 if k % 2 else 4, (k * 23) % 40 - 20, 0), armL=(60, 4), armR=(55 + (k % 3) * 10, 4))
    cam = Camera(30)
    cam.at(1, (0.5, -5.5, 6.0), (6.2, 4.6, 3.4)); cam.at(S.n, (1.6, -3.8, 5.6), (6.3, 4.8, 3.4))
    return dict(chars=[kid], bg="#BFDDF7")

def s5(S):  # MIA FROZE ON STAGE
    stage_hall()
    mic_stand(0.55, 8.5, 2.4, h=2.3)
    mia = Character("mia", (0, 9.6, 2.4)); mia.face("smile", 1)
    froze = S.f(wt(5, "froze"))
    mia.pose(1, armL=(20, 6), armR=(20, 6)); mia.face("wow", froze); mia.face("worried", froze + 20)
    for f in range(froze, S.n, 3): mia.pose(f, head=(2, (1 if (f // 3) % 2 else -1) * 2.5, 0), armL=(10, 4), armR=(10, 4))
    audience()
    cam = Camera(30)
    cam.at(1, (1.5, -7.5, 7.4), (0, 9.6, 4.6), lens=30); cam.at(S.n, (1.4, 3.2, 5.6), (0, 9.6, 4.4), lens=38)
    return dict(chars=[mia], bg="#1E1030", exposure=-0.15)

def s6(S):  # EVERYONE LAUGHED. SHE RAN OFF CRYING.
    stage_hall()
    mic_stand(0.55, 8.5, 2.4, h=2.3)
    mia = Character("mia", (0, 9.6, 2.4)); mia.face("worried", 1)
    cs = audience(laugh=(1, S.n), keep_anim=("kid", "dad", "mom"))
    for nm in ("kid", "dad", "mom"): cs[nm].face("worried", 1)
    ran = S.f(wt(6, "ran"))
    mia.face("sad", ran - 6)
    mia.walk(ran - 4, ran + 30, (0, 9.6, 2.4), (-14, 9.9, 2.4), stride_frames=6, arm=40, leg=40, bounce=0.2)
    cam = Camera(26)
    cam.at(1, (1.5, 13.5, 6.5), (0, -1.5, 2.4), lens=24)          # from behind Mia: the laughing crowd
    cam.at(ran - 6, (2.2, 12.5, 6.2), (0, -1.0, 2.6), lens=24)
    cut(cam, ran - 2, (5.5, 1.5, 4.8), (-3, 9.8, 4.0), lens=28)   # cut: she runs off
    cam.at(S.n, (3.5, 2.5, 4.8), (-10, 9.9, 4.0), lens=28)
    return dict(chars=[mia, cs["kid"]], bg="#1E1030", exposure=-0.15, meta=dict(ran=ran))

def s7(S):  # SO I USED IT.
    stage_hall()
    cs = audience(skip=(), keep_anim=("kid",))
    kid = cs["kid"]; kid.face("determined", 1)
    kid.pose(1, head=(0, 0, 0)); kid.pose(S.f(wt(7, "used")), head=(-6, 0, 0), armR=(40, 20))
    cam = Camera(32)
    cam.at(1, (-2.5, 6.0, 4.0), (-3, 0.8, 3.5)); cam.at(S.n, (-2.6, 5.0, 3.9), (-3, 0.8, 3.6))
    return dict(chars=[kid], bg="#1E1030", exposure=-0.15)

def s8(S):  # (rewind) SAME STAGE. SAME SONG.
    stage_hall()
    mic_stand(0.55, 8.5, 2.4, h=2.3)
    mia = Character("mia"); mia.face("sad", 1)
    rw = 14
    mia.walk(1, rw, (-14, 9.9, 2.4), (0, 9.6, 2.4), stride_frames=4, arm=40, leg=40, face_dir=False)  # runs BACKWARD
    mia.at(1, rotz=-90); mia.at(rw, rotz=-90); mia.at(rw + 4, rotz=0)
    mia.face("worried", rw + 2)
    mia.pose(rw + 6, armL=(20, 6), armR=(20, 6))
    audience()
    cam = Camera(24)
    cam.at(1, (-1.0, -2.5, 8.8), (-6, 9.8, 3.8)); cam.at(rw, (0.6, -2.0, 8.6), (0, 9.6, 3.9)); cam.at(S.n, (1.0, 0.5, 8.0), (0, 9.6, 4.0), lens=30)
    return dict(chars=[mia], bg="#1E1030", exposure=-0.15, meta=dict(rewind=(1, rw)))

def s9(S):  # I WAS IN THE FRONT ROW, SINGING ALONG
    stage_hall()
    mic_stand(0.55, 8.5, 2.4, h=2.3)
    mia = Character("mia", (0, 9.6, 2.4)); mia.face("worried", 1)
    cs = audience(skip=("kid",))
    kid = Character("kid", (-3, 0.8, 0), rotz=180); kid.sit(1, 1.4); kid.face("determined", 1)
    stand = S.f(wt(8, "front"))
    kid.pose(stand, legL=0, legR=0); key(kid.root, "location", stand - 6, Vector(kid.root.location)); key(kid.root, "location", stand, Vector((-3, 0.8, 0)))
    sing = S.f(wt(8, "singing"))
    for k, f in enumerate(range(sing, S.n, 6)):
        kid.face("big" if k % 2 == 0 else "happy", f)
        kid.pose(f, armL=(20, 70 + (k % 2) * 15), armR=(20, 70 + ((k + 1) % 2) * 15), head=(-8, 0, (k % 2) * 6 - 3))
    knew = S.f(wt(8, "voice"))
    mia.pose(1, head=(6, -10, 0)); mia.pose(sing, head=(10, -18, 0))
    mia.face("soft", knew - 6)
    for k, f in enumerate(range(knew, S.n, 6)):
        mia.face("big" if k % 2 == 0 else "smile", f)
    cam = Camera(32)
    cam.at(1, (-2.2, 6.2, 4.3), (-3, 0.8, 3.8), lens=32)
    cam.at(sing + 6, (-2.4, 5.6, 4.5), (-3, 0.8, 4.0), lens=32)
    cut(cam, sing + 18, (-4.8, -4.0, 5.4), (-0.5, 9.6, 4.6), lens=36)    # over his shoulder to Mia
    cam.at(S.n, (-4.2, -2.2, 5.2), (-0.3, 9.6, 4.6), lens=40)
    return dict(chars=[mia, kid], bg="#1E1030", exposure=-0.15)

def s10(S):  # SHE DIDN'T FREEZE. SHE WON.
    stage_hall()
    mic_stand(0.55, 8.5, 2.4, h=2.3)
    mia = Character("mia", (-1.3, 9.4, 2.4)); mia.face("big", 1)
    won = S.f(wt(9, "won"))
    for k, f in enumerate(range(1, won, 6)):
        mia.face("big" if k % 2 == 0 else "happy", f); mia.pose(f, armL=(20, 40 + (k % 2) * 20), armR=(20, 40 + ((k + 1) % 2) * 20))
    tr = trophy(mia.torso, (0, -1.45, -1.7))
    tr.scale = (0, 0, 0); key(tr, "scale", won - 1)
    tr.scale = (1.25, 1.25, 1.25); key(tr, "scale", won + 4)
    mia.face("happy", won); mia.pose(won, armL=(70, 4), armR=(70, 4)); mia.jump(won + 6, 1.2, 14)
    mia.pose(won + 6 + 14, armL=(70, 4), armR=(70, 4))
    audience()
    cam = Camera(28)
    cam.at(1, (-0.6, 3.2, 3.6), (-1.3, 9.4, 4.6)); cam.at(S.n, (-1.0, 4.4, 3.4), (-1.3, 9.4, 5.0))
    return dict(chars=[mia], bg="#1E1030", exposure=-0.1, meta=dict(won=won))

def s11(S):  # THAT NIGHT, SHE WHISPERED...
    kid_room(night=True, with_door=True)
    kid = Character("kid", (-7.4, 0.5, 0), rotz=75); kid.sit(1, 2.05); kid.face("soft", 1)
    kid.pose(1, head=(6, 0, 0), armL=(20, 4), armR=(20, 4))
    mia = Character("mia"); mia.face("soft", 1)
    mia.walk(1, 34, (13, -3.5, 0), (2.0, -2.0, 0), stride_frames=8)
    mia.at(38, rotz=-105)
    th = S.f(wt(10, "thanks"))
    mia.pose(th, head=(4, 0, 8)); mia.pose(th + 30, head=(4, 0, -4))
    cam = Camera(34)
    cam.at(1, (-10.4, 2.8, 5.2), (2.0, -2.0, 2.9), lens=42); cam.at(S.n, (-9.8, 2.4, 5.0), (2.0, -2.0, 3.0), lens=46)
    return dict(chars=[kid, mia], bg="#3A4670", exposure=-0.55)

def s12(S):  # I NEVER TOLD HER I HAD ONE.
    kid_room(night=True, with_door=True)
    kid = Character("kid", (-7.4, 0.5, 0), rotz=75); kid.sit(1, 2.05); kid.face("wow", 1)
    kid.pose(1, head=(2, 0, 0), armL=(20, 4), armR=(20, 4))
    mia = Character("mia", (2.0, -2.0, 0), rotz=-105); mia.face("soft", 1)
    told = S.f(wt(11, "had"))
    mia.face("blank", told - 4); mia.face("smile", told + 10)
    cam = Camera(32)
    cam.at(1, (-3.4, -0.6, 4.0), (-7.4, 0.5, 3.6)); cam.at(told - 6, (-3.8, -0.4, 3.9), (-7.4, 0.5, 3.6))
    cut(cam, told - 4, (-1.6, -1.0, 3.3), (2.0, -2.0, 3.0), lens=32)
    cam.at(S.n, (-1.0, -1.15, 3.2), (2.0, -2.0, 3.05), lens=36)
    return dict(chars=[kid, mia], bg="#3A4670", exposure=-0.5, meta=dict(reveal=told))

SHOTS = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12]

if __name__ == "__main__":
    i = int(sys.argv[1]); only_still = len(sys.argv) > 2
    S = Shot(i); sc = reset()
    cfg = SHOTS[i](S)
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
