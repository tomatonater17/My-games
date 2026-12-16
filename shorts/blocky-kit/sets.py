"""Reusable sets. Each returns a dict of useful anchor points. Back wall is +Y, camera usually at -Y."""
import math, os
from kit import *

T = lambda n: os.path.join(TEX, n)

def living(mode="day"):
    ev = mode == "evening"
    room(28, 20, 16, wall="#BFA6E0" if not ev else "#8E78B8", floor="#A9744A")
    floor_lines(28, 20, "#A9744A", "#7A4F2E", 1.3)
    window(-8, 9.7, 7.0, 4.2, 4.2, night=ev)
    door(10, 9.75)
    frame_pic(-1, 9.65, 8.6, 4.0, 3.0, T("photo.png"))
    frame_pic(5.5, 9.65, 7.6, 2.2, 2.6, T("calendar.png"))
    couch(-1, 6.0, w=7.0)
    part("ctable", (4.4, 2.2, 0.3), (-1, 1.8, 1.5), "#8B5A33", bevel=0.06)
    for sx in (-1, 1):
        for sy in (-1, 1): part("ctleg", (0.3, 0.3, 1.35), (-1 + sx * 1.8, 1.8 + sy * 0.8, 0.68), "#6E4426", bevel=0.03)
    part("mug", (0.45, 0.45, 0.55), (-2.2, 1.9, 1.93), "#E8473C", bevel=0.08)
    part("remote", (0.35, 0.9, 0.15), (0.2, 1.6, 1.73), "#1E1E1E", bevel=0.04)
    tv_stand(-1, -8.6, rotz=math.pi)
    tv(-1, -8.7, 3.4, T("tv_golf.png"), rotz=math.pi)
    rug(-1, 2.6, 11, 7.5, "#C8553D", "#F2C14E")
    plant(-12, 8.2, 1.3); lamp(5.8, 8.2, 1.1, shade="#FFE7A8" if not ev else "#FFD36B")
    shelf(13.2, 3.0, rotz=-math.pi / 2)
    return dict(couch_seat=1.45, couch_y=6.0)

def street(mode="day"):
    fog = mode == "fog"
    ground(400, "#78D66A" if not fog else "#A9C2A4")
    backdrop(T("sky_day.png" if not fog else "sky_fog.png"), w=420, h=200, y=130, z=60)
    road(6.0)
    sidewalk(-1.2, width=4.4); sidewalk(12.4, width=4.0)
    cols = [("#E07B5B", "#6B3A2A"), ("#8FD18A", "#2F6B44"), ("#F2D16B", "#9C4F2A"), ("#8FB0D1", "#3A4E6B"), ("#E8A0C0", "#7A3A5A")]
    if fog: cols = [("#B9A49E", "#5E534F"), ("#A7B8A5", "#4E5A4D"), ("#C2BBA0", "#6A5E4A"), ("#A3AEBC", "#4A525E"), ("#BFA7B3", "#5E4E57")]
    for i, x in enumerate((-36, -20, -4, 12, 28)):
        c, r = cols[i % len(cols)]
        house(x, 22, w=11, d=8, h=7 + (i % 2) * 2.5, col=c, roof=r)
        fence(x - 5, x - 1.6, 16.5, "#F4F4F4" if not fog else "#D8D8D8"); fence(x + 1.6, x + 5, 16.5, "#F4F4F4" if not fog else "#D8D8D8")
        mailbox(x + 3.0, 15.2, ["#3E7BD6", "#E8473C", "#2F9E5B"][i % 3])
    for x in (-28, -12, 20):
        tree(x, 17.0, 1.1, leaf="#3FA34D" if not fog else "#7C9A7E")
    for x in (-24, 24): street_lamp(x, 1.4)
    for x in (-8, 8): street_lamp(x, 13.6)
    car(-16, 4.2, "#E8473C" if not fog else "#9E6A66")
    return {}

def kid_room(night=False, with_door=False):
    room(22, 16, 15, wall="#BFDDF7" if not night else "#3A4670", floor="#B07A4C", hole_right=(-3.5, 2.9, 5.5) if with_door else None)
    if with_door: door(10.9, -3.5, rotz=math.pi / 2, col="#FFFFFF", open_deg=-75)
    floor_lines(22, 16, "#B07A4C", "#7E5332", 1.3)
    bed(-6.5, 3.8, blanket="#E8473C")
    window(-6.5, 7.7, 8.6, 3.6, 3.0, night=night)
    frame_pic(0.0, 7.65, 8.0, 2.4, 3.3, T("poster_rocket.png"))
    frame_pic(3.4, 7.65, 8.2, 2.4, 3.3, T("poster_dino.png"))
    desk(6.5, 6.6)
    chair(6.5, 4.6, rotz=math.pi, col="#E8473C")
    shelf(10.2, -0.5, rotz=-math.pi / 2)
    rug(-0.5, 0.5, 7, 5, "#3E7BD6", "#F2C14E")
    lamp(-10.0, 6.5, 0.9, shade="#FFE7A8")
    part("toybox", (2.6, 1.6, 1.6), (1.5, 6.6, 0.8), "#F2C14E", bevel=0.08)
    part("ball", (0.9, 0.9, 0.9), (-2.4, -1.5, 0.45), "#E8473C", bevel=0.35)
    return dict(bed_seat=1.75, bed_x=-6.5, bed_y=3.8)

def dad_room():
    room(22, 16, 15, wall="#3E4E73", floor="#7A5234")
    floor_lines(22, 16, "#7A5234", "#4E3420", 1.3)
    bed(0, 3.6, blanket="#9AA3AF")
    for sx in (-1, 1):
        part("nstand", (1.8, 1.6, 2.0), (sx * 3.4, 6.8, 1.0), "#8B5A33", bevel=0.06)
        part("nlamp", (0.9, 0.9, 1.0), (sx * 3.4, 6.8, 2.6), "#FFE7A8", bevel=0.12)
    part("clock", (0.9, 0.5, 0.6), (3.1, 6.6, 2.3), "#1E1E1E", bevel=0.06)
    window(-7.0, 7.7, 7.5, 3.6, 3.6)
    frame_pic(6.6, 7.65, 7.5, 2.6, 2.0, T("photo.png"))
    rug(0, -1.5, 8, 3.5, "#2D3440", "#9AA3AF")
    plant(-9.5, 6.0, 1.0)
    return dict(bed_y=3.6)

def kitchen():
    room(24, 16, 15, wall="#CFEAD9", floor="#F2F2F2", hole_right=(0.5, 2.9, 5.5))
    checker_floor(24, 16, "#F2F2F2", "#2F3542", 2.0)
    kitchen_counter(-2.5, 6.8, 12.0)
    part("sink", (2.6, 1.6, 0.25), (-4.0, 6.7, 3.12), "#B8C2CC", bevel=0.05)
    part("faucet", (0.25, 0.25, 1.2), (-4.0, 7.4, 3.7), "#DADADA", bevel=0.03)
    part("faucet_h", (0.25, 0.9, 0.25), (-4.0, 7.0, 4.25), "#DADADA", bevel=0.03)
    part("stove", (2.8, 2.0, 0.15), (1.5, 6.7, 3.15), "#1E1E1E", bevel=0.03)
    for dx in (-0.7, 0.7):
        for dy in (-0.45, 0.45): cyl("burner", 0.35, 0.06, (1.5 + dx, 6.7 + dy, 3.25), "#555555")
    part("pot", (1.1, 1.1, 0.9), (1.0, 6.4, 3.7), "#C8312B", bevel=0.12)
    for i in range(4): part("plate", (1.0, 1.0, 0.1), (-1.0, 6.9, 3.2 + i * 0.12), "#FFFFFF", bevel=0.03)
    for x in (-6.5, -2.5, 1.5):
        part("upper", (3.6, 1.2, 2.4), (x, 7.4, 9.2), "#5E9ED6", bevel=0.05)
        part("upper_h", (0.5, 0.12, 0.12), (x, 6.75, 8.3), "#DADADA", bevel=0.02)
    window(-4.0, 7.7, 6.4, 2.6, 2.2)
    fridge(9.0, 6.0)
    table(-6.0, -1.5, 5.0, 3.2, col="#E8C9A0")
    chair(-8.4, -1.5, rotz=math.pi / 2, col="#F2C14E"); chair(-3.6, -1.5, rotz=-math.pi / 2, col="#F2C14E")
    door(11.9, 0.5, rotz=math.pi / 2)
    frame_pic(5.0, 7.65, 7.8, 2.0, 2.4, T("calendar.png"))
    return {}

def bathroom(mirror_x=0.0, mirror_z=5.4, mw=4.6, mh=4.0):
    """Back wall at y=7 has a mirror opening; a mirrored half-room is built behind it."""
    W, D, H = 18, 14, 15
    part("floor", (W, D, 0.4), (0, 0, -0.2), "#DDEFF5", bevel=0)
    floor_lines(W, D, "#DDEFF5", "#B5CBD3", 1.5, axis="both")
    # back wall in 4 pieces around the mirror hole
    y = D / 2
    x0, x1, z0, z1 = mirror_x - mw / 2, mirror_x + mw / 2, mirror_z - mh / 2, mirror_z + mh / 2
    part("bw_l", (x0 + W / 2, 0.5, H), ((-W / 2 + x0) / 2, y, H / 2), "#EAF6FA", bevel=0)
    part("bw_r", (W / 2 - x1, 0.5, H), ((x1 + W / 2) / 2, y, H / 2), "#EAF6FA", bevel=0)
    part("bw_b", (mw, 0.5, z0), (mirror_x, y, z0 / 2), "#EAF6FA", bevel=0)
    part("bw_t", (mw, 0.5, H - z1), (mirror_x, y, (z1 + H) / 2), "#EAF6FA", bevel=0)
    wall_tiles(-W / 2, x0 - 0.3, y - 0.25, 0, 4.5, "#CFE6EF", "#A9C6D2")
    wall_tiles(x1 + 0.3, W / 2, y - 0.25, 0, 4.5, "#CFE6EF", "#A9C6D2")
    side_wall(-W / 2, D, H, "#EAF6FA", hole=(-2.5, 2.9, 5.5), name="wallL")
    part("wallR", (0.5, D, H), (W / 2, 0, H / 2), "#EAF6FA", bevel=0)
    # mirror frame
    for dx in (x0 - 0.15, x1 + 0.15): part("mframe", (0.3, 0.5, mh + 0.6), (dx, y - 0.3, mirror_z), "#D9B44A", bevel=0.06)
    for dz in (z0 - 0.15, z1 + 0.15): part("mframe", (mw + 0.6, 0.5, 0.3), (mirror_x, y - 0.3, dz), "#D9B44A", bevel=0.06)
    # glass sheen strips (sell the glass)
    for i, off in enumerate((-0.9, -0.3)):
        part("sheen", (0.18 if i else 0.32, 0.02, mh * 0.75), (mirror_x + off + 0.8, y - 0.05, mirror_z + 0.2), "#F4FBFF", bevel=0, rot=(0, math.radians(32), 0))
    # vanity
    part("vanity", (5.0, 2.2, 2.8), (mirror_x, y - 1.4, 1.4), "#FFFFFF", bevel=0.06)
    part("vtop", (5.3, 2.4, 0.25), (mirror_x, y - 1.4, 2.9), "#BFC7CF", bevel=0.04)
    part("basin", (2.4, 1.4, 0.2), (mirror_x, y - 1.5, 3.05), "#F4F4F4", bevel=0.05)
    part("tap", (0.22, 0.22, 0.9), (mirror_x, y - 0.55, 3.4), "#DADADA", bevel=0.03)
    part("toothcup", (0.4, 0.4, 0.6), (mirror_x + 1.8, y - 0.9, 3.3), "#3E7BD6", bevel=0.06)
    # tub + towel + plant
    part("tub", (4.0, 8.0, 2.2), (W / 2 - 2.3, 0.5, 1.1), "#FFFFFF", bevel=0.25)
    part("tub_in", (3.2, 7.2, 0.2), (W / 2 - 2.3, 0.5, 2.15), "#BFDCE8", bevel=0.05)
    part("towelbar", (0.15, 3.0, 0.15), (-W / 2 + 0.35, 2.5, 6.0), "#DADADA", bevel=0.02)
    part("towel", (0.2, 2.6, 2.4), (-W / 2 + 0.45, 2.5, 4.9), "#E8473C", bevel=0.08)
    plant(-W / 2 + 1.5, y - 1.2, 0.8)
    door(-W / 2 + 0.1, -2.5, rotz=-math.pi / 2, col="#FFFFFF", open_deg=-80)
    # ---- reflected space behind the mirror (mirror plane y = D/2)
    part("r_floor", (W, D, 0.4), (0, D, -0.2), "#DDEFF5", bevel=0)
    part("r_wall", (W, 0.5, H), (0, D * 1.5, H / 2), "#EAF6FA", bevel=0)
    part("r_wallL", (0.5, D, H), (-W / 2, D, H / 2), "#EAF6FA", bevel=0)
    part("r_wallR", (0.5, D, H), (W / 2, D, H / 2), "#EAF6FA", bevel=0)
    part("r_towel", (0.2, 2.6, 2.4), (-W / 2 + 0.45, D - 2.5, 4.9), "#E8473C", bevel=0.08)
    part("r_tub", (4.0, 8.0, 2.2), (W / 2 - 2.3, D - 0.5, 1.1), "#FFFFFF", bevel=0.25)
    no_shadow([o for o in bpy.data.objects if o.name.startswith(("bw_", "wallL", "wallR", "r_wall", "floor", "r_floor"))])
    return dict(mirror_y=y, mirror_x=mirror_x, mirror_z=mirror_z)

def mirror_pos(p, mirror_y):
    """Reflect a world point across the mirror plane y = mirror_y."""
    return (p[0], 2 * mirror_y - p[1], p[2])


def classroom():
    room(26, 18, 15, wall="#F3E6C8", floor="#C9A46B")
    floor_lines(26, 18, "#C9A46B", "#9C7A45", 1.4)
    part("board_fr", (12.4, 0.4, 5.4), (0, 8.7, 7.4), "#6B4A2A", bevel=0.08)
    part("board", (11.8, 0.2, 4.8), (0, 8.5, 7.4), "#24533B", bevel=0)
    plane_tex("board_txt", 10.5, 4.2, T("board.png"), (0, 8.38, 7.4))
    part("tdesk", (5.0, 2.4, 2.6), (-6.5, 5.5, 1.3), "#8B5A33", bevel=0.06)
    part("apple", (0.5, 0.5, 0.5), (-5.2, 5.2, 2.85), "#E8473C", bevel=0.2)
    for r in range(3):
        for cidx in range(3):
            x, y = -6 + cidx * 6, 1.0 - r * 5
            part("sdesk", (3.2, 2.0, 0.25), (x, y, 2.4), "#E8C9A0", bevel=0.05)
            for sx in (-1, 1): part("sdleg", (0.2, 1.6, 2.3), (x + sx * 1.4, y, 1.15), "#5A5F68", bevel=0.02)
            part("sseat", (1.8, 1.6, 0.25), (x, y - 1.9, 1.55), "#3E7BD6", bevel=0.05)
            part("sback", (1.8, 0.2, 1.4), (x, y - 2.7, 2.3), "#3E7BD6", bevel=0.05)
    window(-12.7, 2.0, 7.0, 3.2, 3.6, wall_axis="x")
    frame_pic(8.0, 8.65, 8.6, 2.6, 2.0, T("photo.png"))
    part("clock", (1.2, 0.2, 1.2), (8.0, 8.7, 11.4), "#FFFFFF", bevel=0.3)
    plant(11.5, 7.5, 1.0)
    return {}

def stage_hall():
    """Talent show: stage at +Y, audience rows toward -Y."""
    part("floor", (40, 40, 0.4), (0, 0, -0.2), "#7A4F3A", bevel=0)
    floor_lines(40, 40, "#7A4F3A", "#5E3B2B", 1.6)
    part("stage", (24, 10, 2.4), (0, 10, 1.2), "#8B5A33", bevel=0.1)
    floor_lines(24, 10, "#9C6B43", "#6E4426", 1.2, cx=0, cy=10, z=2.4)
    part("stage_lip", (24.4, 0.6, 0.5), (0, 5.0, 2.45), "#D9B44A", bevel=0.08)
    part("back_wall", (40, 0.5, 20), (0, 15.2, 10), "#3B1F4A", bevel=0)
    for sx in (-1, 1):
        for k in range(5):
            part("curtain", (1.3, 0.8, 14.5), (sx * (12.5 - k * 1.1), 8.0 + (k % 2) * 0.3, 9.6), "#B3202E" if k % 2 else "#C8312B", bevel=0.25)
    for k in range(18):
        part("valance", (1.4, 0.8, 2.4), (-12 + k * 1.41, 7.6, 16.0), "#B3202E" if k % 2 else "#C8312B", bevel=0.3)
    part("banner", (10, 0.3, 1.6), (0, 14.8, 12.5), "#F2C14E", bevel=0.05)
    plane_tex("banner_txt", 9.4, 1.3, T("banner.png"), (0, 14.6, 12.5))
    part("side_wall_l", (0.5, 40, 20), (-20, 0, 10), "#4A2A5A", bevel=0); part("side_wall_r", (0.5, 40, 20), (20, 0, 10), "#4A2A5A", bevel=0)
    no_shadow([o for o in bpy.data.objects if o.name.startswith(("back_wall", "side_wall", "floor"))])
    # audience seats (rows face +Y toward the stage)
    for r in range(4):
        for k in range(7):
            x, y = -9 + k * 3, 1.0 - r * 4.5
            part("seat", (2.4, 2.0, 1.4), (x, y, 0.7), "#8E1E2C", bevel=0.1)
            part("seatback", (2.4, 0.4, 2.0), (x, y - 1.0, 1.8), "#A12434", bevel=0.1)
    return dict(stage_z=2.4)

def mic_stand(x, y, z=0.0, h=4.6):
    g = empty("mic", (x, y, z))
    part("mic_base", (1.0, 1.0, 0.15), (0, 0, 0.08), "#2A2A2A", g, bevel=0.04)
    part("mic_pole", (0.15, 0.15, h), (0, 0, h / 2 + 0.1), "#B8C2CC", g, bevel=0.02)
    part("mic_head", (0.4, 0.4, 0.55), (0, -0.1, h + 0.25), "#2A2A2A", g, bevel=0.15)
    return g

def trophy(parent=None, loc=(0, 0, 0)):
    g = empty("trophy", loc, parent)
    part("tr_base", (0.9, 0.9, 0.35), (0, 0, 0.18), "#3A2A1A", g, bevel=0.04)
    part("tr_stem", (0.25, 0.25, 0.6), (0, 0, 0.65), "#E8C55A", g, bevel=0.04)
    part("tr_cup", (0.9, 0.9, 0.8), (0, 0, 1.3), "#F2C94C", g, bevel=0.2)
    for sx in (-1, 1): part("tr_handle", (0.2, 0.15, 0.5), (sx * 0.55, 0, 1.35), "#E8C55A", g, bevel=0.04)
    return g
