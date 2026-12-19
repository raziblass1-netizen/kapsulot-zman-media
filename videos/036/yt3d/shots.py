"""Render one shot of the 3D 'Green Eggs and Ham $50 bet' short (toy-diorama look, Cycles).
usage: python -I shots.py -- SHOT OUTDIR [fps] [preview]"""
import sys, os, time, math, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector, Euler
from world import *

args = sys.argv[sys.argv.index("--") + 1:]
SHOT = int(args[0]); OUT = args[1]; FPS = int(args[2]) if len(args) > 2 else 20
PREVIEW = len(args) > 3 and args[3] == "preview"
DUR = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "durs.json")))[str(SHOT)]
FONT = "/home/claude/kapsulot-zman-media/tools/fonts/LiberationSans-Bold.ttf"

bpy.ops.wm.read_factory_settings(use_empty=True)
cam, sun = setup_render(res=(432, 768), samples=8)


def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def lerp(a, b, k): return a + (b - a) * k
def vlerp(a, b, k): return tuple(lerp(x, y, k) for x, y in zip(a, b))
def pop(x):
    x = min(1, max(0, x)); return 0 if x <= 0 else (1 + 0.25 * math.sin(x * math.pi) * (1 - x) * 2) * ease(x * 1.6)


def set_sun(elev, rot, energy=4.0, col=(1.0, 0.9, 0.8), sky_strength=0.14):
    sun.rotation_euler = Euler((math.radians(90 - elev), 0, math.radians(rot)))
    sun.data.energy = energy; sun.data.color = col
    w = bpy.context.scene.world
    for n in w.node_tree.nodes:
        if n.type == "TEX_SKY":
            n.sun_elevation = math.radians(max(elev, 2)); n.sun_rotation = math.radians(rot + 90)
        if n.type == "BACKGROUND": n.inputs[1].default_value = sky_strength


def area(name, loc, target, energy, size=4, col=(1, 0.95, 0.85)):
    bpy.ops.object.light_add(type="AREA", location=loc); L = bpy.context.object; L.name = name
    L.data.energy = energy; L.data.size = size; L.data.color = col
    d = Vector(target) - Vector(loc); L.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    try: L.visible_camera = False
    except Exception: pass
    return L


FONTD = None
def text3d(name, body, loc, size, m, parent=None, rot=(math.pi / 2, 0, math.pi / 2), extrude=0.03):
    global FONTD
    if FONTD is None: FONTD = bpy.data.fonts.load(FONT)
    bpy.ops.object.text_add(location=(0, 0, 0)); o = bpy.context.object; o.name = name
    o.data.body = body; o.data.font = FONTD; o.data.size = size; o.data.extrude = extrude
    o.data.align_x = "CENTER"; o.data.align_y = "CENTER"
    o.data.materials.append(m)
    if parent is not None: o.parent = parent
    o.location = loc; o.rotation_euler = rot
    return o


# ------------------------------------------------------------ materials
PAPER = mat("paper", (0.95, 0.93, 0.87), 0.6)
INK = mat("ink", (0.05, 0.05, 0.07), 0.5)
GOLDM = mat("gold", (0.9, 0.62, 0.15), 0.25, metal=0.9)
BILL = mat("bill", (0.55, 0.72, 0.5), 0.6)
BILLD = mat("billd", (0.12, 0.3, 0.15), 0.5)
EGGW = mat("eggw", (0.97, 0.97, 0.93), 0.35)
EGGG = mat("eggg", (0.35, 0.85, 0.12), 0.3)
HAM = mat("ham", (0.95, 0.45, 0.5), 0.45)
HAMG = mat("hamg", (0.4, 0.8, 0.2), 0.4)
COVR = mat("cover_red", (0.75, 0.12, 0.1), 0.4)
COVB = mat("cover_blue", (0.1, 0.35, 0.75), 0.4)
COVY = mat("cover_yel", (0.95, 0.75, 0.1), 0.4)
WOOD = mat("deskwood", (0.3, 0.16, 0.07), 0.4)
BLOCKC = [mat(f"blk{i}", c, 0.45) for i, c in enumerate(((0.9, 0.2, 0.15), (0.15, 0.45, 0.85), (0.95, 0.75, 0.1), (0.3, 0.75, 0.25), (0.95, 0.95, 0.92)))]


def dollar(name, loc, s=1.0, parent=None):
    R = empty(name, loc, parent)
    box(name + "_p", (0, 0, 0), (0.02 * s, 1.56 * s, 0.66 * s), BILL, R, bevel=0.005)
    box(name + "_frame", (0.012 * s, 0, 0), (0.01 * s, 1.4 * s, 0.52 * s), BILLD, R, bevel=0)
    box(name + "_in", (0.02 * s, 0, 0), (0.01 * s, 1.3 * s, 0.44 * s), BILL, R, bevel=0)
    ell(name + "_face", (0.03 * s, 0, 0), (0.01 * s, 0.16 * s, 0.18 * s), BILLD, R)
    for dy in (-0.55, 0.55):
        text3d(name + f"_n{dy}", "50", (0.03 * s, dy * s, 0), 0.24 * s, BILLD, R, extrude=0.004 * s)
    return R


def fried_egg(name, loc, s=1.0, parent=None, green=True):
    R = empty(name, loc, parent)
    ell(name + "_w", (0, 0, 0), (0.55 * s, 0.5 * s, 0.07 * s), EGGW, R)
    ell(name + "_y", (0.05 * s, 0.03 * s, 0.07 * s), (0.2 * s, 0.2 * s, 0.13 * s), EGGG if green else COVY, R)
    return R


def ham_slice(name, loc, s=1.0, parent=None):
    R = empty(name, loc, parent)
    ell(name + "_h", (0, 0, 0), (0.7 * s, 0.5 * s, 0.22 * s), HAMG, R)
    ell(name + "_bone", (0.75 * s, 0, 0), (0.25 * s, 0.07 * s, 0.07 * s), EGGW, R)
    ell(name + "_k", (0.98 * s, 0, 0), (0.08 * s, 0.11 * s, 0.11 * s), EGGW, R)
    return R


def book(name, loc, s=1.0, cover=COVR, parent=None):
    """Book standing upright facing +X, spine at -Y edge. Returns dict with hinge for the front cover."""
    R = empty(name, loc, parent)
    box(name + "_back", (-0.12 * s, 0, 0), (0.04 * s, 1.5 * s, 2.0 * s), cover, R, bevel=0.02 * s)
    box(name + "_pages", (-0.04 * s, 0.02 * s, 0), (0.14 * s, 1.44 * s, 1.92 * s), PAPER, R, bevel=0.01 * s)
    box(name + "_spine", (-0.04 * s, -0.75 * s, 0), (0.22 * s, 0.05 * s, 2.0 * s), cover, R, bevel=0.02 * s)
    h = empty(name + "_hinge", (0.05 * s, -0.75 * s, 0), R)
    box(name + "_front", (0, 0.75 * s, 0), (0.04 * s, 1.5 * s, 2.0 * s), cover, h, bevel=0.02 * s)
    box(name + "_label", (0.025 * s, 0.75 * s, 0.35 * s), (0.01 * s, 1.1 * s, 0.6 * s), COVY, h, bevel=0)
    fried_egg(name + "_ce", (0.03 * s, 0.75 * s, -0.45 * s), 0.55 * s, h).rotation_euler = (0, math.pi / 2, 0)
    return dict(root=R, hinge=h, s=s)


def stack(name, loc, n, s=1.0, rng=None):
    rng = rng or random.Random(1)
    R = empty(name, loc)
    for i in range(n):
        c = [COVR, COVB, COVY, mat("cover_grn", (0.2, 0.6, 0.25), 0.4)][rng.randint(0, 3)]
        b = box(f"{name}_{i}", (rng.uniform(-0.04, 0.04) * s, rng.uniform(-0.04, 0.04) * s, (i + 0.5) * 0.22 * s), (1.0 * s, 1.4 * s, 0.2 * s), c, R,
                rot=(0, 0, rng.uniform(-0.12, 0.12)), bevel=0.02 * s)
        box(f"{name}_pg{i}", (0.03 * s, 0, (i + 0.5) * 0.22 * s), (0.97 * s, 1.36 * s, 0.16 * s), PAPER, R, rot=b.rotation_euler, bevel=0)
    return R


def office():
    """1950s office: back wall at x=0 facing +X, big window showing a town with trees and hills."""
    wallm = mat("wallpaper", (0.42, 0.5, 0.45), 0.85)
    box("wallL", (-0.2, -5.5, 3), (0.4, 7, 8), wallm, bevel=0)
    box("wallR", (-0.2, 5.5, 3), (0.4, 5, 8), wallm, bevel=0)
    box("wallT", (-0.2, 0.5, 5.9), (0.4, 5, 2.2), wallm, bevel=0)
    box("wallB", (-0.2, 0.5, 0.45), (0.4, 5, 0.9), wallm, bevel=0)
    fr = mat("frame", (0.9, 0.88, 0.8), 0.5)
    for y in (-2.9, 0.5, 3.0):
        box(f"mull{y}", (0.0, y, 2.85), (0.16, 0.14, 4.0), fr, bevel=0.02)
    box("sill", (0.1, 0.5, 0.9), (0.4, 6.0, 0.12), fr, bevel=0.02)
    box("lintel", (0.0, 0.5, 4.8), (0.16, 6.0, 0.14), fr, bevel=0.02)
    box("floor", (5, 0, 0.0), (14, 18, 0.2), mat("floorwood", (0.36, 0.2, 0.09), 0.45), bevel=0)
    box("ceiling", (5, 0, 6.9), (14, 18, 0.3), mat("ceil", (0.85, 0.82, 0.75), 0.8), bevel=0)
    box("side", (5, -7.5, 3), (14, 0.3, 8), wallm, bevel=0)
    box("side2", (5, 7.5, 3), (14, 0.3, 8), wallm, bevel=0)
    box("wains", (0.05, -5.5, 0.5), (0.1, 7, 1.0), mat("wains", (0.25, 0.14, 0.07), 0.5), bevel=0.02)
    # bookshelf on the left wall part
    sh = empty("shelf", (0.35, -5.0, 0))
    box("sh_body", (0, 0, 2.2), (0.6, 2.6, 4.4), WOOD, sh)
    rr = random.Random(4)
    for zz in (0.6, 1.6, 2.6, 3.6):
        y = -1.15
        while y < 1.1:
            w = rr.uniform(0.1, 0.2); hh = rr.uniform(0.55, 0.8)
            box(f"sb{zz}{y}", (0.32, y + w / 2, zz + hh / 2 - 0.05), (0.3, w, hh), [COVR, COVB, COVY, BLOCKC[3]][rr.randint(0, 3)], sh, bevel=0.01)
            y += w + 0.02
    # outside: town, trees, hills through the window
    ground(4000)
    rng = random.Random(9)
    for i in range(30):
        tree(f"otree{i}", (rng.uniform(-60, -8), rng.uniform(-40, 40), 0), rng.uniform(1.0, 1.8), rng=rng)
    cols = [(0.85, 0.8, 0.7), (0.8, 0.35, 0.25), (0.92, 0.9, 0.82), (0.55, 0.65, 0.75)]
    for i in range(10):
        house(f"ohouse{i}", (rng.uniform(-55, -14), rng.uniform(-30, 30), 0), rng.uniform(0, 3), cols[i % 4])
    for i in range(4):  # a couple of tall city buildings
        box(f"tower{i}", (-70 - i * 8, -20 + i * 13, 9 + i * 2), (6, 6, 18 + i * 4), mat("tower", (0.7, 0.68, 0.62), 0.8), bevel=0.1)
    hm = mat("hill", (0.38, 0.42, 0.18), 0.95)
    for i in range(8):
        ell(f"hill{i}", (rng.uniform(-220, -130), rng.uniform(-150, 150), -10), (rng.uniform(40, 80), rng.uniform(40, 70), rng.uniform(20, 30)), hm, seg=32)
    # desk
    D = empty("desk", (3.0, 0.5, 0))
    box("desktop", (0, 0, 1.0), (1.6, 3.2, 0.12), WOOD, D)
    for dx in (-0.65, 0.65):
        for dy in (-1.4, 1.4): box(f"dleg{dx}{dy}", (dx, dy, 0.5), (0.1, 0.1, 1.0), WOOD, D, bevel=0)
    # typewriter + lamp + phone
    tw = empty("tw", (0.1, -0.9, 1.06), D)
    box("tw_body", (0, 0, 0.12), (0.55, 0.7, 0.24), mat("twm", (0.08, 0.08, 0.09), 0.3, metal=0.4), tw)
    cyl("tw_roll", (-0.2, 0, 0.3), 0.06, 0.78, INK, tw, rot=(math.pi / 2, 0, 0))
    box("tw_paper", (-0.25, 0, 0.5), (0.02, 0.5, 0.45), PAPER, tw, rot=(0, -0.2, 0), bevel=0)
    lamp = empty("lamp", (-0.3, 1.2, 1.06), D)
    cyl("lamp_base", (0, 0, 0.03), 0.18, 0.06, mat("brassl", (0.85, 0.65, 0.3), 0.3, metal=1), lamp)
    cyl("lamp_arm", (0, 0, 0.35), 0.025, 0.65, mat("brassl", (0.85, 0.65, 0.3), 0.3, metal=1), lamp)
    ell("lamp_shade", (0.12, 0, 0.68), (0.25, 0.18, 0.12), mat("lampgreen", (0.1, 0.45, 0.2), 0.3), lamp, rot=(0, 0.5, 0))
    bpy.ops.object.light_add(type="POINT", location=(3.0, 1.8, 1.5)); pl = bpy.context.object; pl.data.energy = 80; pl.data.color = (1, 0.75, 0.45); pl.data.shadow_soft_size = 0.3
    area("key", (8, -4, 6), (0, 0, 2.4), 900, 5, (1, 0.9, 0.78))
    area("fill", (7, 5, 2.5), (0, 0, 2.4), 300, 6, (0.75, 0.85, 1.0))
    area("ceil_l", (4, 0, 6.5), (4, 0, 0), 500, 6, (1, 0.92, 0.8))
    area("camfill", (11, -1, 3), (3, 0.5, 1), 400, 4, (1, 0.95, 0.9))
    set_sun(35, -60, energy=4.0, sky_strength=0.15)
    return D


def suit_man(name, suit, tie, hair, moustache, height=1.0, beard=False, bowtie=False):
    f = figure(name, skin="light", shirt=suit, shorts=suit, hair=hair, height=height, moustache=moustache,
               long_sleeves=True, long_pants=True, socks=suit, shoes=(0.05, 0.05, 0.05))
    s = height
    ell(name + "_collar", (0.17 * s, 0, 0.62 * s), (0.06 * s, 0.12 * s, 0.08 * s), PAPER, f["body"])
    if bowtie:
        for side in (-1, 1):
            ell(name + f"_bt{side}", (0.2 * s, 0.05 * side * s, 0.6 * s), (0.03 * s, 0.06 * s, 0.04 * s), mat(name + "_tie", tie, 0.5), f["body"])
    else:
        box(name + "_tie", (0.2 * s, 0, 0.42 * s), (0.02 * s, 0.06 * s, 0.3 * s), mat(name + "_tie", tie, 0.5), f["body"], bevel=0.01)
    if beard:
        ell(name + "_beard", (0.17 * s, 0, -0.14 * s), (0.07 * s, 0.12 * s, 0.08 * s), mat(name + "_hair", hair, 0.6), f["head"])
    return f


# ------------------------------------------------------------------ outdoor
def outdoor(seed=3):
    ground(6000)
    countryside(seed, -80, 200)
    set_sun(24, -50, energy=4.5, col=(1.0, 0.85, 0.65), sky_strength=0.16)
    rr = random.Random(seed + 7)
    rock = mat("rock", (0.45, 0.43, 0.4), 0.9)
    flower = [mat(f"fl{i}", c, 0.5) for i, c in enumerate(((0.95, 0.85, 0.2), (0.9, 0.3, 0.4), (0.95, 0.95, 0.95)))]
    for i in range(40):  # small foreground details
        x, y = rr.uniform(-6, 30), rr.uniform(-2.6, 2.6)
        if rr.random() < 0.4:
            ell(f"rock{i}", (x, y, 0.02), (rr.uniform(0.08, 0.25),) * 2 + (0.08,), rock, seg=10)
        else:
            ell(f"fl{i}", (x, (3.6 + rr.uniform(0, 2)) * rr.choice((-1, 1)), 0.1), (0.07, 0.07, 0.05), flower[i % 3], seg=8)


# ------------------------------------------------------------------ build
if SHOT == 1:
    outdoor(3)
    B1 = book("bk1", (4.0, 0, 1.6), 1.6, COVR)
    box("bk1_ped", (4.0, 0, 0.3), (1.0, 3.0, 0.6), WOOD, bevel=0.04)
    BILLS = [dollar(f"b{i}", (0, 0, -50), 0.6) for i in range(9)]
    EGG1 = fried_egg("egg1", (0, 0, -50), 0.9)
if SHOT in (2, 3):
    DESK = office()
    SEUSS = suit_man("seuss", (0.25, 0.27, 0.32), (0.75, 0.1, 0.1), (0.25, 0.2, 0.18), True, 1.05, beard=True, bowtie=True)
if SHOT == 2:
    CERF = suit_man("cerf", (0.12, 0.13, 0.18), (0.15, 0.3, 0.65), (0.1, 0.08, 0.07), False, 1.1)
    CB = dollar("cbill", (3.0, 0.5, -50), 0.7)
    WORDS = [box(f"w{i}", (0, 0, -50), (0.18, 0.3, 0.18), BLOCKC[i % 5], bevel=0.03) for i in range(12)]
if SHOT == 3:
    BALLS = [ell(f"ball{i}", (0, 0, -50), (0.13, 0.13, 0.13), PAPER, seg=8) for i in range(14)]
    bin_ = cyl("bin", (4.9, 1.7, 0.35), 0.35, 0.7, mat("binm", (0.3, 0.3, 0.32), 0.4, metal=0.6))
    PILE = [ell(f"pile{i}", (4.9 + random.Random(i).uniform(-0.6, 0.6), 1.7 + random.Random(i + 9).uniform(-0.6, 0.6), 0.1), (0.13,) * 3, PAPER, seg=8) for i in range(12)]
if SHOT == 4:
    outdoor(5)
    B4 = book("bk4", (6.0, 0, 2.2), 2.2, COVR)
    box("bk4_ped", (6.0, 0, 0.5), (1.4, 4.0, 1.0), WOOD, bevel=0.05)
    EGGS = [fried_egg(f"e{i}", (0, 0, -50), 0.7) for i in range(3)]
    HAMS = [ham_slice(f"h{i}", (0, 0, -50), 0.6) for i in range(2)]
    BLK = [box(f"wb{i}", (0, 0, -50), (0.35, 0.35, 0.35), BLOCKC[i % 5], bevel=0.05) for i in range(50)]
    CONF = [box(f"conf{i}", (0, 0, -50), (0.05, 0.1, 0.02), BLOCKC[i % 4], bevel=0) for i in range(60)]
if SHOT == 5:
    outdoor(8)
    rr = random.Random(12)
    STACKS = []
    for i in range(9):
        x = 4 + (i // 3) * 3.2; y = (i % 3 - 1) * 2.0 + rr.uniform(-0.3, 0.3)
        STACKS.append((stack(f"st{i}", (x, y, 0), rr.randint(10, 18), 0.9, rr), rr.uniform(0, 0.6)))
    BIG = book("bk5", (1.5, 0, 1.4), 1.3, COVR)
    box("bk5_ped", (1.5, 0, 0.25), (0.9, 2.4, 0.5), WOOD, bevel=0.04)


# ------------------------------------------------------------------ shots
def shot1(t, D):
    # hook: bills flutter down around a giant closed book in the countryside; it bursts open, a green egg pops out
    for i, b in enumerate(BILLS):
        rr = random.Random(i)
        age = t - i * 0.12
        z = 6.5 - age * rr.uniform(1.6, 2.4)
        b.location = (3.6 + rr.uniform(0, 1.6), rr.uniform(-2.2, 2.2), max(z, 0.05))
        b.rotation_euler = (age * rr.uniform(2, 4), 0.4 * math.sin(age * 3 + i), age * rr.uniform(1, 2))
    k = ease((t - 1.0) / 0.6)
    B1["hinge"].rotation_euler = (0, 0, math.radians(-150) * k)
    e = pop((t - 1.4) / 0.5)
    EGG1.location = (5.0, 0.1, 2.1 + 1.6 * e); EGG1.scale = (max(e, 0.001),) * 3
    EGG1.rotation_euler = (0.25 * math.sin(t * 3), math.pi / 2 - 0.3, 0)
    look(cam, vlerp((13.5, 2.5, 3.2), (10.5, 1.2, 2.9), ease(t / D)), (4.2, 0, 2.3), lens=30)


def shot2(t, D):
    # office: Cerf leans over the desk and bets; a $50 bill slaps onto the desk, word blocks count to 50
    SEUSS["root"].location = (2.0, -0.4, 0); SEUSS["root"].rotation_euler = (0, 0, math.radians(-60))
    CERF["root"].location = (4.5, 1.0, 0); CERF["root"].rotation_euler = (0, 0, math.radians(150))
    pose_stand(SEUSS); pose_stand(CERF)
    sh, el, _ = CERF["arms"]["R"]
    sh.rotation_euler = (-0.2, -1.3 - 0.15 * math.sin(t * 5), 0); el.rotation_euler = (0, -0.3, 0)  # pointing
    mouth_open(CERF, 0.5 + 0.5 * math.sin(t * 11) if t < 4.5 else 0.15)
    SEUSS["head"].rotation_euler = (0, 0, 0.15 * math.sin(t * 1.5))
    shs, els, _ = SEUSS["arms"]["L"]; shs.rotation_euler = (-0.2, -0.9, 0); els.rotation_euler = (0, -1.6, 0)  # hand on chin
    b = pop((t - 1.6) / 0.4)
    CB.location = (3.1, 0.6, 1.09 + 0.8 * (1 - min(1, (t - 1.6) / 0.3)) if t > 1.6 else -50)
    CB.rotation_euler = (0, math.pi / 2, 0.2)
    for i, w in enumerate(WORDS):
        a = pop((t - 3.0 - i * 0.18) / 0.3)
        if t < 3.0 + i * 0.18: w.location = (0, 0, -50); continue
        w.location = (3.0 + 0.25 * (i % 4), -0.2 + 0.3 * (i // 4), 1.15 + 0.05 * a)
        w.scale = (max(a, 0.001),) * 3
    k = ease(t / D)
    look(cam, vlerp((8.6, 5.2, 2.9), (7.2, 3.6, 2.6), k), (3.0, 0.2, 1.8), lens=28)


def shot3(t, D):
    # Seuss at the typewriter: crumpled paper balls fly into a bin, pile grows
    SEUSS["root"].location = (4.2, -0.4, 0); SEUSS["root"].rotation_euler = (0, 0, math.pi)
    pose_sit(SEUSS)
    SEUSS["body"].location.z = 0.92 * 1.05 - 0.45
    for key in ("L", "R"):
        sh, el, _ = SEUSS["arms"][key]; sh.rotation_euler = (0, -1.2 + 0.15 * math.sin(t * 18 + (key == "L") * 2), 0); el.rotation_euler = (0, -0.5, 0)
    SEUSS["head"].rotation_euler = (0, 0.1, 0.12 * math.sin(t * 2))
    for i, bl in enumerate(BALLS):
        t0 = 0.6 + i * 0.42; age = t - t0
        if age < 0: bl.location = (0, 0, -50); continue
        if age > 0.7:
            bl.location = (4.9 + 0.25 * math.sin(i * 2.3), 1.7 + 0.2 * math.cos(i * 1.7), 0.75 + 0.02 * i); continue
        k = age / 0.7
        p0 = Vector((3.3, -0.9, 1.6)); p1 = Vector((4.9, 1.7, 0.75))
        p = p0.lerp(p1, k); p.z += 1.4 * math.sin(k * math.pi)
        bl.location = p
    for i, o in enumerate(PILE):
        o.location.z = 0.1 if t > 2 + i * 0.3 else -50
    k = ease(t / D)
    look(cam, vlerp((9.0, 3.8, 3.2), (7.8, 2.6, 2.8), k), (3.6, 0.5, 1.3), lens=28)


PUNCH = 2.6  # the reveal "exactly 50 words"
def shot4(t, D):
    # twist: giant book swings open in the field, green eggs and green ham burst out, 50 word blocks fly into a ring
    k = ease((t - 0.3) / 0.8)
    B4["hinge"].rotation_euler = (0, 0, math.radians(-160) * k)
    for i, e in enumerate(EGGS):
        a = pop((t - 0.8 - i * 0.2) / 0.5)
        e.location = (6.8 + 0.6 * i, -0.8 + 0.8 * i, 2.4 + 2.2 * a + 0.1 * math.sin(t * 3 + i)); e.scale = (max(a, 0.001),) * 3
        e.rotation_euler = (0.3 * math.sin(t * 2 + i), math.pi / 2 - 0.35, 0)
    for i, h in enumerate(HAMS):
        a = pop((t - 1.3 - i * 0.2) / 0.5)
        h.location = (7.2, -1.4 + 2.8 * i, 2.0 + 1.6 * a); h.scale = (max(a, 0.001),) * 3
        h.rotation_euler = (0.2, 0.3, t * 0.8 + i)
    for i, b in enumerate(BLK):
        age = t - PUNCH - i * 0.035
        if age < 0: b.location = (0, 0, -50); continue
        kk = ease(age / 0.6)
        ang = i / 50 * math.tau + t * 0.4
        tgt = Vector((6.0 + 4.2 * math.cos(ang), 4.2 * math.sin(ang), 1.2 + 2.5 * (i % 5) / 4))
        b.location = Vector((6.5, 0, 2.5)).lerp(tgt, kk)
        b.rotation_euler = (t * 2 + i, t * 1.5, i)
    for i, o in enumerate(CONF):
        age = t - PUNCH - (i % 12) * 0.04
        if age < 0: o.location = (0, 0, -50); continue
        rr = random.Random(i)
        o.location = (rr.uniform(4, 9), rr.uniform(-4, 4), 7 - age * rr.uniform(1.2, 2.2))
        o.rotation_euler = (age * rr.uniform(3, 8), age * rr.uniform(2, 6), age * 3)
    kk = ease(t / D)
    look(cam, vlerp((19, -4.5, 4.2), (15.5, -2.5, 3.6), kk), (6.0, 0, 2.6), lens=27)
    if PUNCH < t < PUNCH + 0.5:  # shake on the reveal
        cam.location.z += 0.06 * math.sin(t * 60); cam.location.y += 0.05 * math.cos(t * 47)


def shot5(t, D):
    # payoff: towers of books grow out of the field, camera cranes up over the horizon
    for st, d0 in STACKS:
        g = ease((t - 0.3 - d0) / 1.6)
        st.scale = (1, 1, max(g, 0.001))
    BIG["hinge"].rotation_euler = (0, 0, math.radians(-30 - 10 * math.sin(t * 2)))
    k = ease(t / D)
    look(cam, vlerp((14, -6, 2.6), (17, -2, 7.5), k), vlerp((6, 0, 1.6), (7, 0, 2.6), k), lens=28)


FN = {1: shot1, 2: shot2, 3: shot3, 4: shot4, 5: shot5}[SHOT]
if SHOT == 3:
    box("chair", (4.6, -0.4, 0.45), (0.6, 0.7, 0.1), WOOD, bevel=0.02)
    box("chairback", (4.92, -0.4, 1.0), (0.08, 0.7, 1.0), WOOD, bevel=0.02)
    shot3 = shot3
if SHOT >= 2:
    cam.data.shift_y = 0.06
od = os.path.join(OUT, f"s{SHOT}"); os.makedirs(od, exist_ok=True)
nfr = int(round(DUR * FPS))
frames = range(nfr) if not PREVIEW else [0, nfr // 3, 2 * nfr // 3, nfr - 1]
T0 = time.time()
for fi in frames:
    path = os.path.join(od, f"{fi + 1:04d}.jpg")
    if os.path.exists(path) and not PREVIEW: continue
    FN(fi / FPS, DUR)
    bpy.context.view_layer.update()
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
print(f"SHOT {SHOT} done {len(frames)} frames in {time.time() - T0:.0f}s")
