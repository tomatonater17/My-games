"""Blocky story kit for Blender (bpy 4.2, Workbench engine).

Reusable across videos:
  - palette + materials (sRGB hex -> exact on-screen colour)
  - part(): bevelled block, the one primitive everything is built from
  - Character: classic R6-style rig (head, torso, 2 arms, 2 legs) with pivots,
    swappable face textures, accessories, and animation helpers
    (pose, walk, wave, point, sit, jump, look, face)
  - props: furniture, buildings, street kit
  - Camera: keyframed position + aim target + lens
  - render setup + per-frame 2D anchor export for the overlay layer
"""
import bpy, math, json, os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

KIT = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(KIT, "tex")
FPS = 30

# ------------------------------------------------------------------ basics
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    return sc

def srgb2lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def hexcol(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))

_mats = {}
def mat(h, tex=None, uniq=None):
    key = (h, tex, uniq)
    if key in _mats: return _mats[key]
    m = bpy.data.materials.new(f"m_{h}_{os.path.basename(tex) if tex else ''}")
    lin = tuple(srgb2lin(c) for c in hexcol(h))
    m.diffuse_color = (*lin, 1)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*lin, 1)
    bsdf.inputs["Roughness"].default_value = 0.6
    if tex:
        img = bpy.data.images.load(tex, check_existing=True)
        n = m.node_tree.nodes.new("ShaderNodeTexImage"); n.image = img; n.interpolation = "Closest" if ("tiles" in tex or "planks" in tex) else "Cubic"
        m.node_tree.links.new(n.outputs["Color"], bsdf.inputs["Base Color"])
        m.node_tree.nodes.active = n
    _mats[key] = m
    return m

SHADE = dict(top=1.0, front=0.9, back=0.84, side=0.76, bottom=0.55)
def shaded(o, h):
    """Bake Roblox-style face shading: one material slot per face orientation (local normals)."""
    o["base_col"] = h
    o.data.materials.clear()
    names = ["top", "front", "back", "side", "bottom"]
    for nm in names:
        c = hexcol(h); f = SHADE[nm]
        o.data.materials.append(mat("#%02X%02X%02X" % tuple(int(min(255, v * 255 * f)) for v in c)))
    for poly in o.data.polygons:
        n = poly.normal
        if n.z > 0.5: poly.material_index = 0
        elif n.z < -0.5: poly.material_index = 4
        elif abs(n.x) > abs(n.y): poly.material_index = 3
        elif n.y < 0: poly.material_index = 1
        else: poly.material_index = 2

def part(name, size, loc=(0, 0, 0), col="#CCCCCC", parent=None, bevel=0.06, rot=(0, 0, 0), origin=(0, 0, 0)):
    """Bevelled block. size=(x,y,z). origin = local offset of the pivot from the block centre
    (e.g. (0,0,size_z/2) puts the pivot on the top face, used for limbs)."""
    sx, sy, sz = size
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object; o.name = name
    for v in o.data.vertices:
        v.co.x = v.co.x * sx - origin[0]; v.co.y = v.co.y * sy - origin[1]; v.co.z = v.co.z * sz - origin[2]
    o.location = loc; o.rotation_euler = rot
    if isinstance(col, str): shaded(o, col)
    else: o.data.materials.append(col)
    if bevel:
        b = o.modifiers.new("bev", "BEVEL"); b.width = min(bevel, min(size) * 0.3); b.segments = 2; b.limit_method = "NONE"
    if parent: o.parent = parent
    return o

def cyl(name, r, h, loc=(0, 0, 0), col="#CCCCCC", parent=None, verts=16, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=verts, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; shaded(o, col)
    for p in o.data.polygons: p.use_smooth = False
    if parent: o.parent = parent
    return o

def tiled(name, w, d, tex, rep, loc=(0, 0, 0.01), rot=(0, 0, 0), parent=None):
    """Flat plane with a repeating texture (floors, tiled walls)."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = (w, d, 1)
    uv = o.data.uv_layers.active.data
    for l in uv: l.uv = (l.uv[0] * rep[0], l.uv[1] * rep[1])
    o.data.materials.append(mat("#FFFFFF", tex, uniq=name))
    o.display.show_shadows = False
    if parent: o.parent = parent
    return o

def floor_lines(w, d, base, line, step, axis="x", cx=0.0, cy=0.0, z=0.0, width=0.08):
    """Plank seams / grout lines as thin parts (no textures: robust at any camera angle)."""
    if axis in ("x", "both"):
        y = cy - d / 2 + step
        while y < cy + d / 2 - 0.01:
            part("seam", (w, width, 0.02), (cx, y, z + 0.01), line, bevel=0); y += step
    if axis in ("y", "both"):
        x = cx - w / 2 + step
        while x < cx + w / 2 - 0.01:
            part("seam", (width, d, 0.02), (x, cy, z + 0.01), line, bevel=0); x += step

def checker_floor(w, d, a, b, step=2.0, cx=0.0, cy=0.0):
    part("chk_base", (w, d, 0.02), (cx, cy, 0.005), a, bevel=0)
    nx, ny = int(w // step), int(d // step)
    for i in range(nx):
        for j in range(ny):
            if (i + j) % 2: part("chk", (step, step, 0.03), (cx - w / 2 + (i + 0.5) * step, cy - d / 2 + (j + 0.5) * step, 0.01), b, bevel=0)

def wall_tiles(x0, x1, y, z0, z1, base, line, step=0.8):
    """Tiled wall section (front face at y) built from parts."""
    part("wt_base", (x1 - x0, 0.06, z1 - z0), ((x0 + x1) / 2, y - 0.03, (z0 + z1) / 2), base, bevel=0)
    z = z0 + step
    while z < z1 - 0.01:
        part("wt_l", (x1 - x0, 0.03, 0.06), ((x0 + x1) / 2, y - 0.07, z), line, bevel=0); z += step
    x = x0 + step
    while x < x1 - 0.01:
        part("wt_l", (0.06, 0.03, z1 - z0), (x, y - 0.07, (z0 + z1) / 2), line, bevel=0); x += step
    part("wt_cap", (x1 - x0, 0.2, 0.2), ((x0 + x1) / 2, y - 0.1, z1), line, bevel=0.03)

def plane_tex(name, w, h, tex, loc, rot=(math.pi / 2, 0, 0), parent=None, col="#FFFFFF"):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = (w, h, 1)
    o.data.materials.append(mat(col, tex))
    o.display.show_shadows = False
    if parent: o.parent = parent
    return o

def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o)
    o.location = loc
    if parent: o.parent = parent
    return o

def key(obj, path, frame, value=None, interp="BEZIER"):
    if value is not None: setattr(obj, path, value)
    obj.keyframe_insert(data_path=path, frame=frame)
    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            if fc.data_path == path:
                for kp in fc.keyframe_points:
                    if kp.co.x == frame: kp.interpolation = interp

# ------------------------------------------------------------------ characters
SKIN = "#F5CD30"
CAST = {
    # protagonist: red hoodie-tee, blue jeans, brown spiky hair, white sneakers
    "kid":     dict(shirt="#E8473C", pants="#2F5FB8", hair="#4A2E1B", shoes="#F2F2F2", style="spiky", scale=0.82),
    # dad: blue shirt + red tie, grey slacks, dark short hair, glasses-free
    "dad":     dict(shirt="#3E7BD6", pants="#4B4F58", hair="#2B2118", shoes="#2A2A2A", style="short", tie="#C8312B", scale=1.0),
    "jogger":  dict(shirt="#2FCB6E", pants="#1F2A44", hair="#E3C27A", shoes="#FF5A36", style="ponytail", scale=0.95),
    "worker":  dict(shirt="#9AA3AF", pants="#2D3440", hair="#5A4636", shoes="#2A2A2A", style="short", tie="#2D3440", scale=1.0),
    "lady":    dict(shirt="#B04FD1", pants="#3A3F4A", hair="#2B2118", shoes="#2A2A2A", style="bun", scale=0.95),
    "oldman":  dict(shirt="#C9A46B", pants="#5B4A3A", hair="#DADADA", shoes="#3A2A1A", style="bald", scale=0.95),
    "teen":    dict(shirt="#25B5B0", pants="#45311F", hair="#B33A2B", shoes="#F2F2F2", style="cap", cap="#C8312B", scale=0.9),
    "mia":     dict(shirt="#FF6FB0", pants="#7A4FD1", hair="#4A2E1B", shoes="#FFFFFF", style="pigtails", scale=0.66),
    "mom":     dict(shirt="#2FB39A", pants="#3A3F4A", hair="#7A3B1E", shoes="#2A2A2A", style="bun", scale=0.97),
    "stranger": dict(shirt="#1E1F24", pants="#16171B", hair="#111111", shoes="#111111", style="hat", coat=True, scale=1.12),
}
FACE_NAMES = ["smile", "happy", "big", "tired", "sad", "wow", "bored", "determined", "blink", "worried", "soft", "blank"]

CHAR_NAMES = set()
class Character:
    """R6 rig. Faces -Y by default. 1 unit = 1 stud. Feet at root origin."""
    def __init__(self, who, loc=(0, 0, 0), rotz=0.0, name=None):
        p = CAST[who]; self.who = who; self.p = p
        n = name or who; self.name = n; CHAR_NAMES.add(n)
        s = p["scale"]
        self.root = empty(f"{n}_root", loc); self.root.rotation_euler = (0, 0, math.radians(rotz)); self.root.scale = (s, s, s)
        self.hip = empty(f"{n}_hip", (0, 0, 2.0), self.root)
        self.torso = part(f"{n}_torso", (2.0, 1.0, 2.0), (0, 0, 1.0), p["shirt"], self.hip, bevel=0.08)
        if p.get("coat"):
            part(f"{n}_coat", (2.15, 1.12, 3.1), (0, 0, 0.45), "#23252B", self.torso, bevel=0.06)
            part(f"{n}_collar", (2.2, 1.26, 0.35), (0, 0, 0.95), "#2C2F36", self.torso, bevel=0.05)
        if p.get("tie"):
            part(f"{n}_tie", (0.32, 0.06, 1.3), (0, -0.52, 0.25), p["tie"], self.torso, bevel=0.03)
            part(f"{n}_collar", (1.0, 0.08, 0.22), (0, -0.52, 0.92), "#FFFFFF", self.torso, bevel=0.03)
        if p["style"] == "ponytail":
            part(f"{n}_stripe", (2.02, 1.02, 0.25), (0, 0, 0.3), "#FFFFFF", self.torso, bevel=0.02)
        # legs: pivot at hip joint
        self.leg_l = part(f"{n}_legL", (0.98, 1.0, 2.0), (-0.5, 0, 0), p["pants"], self.hip, origin=(0, 0, 1.0))
        self.leg_r = part(f"{n}_legR", (0.98, 1.0, 2.0), (0.5, 0, 0), p["pants"], self.hip, origin=(0, 0, 1.0))
        for lg in (self.leg_l, self.leg_r):
            part(f"{lg.name}_shoe", (1.04, 1.1, 0.38), (0, -0.03, -1.82), p["shoes"], lg, bevel=0.06)
        # arms: pivot at shoulder
        self.arm_l = part(f"{n}_armL", (0.98, 1.0, 2.0), (-1.5, 0, 0.9), p["shirt"] if not p.get("coat") else "#23252B", self.torso, origin=(0, 0, 0.9))
        self.arm_r = part(f"{n}_armR", (0.98, 1.0, 2.0), (1.5, 0, 0.9), p["shirt"] if not p.get("coat") else "#23252B", self.torso, origin=(0, 0, 0.9))
        for a in (self.arm_l, self.arm_r):
            part(f"{a.name}_hand", (1.05, 1.07, 0.62), (0, 0, -1.6), SKIN, a, bevel=0.06)
        # head: pivot at neck
        self.neck = empty(f"{n}_neck", (0, 0, 1.0), self.torso)
        self.head = part(f"{n}_head", (1.3, 1.2, 1.25), (0, 0, 0.0), SKIN, self.neck, origin=(0, 0, -0.66), bevel=0.14)
        self.faces = {}
        for f in FACE_NAMES:
            fp = plane_tex(f"{n}_face_{f}", 1.08, 1.04, os.path.join(TEX, f"face_{f}.png"),
                           (0, -0.605, 0.66), parent=self.head)
            fp.hide_render = (f != "smile"); fp.hide_viewport = fp.hide_render
            self.faces[f] = fp
        self._hair(p, n)
        self.current_face = "smile"

    def _hair(self, p, n):
        st, hc, h = p["style"], p["hair"], self.head
        if st == "short":
            part(f"{n}_hair", (1.42, 1.32, 0.42), (0, 0.04, 1.34), hc, h, bevel=0.1)
            part(f"{n}_hairback", (1.42, 0.3, 0.9), (0, 0.58, 1.0), hc, h, bevel=0.08)
        elif st == "spiky":
            part(f"{n}_hair", (1.42, 1.32, 0.38), (0, 0.04, 1.32), hc, h, bevel=0.08)
            for i, x in enumerate((-0.48, -0.16, 0.16, 0.48)):
                part(f"{n}_spike{i}", (0.34, 0.5, 0.5), (x, 0.0 + (i % 2) * 0.15, 1.6), hc, h, bevel=0.05,
                     rot=(0.2 * (1 if i % 2 else -1), 0.25 * (x / 0.48), 0.6))
            part(f"{n}_fringe", (1.36, 0.2, 0.3), (0, -0.58, 1.18), hc, h, bevel=0.05)
        elif st == "bun":
            part(f"{n}_hair", (1.42, 1.32, 0.4), (0, 0.04, 1.33), hc, h, bevel=0.1)
            part(f"{n}_bun", (0.6, 0.6, 0.5), (0, 0.3, 1.7), hc, h, bevel=0.12)
            part(f"{n}_hairback", (1.42, 0.3, 1.0), (0, 0.6, 0.95), hc, h, bevel=0.08)
        elif st == "ponytail":
            part(f"{n}_hair", (1.42, 1.32, 0.4), (0, 0.04, 1.33), hc, h, bevel=0.1)
            part(f"{n}_tail", (0.45, 0.45, 1.0), (0, 0.85, 0.95), hc, h, bevel=0.1, rot=(-0.4, 0, 0))
            part(f"{n}_band", (1.45, 1.35, 0.14), (0, 0.04, 1.18), "#FF5A36", h, bevel=0.03)
        elif st == "cap":
            part(f"{n}_cap", (1.45, 1.35, 0.45), (0, 0.03, 1.36), p["cap"], h, bevel=0.08)
            part(f"{n}_brim", (1.45, 0.75, 0.1), (0, -0.85, 1.18), p["cap"], h, bevel=0.03)
        elif st == "hat":
            part(f"{n}_hatbrim", (2.2, 2.0, 0.12), (0, 0, 1.36), "#0E0F12", h, bevel=0.03)
            part(f"{n}_hattop", (1.42, 1.3, 0.75), (0, 0, 1.75), "#0E0F12", h, bevel=0.06)
            part(f"{n}_hatband", (1.46, 1.34, 0.16), (0, 0, 1.47), "#5A1A1A", h, bevel=0.02)
        elif st == "pigtails":
            part(f"{n}_hair", (1.42, 1.32, 0.4), (0, 0.04, 1.33), hc, h, bevel=0.1)
            part(f"{n}_hairback", (1.42, 0.3, 0.9), (0, 0.6, 1.0), hc, h, bevel=0.08)
            for sx in (-1, 1):
                part(f"{n}_tail", (0.42, 0.42, 1.0), (sx * 0.88, 0.15, 0.85), hc, h, bevel=0.12, rot=(0, sx * 0.35, 0))
                part(f"{n}_bow", (0.45, 0.25, 0.3), (sx * 0.8, 0.1, 1.35), "#FF3B8A", h, bevel=0.06)
        elif st == "bald":
            part(f"{n}_sides", (1.4, 1.0, 0.4), (0, 0.15, 0.9), hc, h, bevel=0.08)

    # ------------- animation helpers (angles in degrees)
    def face(self, f, frame):
        """Switch expression at frame (instant)."""
        for k, fp in self.faces.items():
            fp.hide_render = (k != f); key(fp, "hide_render", frame, interp="CONSTANT")
        if f != "blink": self.current_face = f

    def blink(self, frames, face_at=None):
        """face_at: callable(frame)->expression active then (defaults to the last set face)."""
        for fr in frames:
            cur = face_at(fr) if face_at else self.current_face
            self.face("blink", fr); self.face(cur, fr + 3)

    def pose(self, frame, armL=None, armR=None, legL=None, legR=None, head=None, torso=None, interp="BEZIER"):
        """armX=(forward_swing, sideways_raise) ; head=(pitch, yaw, roll) ; torso=(lean_fwd, twist, side)"""
        r = math.radians
        # +X arm is "R" (screen-right when facing camera). forward swing = toward -Y.
        if armL is not None: key(self.arm_l, "rotation_euler", frame, (-r(armL[0]), r(armL[1]), 0), interp)
        if armR is not None: key(self.arm_r, "rotation_euler", frame, (-r(armR[0]), -r(armR[1]), 0), interp)
        if legL is not None: key(self.leg_l, "rotation_euler", frame, (-r(legL), 0, 0), interp)
        if legR is not None: key(self.leg_r, "rotation_euler", frame, (-r(legR), 0, 0), interp)
        if head is not None: key(self.neck, "rotation_euler", frame, (r(head[0]), r(head[2]), r(head[1])), interp)
        if torso is not None: key(self.hip, "rotation_euler", frame, (r(torso[0]), r(torso[2]), r(torso[1])), interp)

    def at(self, frame, loc=None, rotz=None, interp="BEZIER"):
        if loc is not None: key(self.root, "location", frame, Vector(loc), interp)
        if rotz is not None: key(self.root, "rotation_euler", frame, (0, 0, math.radians(rotz)), interp)

    def idle(self, f0, f1, amp=1.0, head_yaw=0):
        """Subtle breathing / sway so nobody is ever frozen."""
        f = f0
        while f <= f1:
            ph = (f - f0) / 18.0
            self.pose(f, armL=(2 * amp * math.sin(ph), 3), armR=(-2 * amp * math.sin(ph), 3),
                      head=(2 * amp * math.sin(ph * 0.7), head_yaw + 3 * amp * math.sin(ph * 0.5), 0))
            f += 12

    def walk(self, f0, f1, p0, p1, stride_frames=8, arm=28, leg=32, bounce=0.12, carry=False, face_dir=True):
        """Walk from p0 to p1 between frames, facing travel direction. carry=True holds both arms forward."""
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        yaw = math.degrees(math.atan2(dx, -dy))
        if face_dir: self.at(f0, p0, yaw, "LINEAR"); self.at(f1, p1, yaw, "LINEAR")
        else: self.at(f0, p0, None, "LINEAR"); self.at(f1, p1, None, "LINEAR")
        f, i = f0, 0
        while f <= f1:
            s = 1 if i % 2 == 0 else -1
            if carry: self.pose(f, armL=(75, 2), armR=(75, 2), legL=leg * s, legR=-leg * s, head=(6, 0, 0), torso=(2, 0, 0))
            else: self.pose(f, armL=(-arm * s, 4), armR=(arm * s, 4), legL=leg * s, legR=-leg * s, head=(3, 0, 0), torso=(4, 0, 0))
            k = (f - f0) / max(1, f1 - f0)
            z = p0[2] + (p1[2] - p0[2]) * k if len(p0) > 2 else 0
            key(self.root, "location", f, Vector((p0[0] + dx * k, p0[1] + dy * k, z)), "LINEAR")
            mid = f + stride_frames / 2
            if mid < f1:
                km = (mid - f0) / max(1, f1 - f0)
                key(self.root, "location", int(mid), Vector((p0[0] + dx * km, p0[1] + dy * km, z + bounce)), "LINEAR")
            f += stride_frames; i += 1
        if carry: self.pose(f1 + 4, armL=(75, 2), armR=(75, 2), legL=0, legR=0)
        else: self.pose(f1 + 4, armL=(0, 3), armR=(0, 3), legL=0, legR=0, head=(0, 0, 0), torso=(0, 0, 0))  # settle to standing

    def wave(self, f0, cycles=2, side="R"):
        for i in range(cycles * 2 + 1):
            a = 150 if i % 2 == 0 else 120
            if side == "R": self.pose(f0 + i * 5, armR=(10, a), head=(0, 0, 4))
            else: self.pose(f0 + i * 5, armL=(10, a), head=(0, 0, -4))

    def point(self, f0, side="R", hold=20):
        if side == "R": self.pose(f0, armR=(80, 10)); self.pose(f0 + hold, armR=(80, 10))
        else: self.pose(f0, armL=(80, 10)); self.pose(f0 + hold, armL=(80, 10))

    def sit(self, frame, seat_z, interp="BEZIER", static=False):
        """Bend legs forward 90 deg and drop hips to seat height. static=True sets it without keyframes
        (background extras then get merged into the static mesh, which renders much faster)."""
        loc = self.root.location.copy(); loc.z = seat_z - 2.0 * self.p["scale"] + 0.5 * self.p["scale"]
        if static:
            self.leg_l.rotation_euler = (math.radians(-90), 0, 0); self.leg_r.rotation_euler = (math.radians(-90), 0, 0)
            self.root.location = loc; return
        key(self.leg_l, "rotation_euler", frame, (math.radians(-90), 0, 0), interp)
        key(self.leg_r, "rotation_euler", frame, (math.radians(-90), 0, 0), interp)
        key(self.root, "location", frame, loc, interp)

    def jump(self, f0, height=1.6, dur=16):
        base = self.root.location.copy()
        key(self.root, "location", f0, base)
        up = base.copy(); up.z += height
        key(self.root, "location", f0 + dur // 2, up)
        key(self.root, "location", f0 + dur, base)
        self.pose(f0, armL=(0, 20), armR=(0, 20), legL=0, legR=0)
        self.pose(f0 + dur // 2, armL=(0, 160), armR=(0, 160), legL=-20, legR=20)
        self.pose(f0 + dur, armL=(0, 150), armR=(0, 150))

    def shrink(self, frame, factor=0.9, seat_z=None):
        """BOOP: squash-and-settle down to factor x current size (keeps a seated character on its seat)."""
        s0 = getattr(self, "cur_scale", self.p["scale"]); s1 = s0 * factor; self.cur_scale = s1
        def at_scale(f, sx, sz):
            key(self.root, "scale", f, (sx, sx, sz))
            if seat_z is not None:
                loc = self.root.location.copy(); loc.z = seat_z - 1.5 * sz; key(self.root, "location", f, loc)
        at_scale(frame - 1, s0, s0)
        at_scale(frame + 2, s1 * 1.12, s1 * 0.82)
        at_scale(frame + 5, s1 * 0.96, s1 * 1.06)
        at_scale(frame + 8, s1, s1)
        return s1

    def head_top(self):
        """World point just above the head (for overlays)."""
        return self.head.matrix_world @ Vector((0, 0, 1.75 if self.p["style"] not in ("hat",) else 2.2))

# ------------------------------------------------------------------ props
def side_wall(x, d, h, col, hole=None, name="wall"):
    """Wall along Y at x; hole=(y_center, width, height) cuts a doorway."""
    if not hole: return [part(name, (0.5, d, h), (x, 0, h / 2), col, bevel=0)]
    yc, hw, hh = hole; y0, y1 = yc - hw / 2, yc + hw / 2
    return [part(name, (0.5, y0 + d / 2, h), (x, (-d / 2 + y0) / 2, h / 2), col, bevel=0),
            part(name, (0.5, d / 2 - y1, h), (x, (y1 + d / 2) / 2, h / 2), col, bevel=0),
            part(name, (0.5, hw, h - hh), (x, yc, (hh + h) / 2), col, bevel=0)]

def no_shadow(objs):
    for o in objs: o.display.show_shadows = False

def room(w, d, h, wall="#E9C9A0", floor="#8B5A33", trim="#FFFFFF", back=True, left=True, right=True, floor_tex=None,
         hole_left=None, hole_right=None):
    g = []
    g.append(part("floor", (w, d, 0.4), (0, 0, -0.2), mat(floor, floor_tex) if floor_tex else floor, bevel=0))
    if back: g.append(part("wallB", (w, 0.5, h), (0, d / 2, h / 2), wall, bevel=0))
    if left: g += side_wall(-w / 2, d, h, wall, hole_left, "wallL")
    if right: g += side_wall(w / 2, d, h, wall, hole_right, "wallR")
    no_shadow(g)
    if back: part("trimB", (w, 0.6, 0.45), (0, d / 2 - 0.1, 0.22), trim, bevel=0.03)
    if left: part("trimL", (0.6, d, 0.45), (-w / 2 + 0.1, 0, 0.22), trim, bevel=0.03)
    if right: part("trimR", (0.6, d, 0.45), (w / 2 - 0.1, 0, 0.22), trim, bevel=0.03)
    return g

def window(x, y, z, w=3.0, h=3.0, night=False, wall_axis="y"):
    frame = "#F4F4F4"
    sky = "#0F1A45" if night else "#9ED8FF"
    rot = (0, 0, 0) if wall_axis == "y" else (0, 0, math.pi / 2)
    g = empty("window", (x, y, z)); g.rotation_euler = rot
    part("win_glass", (w, 0.1, h), (0, 0, 0), sky, g, bevel=0)
    for dx in (-w / 2, w / 2): part("win_fr", (0.25, 0.3, h + 0.25), (dx, -0.05, 0), frame, g, bevel=0.04)
    for dz in (-h / 2, h / 2): part("win_fr", (w + 0.25, 0.3, 0.25), (0, -0.05, dz), frame, g, bevel=0.04)
    part("win_mull", (0.15, 0.25, h), (0, -0.05, 0), frame, g, bevel=0.02)
    part("win_mull", (w, 0.25, 0.15), (0, -0.05, 0), frame, g, bevel=0.02)
    part("win_sill", (w + 0.6, 0.6, 0.18), (0, -0.25, -h / 2 - 0.15), frame, g, bevel=0.04)
    if night:
        cyl("moon", 0.32, 0.05, (w * 0.25, -0.08, h * 0.22), "#FFF6C8", g, rot=(math.pi / 2, 0, 0))
    return g

def door(x, y, w=2.6, h=5.2, col="#7A4A2A", rotz=0.0, open_deg=0):
    g = empty("door", (x, y, 0)); g.rotation_euler = (0, 0, rotz)
    part("door_frame", (w + 0.5, 0.35, 0.3), (0, 0, h + 0.15), "#F4F4F4", g, bevel=0.03)
    for dx in (-(w / 2 + 0.12), w / 2 + 0.12): part("door_frame", (0.25, 0.35, h), (dx, 0, h / 2), "#F4F4F4", g, bevel=0.03)
    hinge = empty("door_hinge", (-w / 2, -0.05, 0), g); hinge.rotation_euler = (0, 0, math.radians(open_deg))
    part("door_leaf", (w, 0.2, h), (w / 2, 0, h / 2), col, hinge, bevel=0.04)
    for zz in (h * 0.3, h * 0.7): part("door_panel", (w * 0.7, 0.06, h * 0.28), (w / 2, -0.12, zz), "#000000" if False else col, hinge, bevel=0.05)
    cyl("door_knob", 0.12, 0.25, (w * 0.85, -0.2, h * 0.47), "#E8C55A", hinge, rot=(math.pi / 2, 0, 0))
    return g, hinge

def couch(x, y, w=6.0, col="#3F6FB0", rotz=0.0):
    g = empty("couch", (x, y, 0)); g.rotation_euler = (0, 0, rotz)
    part("couch_base", (w, 2.4, 1.0), (0, 0, 0.5), col, g, bevel=0.15)
    part("couch_seat", (w - 1.2, 2.0, 0.45), (0, -0.15, 1.2), "#4A7EC4" if col == "#3F6FB0" else col, g, bevel=0.18)
    part("couch_back", (w, 0.7, 1.9), (0, 0.9, 1.6), col, g, bevel=0.18)
    for sx in (-1, 1): part("couch_arm", (0.7, 2.4, 1.7), (sx * (w / 2 - 0.35), 0, 1.0), col, g, bevel=0.18)
    part("pillow", (1.0, 0.4, 0.9), (-w / 2 + 1.3, 0.5, 1.75), "#F2C14E", g, bevel=0.15, rot=(0.25, 0, 0.15))
    return g

def tv(x, y, z, screen_tex=None, rotz=0.0, w=4.2, h=2.5):
    g = empty("tv", (x, y, z)); g.rotation_euler = (0, 0, rotz)
    part("tv_body", (w, 0.3, h), (0, 0, 0), "#1C1C22", g, bevel=0.06)
    if screen_tex: plane_tex("tv_screen", w - 0.3, h - 0.3, screen_tex, (0, -0.16, 0), parent=g)
    else: part("tv_screen", (w - 0.3, 0.05, h - 0.3), (0, -0.16, 0), "#3A6BFF", g, bevel=0)
    return g

def tv_stand(x, y, w=5.0, rotz=0.0):
    g = empty("stand", (x, y, 0)); g.rotation_euler = (0, 0, rotz)
    part("stand_top", (w, 1.4, 0.25), (0, 0, 1.6), "#8B5A33", g, bevel=0.05)
    part("stand_body", (w - 0.2, 1.3, 1.5), (0, 0, 0.75), "#6E4426", g, bevel=0.05)
    for sx in (-1, 1): part("stand_door", (w / 2 - 0.4, 0.06, 1.1), (sx * w / 4, -0.66, 0.8), "#7E5030", g, bevel=0.03)
    return g

def rug(x, y, w, d, col="#C8553D", col2="#F2C14E"):
    part("rug", (w, d, 0.06), (x, y, 0.03), col, bevel=0.02)
    part("rug_in", (w - 0.8, d - 0.8, 0.07), (x, y, 0.04), col2, bevel=0.02)
    part("rug_in2", (w - 1.6, d - 1.6, 0.08), (x, y, 0.05), col, bevel=0.02)

def plant(x, y, s=1.0):
    g = empty("plant", (x, y, 0)); g.scale = (s, s, s)
    part("pot", (1.0, 1.0, 1.0), (0, 0, 0.5), "#C96F3B", g, bevel=0.1)
    part("leaf", (0.9, 0.9, 1.2), (0, 0, 1.6), "#2F9E5B", g, bevel=0.25)
    part("leaf", (0.7, 0.7, 0.9), (0.4, 0.2, 2.2), "#38B868", g, bevel=0.2, rot=(0.3, 0.2, 0.5))
    part("leaf", (0.6, 0.6, 0.8), (-0.35, -0.1, 2.4), "#2A8A50", g, bevel=0.2, rot=(-0.2, 0.3, 0.2))
    return g

def lamp(x, y, s=1.0, shade="#FFE7A8"):
    g = empty("lamp", (x, y, 0)); g.scale = (s, s, s)
    part("lamp_base", (0.9, 0.9, 0.2), (0, 0, 0.1), "#2A2A2A", g, bevel=0.05)
    part("lamp_pole", (0.15, 0.15, 4.0), (0, 0, 2.1), "#2A2A2A", g, bevel=0.02)
    part("lamp_shade", (1.2, 1.2, 0.9), (0, 0, 4.3), shade, g, bevel=0.1)
    return g

def shelf(x, y, rotz=0.0, w=3.0):
    g = empty("shelf", (x, y, 0)); g.rotation_euler = (0, 0, rotz)
    part("shelf_body", (w, 1.0, 4.5), (0, 0, 2.25), "#8B5A33", g, bevel=0.05)
    cols = ["#E8473C", "#3E7BD6", "#F2C14E", "#2F9E5B", "#B04FD1", "#F28C28", "#25B5B0"]
    for row in range(3):
        z = 0.9 + row * 1.35
        part("shelf_board", (w - 0.2, 0.9, 0.12), (0, -0.05, z - 0.45), "#6E4426", g, bevel=0.02)
        xx = -w / 2 + 0.35
        i = row * 3
        while xx < w / 2 - 0.4:
            bw = 0.22 + ((i * 7) % 4) * 0.05; bh = 0.7 + ((i * 5) % 3) * 0.12
            part("book", (bw, 0.7, bh), (xx + bw / 2, -0.1, z - 0.39 + bh / 2), cols[i % len(cols)], g, bevel=0.02)
            xx += bw + 0.04; i += 1
    return g

def frame_pic(x, y, z, w, h, tex, rotz=0.0, wall_dy=-0.3):
    g = empty("pic", (x, y, z)); g.rotation_euler = (0, 0, rotz)
    part("pic_frame", (w + 0.3, 0.12, h + 0.3), (0, 0, 0), "#3A2A1A", g, bevel=0.03)
    plane_tex("pic_img", w, h, tex, (0, -0.07, 0), parent=g)
    return g

def bed(x, y, rotz=0.0, blanket="#3E7BD6"):
    g = empty("bed", (x, y, 0)); g.rotation_euler = (0, 0, rotz)
    part("bed_frame", (4.0, 7.0, 1.2), (0, 0, 0.6), "#8B5A33", g, bevel=0.08)
    part("bed_head", (4.0, 0.4, 3.2), (0, 3.4, 1.6), "#6E4426", g, bevel=0.08)
    part("mattress", (3.8, 6.6, 0.6), (0, 0, 1.45), "#F4F4F4", g, bevel=0.15)
    part("pillow", (2.6, 1.2, 0.5), (0, 2.4, 1.95), "#FFFFFF", g, bevel=0.2)
    part("blanket", (3.95, 4.2, 0.5), (0, -1.1, 1.8), blanket, g, bevel=0.15)
    return g

def desk(x, y, rotz=0.0):
    g = empty("desk", (x, y, 0)); g.rotation_euler = (0, 0, rotz)
    part("desk_top", (4.5, 2.2, 0.25), (0, 0, 2.6), "#B07A45", g, bevel=0.05)
    for sx in (-1, 1): part("desk_leg", (0.3, 2.0, 2.5), (sx * 2.0, 0, 1.25), "#8B5A33", g, bevel=0.03)
    part("desk_drawers", (1.4, 2.0, 1.6), (1.3, 0, 1.6), "#9C6A3B", g, bevel=0.04)
    part("lamp_d", (0.3, 0.3, 1.2), (-1.7, 0.6, 3.3), "#2A2A2A", g, bevel=0.03)
    part("lamp_dh", (0.9, 0.6, 0.45), (-1.4, 0.4, 3.9), "#F2C14E", g, bevel=0.1, rot=(0, 0.4, 0))
    part("pencils", (0.4, 0.4, 0.6), (0.9, 0.6, 3.0), "#3E7BD6", g, bevel=0.05)
    part("paper", (1.2, 0.9, 0.04), (-0.3, -0.2, 2.74), "#FFFFFF", g, bevel=0)
    return g

def chair(x, y, rotz=0.0, col="#3E7BD6"):
    g = empty("chair", (x, y, 0)); g.rotation_euler = (0, 0, rotz)
    part("chair_seat", (1.7, 1.7, 0.3), (0, 0, 1.6), col, g, bevel=0.06)
    part("chair_back", (1.7, 0.25, 2.0), (0, 0.75, 2.7), col, g, bevel=0.06)
    for sx in (-1, 1):
        for sy in (-1, 1): part("chair_leg", (0.2, 0.2, 1.5), (sx * 0.7, sy * 0.7, 0.75), "#2A2A2A", g, bevel=0.02)
    return g

def table(x, y, w=5.0, d=3.0, rotz=0.0, col="#B07A45"):
    g = empty("table", (x, y, 0)); g.rotation_euler = (0, 0, rotz)
    part("table_top", (w, d, 0.3), (0, 0, 2.6), col, g, bevel=0.06)
    for sx in (-1, 1):
        for sy in (-1, 1): part("table_leg", (0.3, 0.3, 2.45), (sx * (w / 2 - 0.4), sy * (d / 2 - 0.4), 1.22), "#6E4426", g, bevel=0.03)
    return g

def kitchen_counter(x, y, w, rotz=0.0, top="#E5E5E5", cab="#5E9ED6"):
    g = empty("counter", (x, y, 0)); g.rotation_euler = (0, 0, rotz)
    part("cab", (w, 2.0, 2.8), (0, 0, 1.4), cab, g, bevel=0.04)
    part("top", (w + 0.2, 2.2, 0.3), (0, -0.05, 2.95), top, g, bevel=0.04)
    n = max(1, int(w // 2))
    for i in range(n):
        cx = -w / 2 + (i + 0.5) * w / n
        part("cab_door", (w / n - 0.25, 0.08, 2.2), (cx, -1.02, 1.4), "#6FAEE6", g, bevel=0.04)
        part("handle", (0.5, 0.12, 0.12), (cx, -1.1, 2.2), "#DADADA", g, bevel=0.02)
    return g

def fridge(x, y, rotz=0.0):
    g = empty("fridge", (x, y, 0)); g.rotation_euler = (0, 0, rotz)
    part("fridge", (2.6, 2.4, 6.0), (0, 0, 3.0), "#E9EEF2", g, bevel=0.12)
    part("fr_line", (2.62, 0.05, 0.08), (0, -1.21, 4.0), "#B8C2CC", g, bevel=0)
    for z in (2.2, 5.0): part("fr_handle", (0.15, 0.2, 1.1), (0.95, -1.3, z), "#B8C2CC", g, bevel=0.03)
    for i, c in enumerate(["#E8473C", "#F2C14E", "#2F9E5B"]): part("magnet", (0.3, 0.06, 0.3), (-0.6 + i * 0.4, -1.24, 4.6), c, g, bevel=0.02)
    return g

def tree(x, y, s=1.0, leaf="#3FA34D"):
    g = empty("tree", (x, y, 0)); g.scale = (s, s, s)
    part("trunk", (0.9, 0.9, 4.0), (0, 0, 2.0), "#7A4A2A", g, bevel=0.06)
    part("leaves", (4.0, 4.0, 3.0), (0, 0, 5.2), leaf, g, bevel=0.3)
    part("leaves", (3.0, 3.0, 2.0), (0, 0, 7.2), leaf, g, bevel=0.3)
    part("leaves", (1.8, 1.8, 1.2), (0, 0, 8.6), leaf, g, bevel=0.2)
    return g

def street_lamp(x, y, s=1.0):
    g = empty("slamp", (x, y, 0)); g.scale = (s, s, s)
    part("sl_pole", (0.35, 0.35, 9.0), (0, 0, 4.5), "#3A3F4A", g, bevel=0.04)
    part("sl_arm", (0.25, 1.6, 0.25), (0, -0.7, 8.9), "#3A3F4A", g, bevel=0.03)
    part("sl_head", (0.9, 1.0, 0.45), (0, -1.4, 8.7), "#FFF2B0", g, bevel=0.08)
    return g

def mailbox(x, y, col="#3E7BD6"):
    g = empty("mail", (x, y, 0))
    part("mb_post", (0.3, 0.3, 2.6), (0, 0, 1.3), "#6E4426", g, bevel=0.03)
    part("mb_box", (0.9, 1.6, 0.9), (0, 0, 2.95), col, g, bevel=0.15)
    part("mb_flag", (0.08, 0.15, 0.7), (0.5, 0.3, 3.2), "#E8473C", g, bevel=0.02)
    return g

def fence(x0, x1, y, col="#F4F4F4"):
    xx = x0
    while xx <= x1:
        part("picket", (0.35, 0.25, 2.2), (xx, y, 1.1), col, bevel=0.06); xx += 0.8
    part("rail", (x1 - x0 + 0.4, 0.2, 0.25), ((x0 + x1) / 2, y + 0.15, 1.5), col, bevel=0.03)

def car(x, y, col="#E8473C", rotz=0.0):
    g = empty("car", (x, y, 0)); g.rotation_euler = (0, 0, rotz)
    part("car_body", (6.5, 3.0, 1.5), (0, 0, 1.25), col, g, bevel=0.25)
    part("car_cab", (3.6, 2.8, 1.3), (-0.3, 0, 2.55), col, g, bevel=0.25)
    part("car_win", (3.3, 2.9, 0.9), (-0.3, 0, 2.6), "#9ED8FF", g, bevel=0.15)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl("wheel", 0.7, 0.5, (sx * 2.1, sy * 1.45, 0.7), "#1E1E1E", g, rot=(math.pi / 2, 0, 0))
    for sy in (-1, 1): part("light", (0.15, 0.5, 0.35), (3.25, sy * 1.0, 1.45), "#FFF4C2", g, bevel=0.04)
    return g

def bench(x, y, rotz=0.0):
    g = empty("bench", (x, y, 0)); g.rotation_euler = (0, 0, rotz)
    for i in range(3): part("slat", (5.0, 0.45, 0.2), (0, -0.55 + i * 0.5, 1.6), "#A0703F", g, bevel=0.04)
    for i in range(2): part("bslat", (5.0, 0.2, 0.45), (0, 0.75, 2.3 + i * 0.6), "#A0703F", g, bevel=0.04)
    for sx in (-1, 1): part("bleg", (0.3, 1.5, 1.5), (sx * 2.1, 0, 0.75), "#3A3F4A", g, bevel=0.03)
    return g

def house(x, y, w=10, d=8, h=7, col="#E07B5B", roof="#6B3A2A", door_col="#6B4226", rotz=0.0):
    g = empty("house", (x, y, 0)); g.rotation_euler = (0, 0, rotz)
    part("h_body", (w, d, h), (0, 0, h / 2), col, g, bevel=0.1)
    # stepped block roof (classic part-built look)
    steps = 4
    for i in range(steps):
        part("h_roof", (w + 1.0 - i * (w / steps) * 0.9, d + 1.0, 0.9), (0, 0, h + 0.45 + i * 0.9), roof, g, bevel=0.08)
    part("h_chim", (1.0, 1.0, 3.0), (w * 0.28, d * 0.15, h + 2.5), "#8A4B3A", g, bevel=0.06)
    part("h_door", (1.8, 0.2, 3.4), (0, -d / 2 - 0.05, 1.7), door_col, g, bevel=0.05)
    part("h_step", (3.0, 1.2, 0.4), (0, -d / 2 - 0.6, 0.2), "#BDBDBD", g, bevel=0.05)
    for sx in (-1, 1):
        for zz in ((h * 0.35,) if h < 8 else (h * 0.3, h * 0.68)):
            wg = empty("hw", (sx * w * 0.3, -d / 2 - 0.05, zz), g)
            part("hw_glass", (2.0, 0.1, 1.8), (0, 0, 0), "#BFE6FF", wg, bevel=0)
            part("hw_fr", (2.3, 0.2, 0.2), (0, -0.05, 0.95), "#FFFFFF", wg, bevel=0.03)
            part("hw_fr", (2.3, 0.2, 0.2), (0, -0.05, -0.95), "#FFFFFF", wg, bevel=0.03)
            part("hw_fr", (0.2, 0.2, 2.1), (-1.1, -0.05, 0), "#FFFFFF", wg, bevel=0.03)
            part("hw_fr", (0.2, 0.2, 2.1), (1.1, -0.05, 0), "#FFFFFF", wg, bevel=0.03)
            part("hw_box", (2.2, 0.5, 0.35), (0, -0.25, -1.15), "#6E4426", wg, bevel=0.03)
            for k in range(3): part("flower", (0.3, 0.3, 0.3), (-0.6 + k * 0.6, -0.3, -0.85), ["#E8473C", "#F2C14E", "#B04FD1"][k], wg, bevel=0.05)
    return g

def ground(size=200, col="#4CAF50"):
    return part("ground", (size, size, 1), (0, 0, -0.5), col, bevel=0)

def road(y, w=200, width=8):
    part("road", (w, width, 0.1), (0, y, 0.02), "#55595F", bevel=0)
    x = -w / 2
    while x < w / 2:
        part("lane", (2.5, 0.35, 0.03), (x, y, 0.09), "#F2F2F2", bevel=0); x += 5.0
    for sy in (-1, 1): part("curb", (w, 0.6, 0.35), (0, y + sy * (width / 2 + 0.3), 0.17), "#BDBDBD", bevel=0.03)

def sidewalk(y, w=200, width=4):
    part("sidewalk", (w, width, 0.25), (0, y, 0.12), "#CFCFCF", bevel=0)
    x = -w / 2
    while x < w / 2:
        part("sw_line", (0.08, width, 0.27), (x, y, 0.13), "#B5B5B5", bevel=0); x += 3.0

def backdrop(tex, w=260, h=150, y=90, z=40):
    """Huge textured sky plane behind everything."""
    return plane_tex("sky", w, h, tex, (0, y, z))

# ------------------------------------------------------------------ camera / render
class Camera:
    def __init__(self, lens=35):
        bpy.ops.object.camera_add(); self.cam = bpy.context.object; self.cam.data.lens = lens
        self.cam.data.clip_end = 500
        self.target = empty("cam_target")
        c = self.cam.constraints.new("TRACK_TO"); c.target = self.target; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
        bpy.context.scene.camera = self.cam

    def at(self, frame, pos, look, lens=None, interp="BEZIER"):
        key(self.cam, "location", frame, Vector(pos), interp)
        key(self.target, "location", frame, Vector(look), interp)
        if lens is not None:
            self.cam.data.lens = lens; self.cam.data.keyframe_insert("lens", frame=frame)

    def shake(self, f0, f1, amp=0.08, every=2):
        import random
        random.seed(f0)
        base = {}
        for f in range(f0, f1 + 1, every):
            bpy.context.scene.frame_set(f)
            p = self.cam.location.copy(); k = 1 - (f - f0) / max(1, f1 - f0)
            key(self.cam, "location", f, p + Vector(((random.random() - .5) * amp * k, 0, (random.random() - .5) * amp * k)), "LINEAR")

def setup_render(sc, f0, f1, out_dir, light_dir=(0.18, -0.22, 0.96), shadow=0.55, studio="Default", aa="5", bg="#9ED8FF", rot_z=0.0, exposure=0.0, world_light=False):
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.resolution_percentage = 100
    sc.frame_start, sc.frame_end = f0, f1
    sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 93
    sc.render.filepath = os.path.join(out_dir, "f_")
    sh = sc.display.shading
    sh.light = "FLAT"
    try:  # software GL renders mip levels black at grazing angles -> sample the full-res texture
        bpy.context.preferences.system.use_mipmaps = False
        bpy.context.preferences.system.anisotropic_filter = "FILTER_0"
    except Exception as e: print("mipmap pref", e)
    sh.color_type = "TEXTURE"
    sh.show_shadows = True; sh.shadow_intensity = shadow
    sh.show_cavity = True; sh.cavity_type = "BOTH"; sh.cavity_ridge_factor = 1.0; sh.cavity_valley_factor = 1.0
    sh.curvature_ridge_factor = 0.6; sh.curvature_valley_factor = 0.8
    sh.show_specular_highlight = True
    sh.background_type = "WORLD"
    sc.display.light_direction = light_dir
    sc.display.shadow_shift = 0.15; sc.display.shadow_focus = 0.9
    sc.display.render_aa = aa
    sc.view_settings.view_transform = "Standard"; sc.view_settings.exposure = exposure
    w = bpy.data.worlds.new("w"); sc.world = w
    w.color = tuple(srgb2lin(c) for c in hexcol(bg))

def export_anchors(sc, chars, path, extra=None):
    """Per frame: 2D pixel position above each character's head, its on-screen scale, visibility.
    extra = {name: callable(frame)->world Vector} for non-character anchors."""
    cam = sc.camera; out = {}
    W, H = sc.render.resolution_x, sc.render.resolution_y
    for f in range(sc.frame_start, sc.frame_end + 1):
        sc.frame_set(f); fr = {}
        items = [(c.name, c.head_top(), c) for c in chars]
        if extra: items += [(k, fn(f), None) for k, fn in extra.items()]
        for name, p, c in items:
            v = world_to_camera_view(sc, cam, p)
            # pixels per world unit at that depth
            right = cam.matrix_world.to_quaternion() @ Vector((1, 0, 0))
            v2 = world_to_camera_view(sc, cam, p + right)
            ppu = abs(v2.x - v.x) * W
            fr[name] = [round(v.x * W, 1), round((1 - v.y) * H, 1), round(ppu, 2), v.z > 0]
        out[f] = fr
    json.dump(out, open(path, "w"))

def cull_camera_shadows(sc, chars=(), margin=4.0):
    """Shadow volumes glitch when an object sits behind/beside the camera. Turn shadows off for any
    non-character mesh that is behind or within `margin` of the camera at any point in the shot."""
    keep = set()
    for c in chars:
        for o in bpy.data.objects:
            p = o
            while p.parent: p = p.parent
            if p == c.root: keep.add(o.name)
    samples = sorted(set([sc.frame_start, (sc.frame_start + sc.frame_end) // 2, sc.frame_end] +
                         list(range(sc.frame_start, sc.frame_end + 1, 15))))
    cams = []
    for f in samples:
        sc.frame_set(f); m = sc.camera.matrix_world
        cams.append((m.translation.copy(), (m.to_quaternion() @ Vector((0, 0, -1))).normalized()))
    n = 0
    for o in bpy.data.objects:
        if o.type != "MESH" or o.name in keep or not o.display.show_shadows: continue
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        for C, F in cams:
            if min((p - C).dot(F) for p in bb) < margin:
                o.display.show_shadows = False; n += 1; break
    sc.frame_set(sc.frame_start)
    return n

def merge_static(chars=(), max_caster=7.5):
    """Speed: join every non-animated, non-character mesh into one object per shadow setting.
    Software GL pays per draw call, so thousands of little parts -> a handful of meshes."""
    keep = set()
    for c in chars:
        for o in bpy.data.objects:
            p = o
            while p.parent: p = p.parent
            if p == c.root: keep.add(o.name)
    def animated(o):
        p = o
        while p:
            if p.animation_data and p.animation_data.action: return True
            p = p.parent
        return False
    groups = {True: [], False: []}
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name not in keep and not animated(o):
            big = max(o.dimensions) > max_caster  # architecture: shadow volumes are expensive and mostly off-screen
            groups[o.display.show_shadows and not big].append(o)
    out = []
    dg = bpy.context.evaluated_depsgraph_get()
    for flag, objs in groups.items():
        if len(objs) < 2: continue
        for o in objs:  # apply modifiers (bevels) by baking the evaluated mesh
            if o.modifiers:
                me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
                o.modifiers.clear(); o.data = me
        for o in objs:  # bake parent transforms so join keeps placement
            mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
        vl = bpy.context.view_layer
        for o in vl.objects: o.select_set(False)
        for o in objs: o.select_set(True)
        vl.objects.active = objs[0]
        bpy.ops.object.join()
        objs[0].display.show_shadows = flag; objs[0].name = f"static_{'shadow' if flag else 'noshadow'}"
        out.append(objs[0])
        dg = bpy.context.evaluated_depsgraph_get()
    return len(out)


def check_zfight(eps=0.008, min_overlap=0.04, fail=True, chars_only=True):
    """Z-fighting guard: two differently coloured parts whose same-facing sides sit within eps of each other
    (like a hand block barely wider than its arm) flicker and streak in the render. Checks the rest pose.
    Raises (fail=True) so a shot can never render with the glitch; prints every offending pair."""
    import numpy as np
    objs = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render and "base_col" in o.keys()]
    bpy.context.view_layer.update()
    mn, mx, cols, ok = [], [], [], []
    for o in objs:
        M = o.matrix_world; R = M.to_3x3().normalized()
        # only axis-aligned parts can be compared with boxes (rotated ones are skipped)
        aligned = all(min(abs(abs(R[i][j]) - 1), abs(R[i][j])) < 1e-3 for i in range(3) for j in range(3))
        pts = np.array([list(M @ Vector(c)) for c in o.bound_box])
        mn.append(pts.min(0)); mx.append(pts.max(0)); cols.append(o["base_col"].upper()); ok.append(aligned)
    mn, mx, ok = np.array(mn), np.array(mx), np.array(ok); bad = []
    for i in range(len(objs)):
        if not ok[i]: continue
        j = np.arange(i + 1, len(objs)); j = j[ok[j]]
        if not len(j): continue
        lo = np.maximum(mn[i], mn[j]); hi = np.minimum(mx[i], mx[j]); ov = hi - lo     # overlap per axis
        for ax in range(3):
            o1, o2 = [(ax + 1) % 3, (ax + 2) % 3]
            share = (ov[:, o1] > min_overlap) & (ov[:, o2] > min_overlap)
            for side in ((mn, mx) if ax != 2 else (mx,)):   # bottoms are never seen from above
                d = np.abs(side[j, ax] - side[i, ax])
                hit = j[share & (d < eps) & (d > 0) | (share & (d < 1e-6))]
                for k in hit:
                    if cols[k] != cols[i] and (not chars_only or (objs[i].name.split("_")[0] in CHAR_NAMES and objs[i].name.split("_")[0] == objs[k].name.split("_")[0])): bad.append((objs[i].name, objs[k].name, "xyz"[ax], float(abs(side[k, ax] - side[i, ax]))))
    bad = sorted(set(bad))
    for b in bad[:40]: print("ZFIGHT", b)
    if bad and fail: raise RuntimeError(f"{len(bad)} coplanar part pairs would flicker (see ZFIGHT lines); move or resize them")
    return bad
