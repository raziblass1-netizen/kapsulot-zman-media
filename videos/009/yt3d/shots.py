"""Render one shot of the 3D 'February 30, 1712' Short (toy-diorama look, Cycles).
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
cam, sun = setup_render(res=(540, 960), samples=8)
rng = random.Random(7)


def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def lerp(a, b, k): return a + (b - a) * k
def vlerp(a, b, k): return tuple(lerp(x, y, k) for x, y in zip(a, b))
def pop(x):  # 0..1 -> overshoot scale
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
PAPER = mat("paper", (0.93, 0.91, 0.86), 0.6)
CALRED = mat("calred", (0.62, 0.05, 0.05), 0.45)
INK = mat("ink", (0.05, 0.05, 0.07), 0.5)
REDINK = mat("redink", (0.75, 0.04, 0.04), 0.4)
GLOWRED = mat("glowred", (0.8, 0.03, 0.02), 0.35, emit=(1.0, 0.06, 0.02))
GLOWRED.node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"].default_value = 1.6
GOLDM = mat("gold", (0.9, 0.62, 0.15), 0.25, metal=0.9)
IRON = mat("iron", (0.18, 0.18, 0.2), 0.4, metal=0.8)
SNOW = mat("snow", (0.92, 0.94, 0.98), 0.75)
SWBLUE = mat("swblue", (0.0, 0.2, 0.55), 0.6)
SWYEL = mat("swyel", (0.98, 0.75, 0.0), 0.5)


def calendar(name, num, loc, s=1.0, parent=None, numcol=None):
    """Tear-off desk/wall calendar facing +X. Returns dict(root, pages=[(hinge, num_obj)], num)."""
    R = empty(name, loc, parent)
    box(name + "_back", (-0.06 * s, 0, 0), (0.08 * s, 1.5 * s, 1.9 * s), mat("calback", (0.35, 0.22, 0.12), 0.6), R, bevel=0.03 * s)
    box(name + "_band", (0.02 * s, 0, 0.72 * s), (0.12 * s, 1.42 * s, 0.42 * s), CALRED, R, bevel=0.03 * s)
    for dy in (-0.45, 0, 0.45):
        torus(name + f"_ring{dy}", (0.05 * s, dy * s, 0.95 * s), 0.07 * s, 0.018 * s, IRON, R, rot=(0, 0, 0))
    hinge = empty(name + "_hinge", (0.03 * s, 0, 0.5 * s), R)
    page = box(name + "_page", (0, 0, -0.6 * s), (0.05 * s, 1.36 * s, 1.2 * s), PAPER, hinge, bevel=0.02 * s)
    nm = text3d(name + "_num", str(num), (0.035 * s, 0, -0.62 * s), 0.95 * s, numcol or INK, hinge)
    return dict(root=R, hinge=hinge, page=page, num=nm, s=s, name=name)


def set_num(c, num, m=None):
    c["num"].data.body = str(num)
    if m is not None:
        c["num"].data.materials.clear(); c["num"].data.materials.append(m)


def under_page(c, num, m=None):
    """Second page behind the hinged one (revealed when the top page flips)."""
    s = c["s"]; n = c["name"] + "_u"
    h2 = empty(n + "_h", (-0.035 * s, 0, 0.5 * s), c["root"])
    box(n + "_page", (0, 0, -0.6 * s), (0.05 * s, 1.36 * s, 1.2 * s), PAPER, h2, bevel=0.02 * s)
    o = text3d(n + "_num", str(num), (0.035 * s, 0, -0.62 * s), 0.95 * s, m or INK, h2)
    return o


def flip(c, k):
    """k 0..1: top page swings up over the rings and away."""
    c["hinge"].rotation_euler = (0, -math.radians(200) * ease(k), 0)
    c["hinge"].hide_render = k >= 0.98
    for ch in c["hinge"].children: ch.hide_render = k >= 0.98


def cross(name, loc, s, k, parent=None):
    """Red X stamp facing +X; k = pop progress."""
    R = empty(name, loc, parent)
    for j, a in enumerate((0.78, -0.78)):
        box(name + f"_{a}", (0.03 * j * s, 0, 0), (0.06 * s, 0.22 * s, 1.5 * s), REDINK, R, rot=(a, 0, 0), bevel=0.02 * s)
    sc = pop(k); R.scale = (max(sc, 0.001),) * 3
    return R


def snow_ground():
    bpy.ops.mesh.primitive_plane_add(size=4000); g = bpy.context.object; g.name = "snowground"
    g.data.materials.append(SNOW)
    rr = random.Random(5)
    for i in range(40):
        x, y = rr.uniform(-60, 120), rr.uniform(-90, 90)
        if abs(x - 8) < 22 and abs(y) < 22: continue
        ell(f"drift{i}", (x, y, -0.4), (rr.uniform(2, 7), rr.uniform(2, 6), rr.uniform(0.5, 1.2)), SNOW, seg=16)


class Snow:
    def __init__(self, n=90, box=(-6, 14, -10, 10, 0, 9), size=0.05):
        self.r = random.Random(11); self.b = box
        m = mat("flake", (1, 1, 1), 0.3, emit=(0.6, 0.65, 0.7))
        self.p = [(ell(f"flake{i}", (0, 0, -50), (size, size, size), m, seg=6),
                   self.r.uniform(box[0], box[1]), self.r.uniform(box[2], box[3]), self.r.uniform(0, 1), self.r.uniform(0.6, 1.2)) for i in range(n)]
    def update(self, t):
        x0, x1, y0, y1, z0, z1 = self.b
        for o, x, y, ph, sp in self.p:
            z = z1 - ((ph * (z1 - z0) + t * sp * 1.2) % (z1 - z0))
            o.location = (x + 0.3 * math.sin(t * 1.3 + ph * 9), y + 0.3 * math.cos(t + ph * 7), z)


def flag_sweden(name, loc, s=1.0):
    R = empty(name, loc)
    cyl(name + "_pole", (0, 0, 3.0 * s), 0.06 * s, 6.0 * s, mat("polewood", (0.4, 0.3, 0.2), 0.7), R)
    ell(name + "_knob", (0, 0, 6.05 * s), (0.11 * s,) * 3, GOLDM, R)
    F = empty(name + "_cloth", (0, 0, 5.3 * s), R)
    segs = []
    for i in range(8):  # 8 vertical strips that wave
        y = (i + 0.5) * 0.3 * s
        st = empty(name + f"_st{i}", (0, y, 0), F)
        box(name + f"_b{i}", (0, 0, 0), (0.03 * s, 0.31 * s, 1.5 * s), SWBLUE, st, bevel=0)
        for fx in (0.02, -0.02):
            if i == 2: box(name + f"_v{i}{fx}", (fx * s, 0, 0), (0.03 * s, 0.31 * s, 1.5 * s), SWYEL, st, bevel=0)
            box(name + f"_h{i}{fx}", (fx * s, 0, 0.02 * s), (0.03 * s, 0.31 * s, 0.26 * s), SWYEL, st, bevel=0)
        segs.append(st)
    return R, segs


def wave_flag(segs, t):
    for i, st in enumerate(segs):
        st.location.x = 0.18 * math.sin(t * 4 - i * 0.7) * (i / 8)
        st.rotation_euler = (0, 0, 0.25 * math.cos(t * 4 - i * 0.7) * (i / 8))


def snow_house(name, loc, rot, col):
    h = house(name, loc, rot, col)
    for side in (-1, 1):
        box(name + f"_sr{side}", (0, 0.86 * side, 3.48), (4.5, 2.0, 0.1), SNOW, h, rot=(0.75 * side, 0, 0), bevel=0.04)
    return h


def soldier(name, coat, cuff, loc, facing=0.0, tall=1.0):
    f = figure(name, skin="light", shirt=coat, shorts=(0.85, 0.8, 0.65) if coat == SWB else (0.15, 0.25, 0.12), hair=(0.4, 0.28, 0.15),
               height=tall, moustache=True, long_sleeves=True, long_pants=True, socks=(0.9, 0.9, 0.88), shoes=(0.05, 0.05, 0.05))
    # tricorn hat
    hm = mat("tricorn", (0.06, 0.06, 0.07), 0.6)
    cyl(name + "_tri", (0, 0, 0.2 * tall), 0.26 * tall, 0.06 * tall, hm, f["head"], verts=3)
    ell(name + "_tric", (0, 0, 0.24 * tall), (0.17 * tall, 0.17 * tall, 0.1 * tall), hm, f["head"])
    # musket
    _, el, _ = f["arms"]["L"]
    cyl(name + "_musket", (0.05, 0, -0.35), 0.025, 1.4, mat("musketwood", (0.35, 0.2, 0.1), 0.6), el, rot=(0, 0.2, 0))
    f["root"].location = loc; f["root"].rotation_euler = (0, 0, facing)
    pose_stand(f)
    return f


SWB = (0.05, 0.18, 0.5); RUG = (0.12, 0.3, 0.12)


def cannon(name, loc, facing):
    R = empty(name, loc); R.rotation_euler = (0, 0, facing)
    cyl(name + "_barrel", (0.5, 0, 0.75), 0.17, 1.8, mat("bronze", (0.55, 0.38, 0.15), 0.3, metal=0.9), R, rot=(0, math.pi / 2 - 0.15, 0))
    wm = mat("wheel", (0.35, 0.22, 0.1), 0.7)
    for side in (-1, 1):
        cyl(name + f"_wh{side}", (0.1, 0.35 * side, 0.45), 0.45, 0.1, wm, R, rot=(math.pi / 2, 0, 0))
    return R


class Puffs:
    def __init__(self, n, tag):
        m = mat("smoke", (0.85, 0.85, 0.85), 1.0)
        self.p = [ell(f"{tag}{i}", (0, 0, -50), (0.3,) * 3, m, seg=12) for i in range(n)]
    def burst(self, t, t0, origin, dirx):
        for i, o in enumerate(self.p):
            age = t - t0 - i * 0.03
            if age < 0 or age > 2.2: o.location = (0, 0, -50); continue
            k = age / 2.2
            o.location = (origin[0] + dirx * (0.4 + 1.6 * k) + 0.25 * math.sin(i * 2.1), origin[1] + 0.4 * math.cos(i * 1.7) * k, origin[2] + 0.2 + 1.3 * k)
            r = 0.25 + 0.9 * k; o.scale = (r, r, r)


def room():
    """Warm wooden room, wall faces +X at x=0."""
    box("wall", (-0.2, 0, 3), (0.4, 16, 8), mat("wallpaper", (0.55, 0.38, 0.25), 0.85), bevel=0)
    box("wainscot", (0.02, 0, 0.6), (0.1, 16, 1.2), mat("wains", (0.3, 0.17, 0.08), 0.5), bevel=0.02)
    box("floor", (5, 0, -0.1), (12, 16, 0.2), mat("floorwood", (0.36, 0.2, 0.09), 0.45), bevel=0)
    box("ceiling", (5, 0, 6.6), (12, 16, 0.3), mat("ceil", (0.6, 0.45, 0.32), 0.8), bevel=0)
    box("sidewall", (5, -6, 3), (12, 0.3, 8), mat("wallpaper", (0.55, 0.38, 0.25), 0.85), bevel=0)
    # window in the back wall, left of the calendar, glowing winter light
    box("winframe", (0.05, -3.4, 3.1), (0.14, 1.9, 2.4), mat("frame", (0.85, 0.82, 0.75), 0.5), bevel=0.03)
    box("winglass", (0.1, -3.4, 3.1), (0.05, 1.6, 2.1), mat("winglow", (0.7, 0.8, 1.0), 0.2, emit=(0.6, 0.75, 1.0)), bevel=0)
    box("winbar", (0.14, -3.4, 3.1), (0.05, 0.08, 2.1), mat("frame", (0.85, 0.82, 0.75), 0.5), bevel=0)
    # desk with quill and candle
    D = empty("desk", (2.4, 1.6, 0))
    wood = mat("deskwood", (0.28, 0.14, 0.06), 0.4)
    box("desktop", (0, 0, 1.0), (1.4, 2.6, 0.12), wood, D)
    for dx in (-0.55, 0.55):
        for dy in (-1.1, 1.1): box(f"dleg{dx}{dy}", (dx, dy, 0.5), (0.1, 0.1, 1.0), wood, D, bevel=0)
    box("parch", (0.1, -0.3, 1.07), (0.6, 0.8, 0.01), PAPER, D, rot=(0, 0, 0.2), bevel=0)
    cyl("candle", (0, 0.8, 1.3), 0.07, 0.5, mat("wax", (0.95, 0.92, 0.82), 0.5), D)
    ell("flame", (0, 0.8, 1.62), (0.05, 0.05, 0.1), mat("flame", (1, 0.7, 0.3), 0.3, emit=(1.0, 0.6, 0.2)), D)
    bpy.ops.object.light_add(type="POINT", location=(2.4, 2.4, 1.8)); pl = bpy.context.object; pl.data.energy = 60; pl.data.color = (1, 0.65, 0.3); pl.data.shadow_soft_size = 0.3
    area("key", (7, -3, 6), (0, 0, 2.6), 900, 5, (1, 0.88, 0.75))
    area("fill", (6, 5, 2.5), (0, 0, 2.6), 250, 6, (0.7, 0.8, 1.0))
    set_sun(20, -90, energy=0.0, sky_strength=0.05)


def king():
    f = figure("king", skin="light", shirt=(0.05, 0.16, 0.48), shorts=(0.88, 0.8, 0.55), hair=(0.55, 0.4, 0.22), height=1.15,
               moustache=False, long_sleeves=True, long_pants=True, socks=(0.9, 0.85, 0.6), shoes=(0.05, 0.05, 0.05))
    # long blue coat skirt + yellow buttons + sash
    ell("king_coat", (0, 0, -0.25 * 1.15), (0.27 * 1.15, 0.31 * 1.15, 0.42 * 1.15), mat("king_shirt", (0.05, 0.16, 0.48), 0.7), f["body"])
    for i in range(4):
        ell(f"king_btn{i}", (0.2 * 1.15, 0, (0.55 - i * 0.14) * 1.15), (0.03,) * 3, GOLDM, f["body"])
    ell("king_sash", (0, 0, 0.2 * 1.15), (0.215 * 1.15, 0.26 * 1.15, 0.05 * 1.15), SWYEL, f["body"], rot=(0.5, 0, 0))
    cyl("king_crown", (0, 0, 0.26 * 1.15), 0.15 * 1.15, 0.12 * 1.15, GOLDM, f["head"], verts=8)
    for i in range(8):
        a = i / 8 * math.tau
        ell(f"king_pt{i}", (math.cos(a) * 0.15 * 1.15, math.sin(a) * 0.15 * 1.15, 0.34 * 1.15), (0.03, 0.03, 0.05), GOLDM, f["head"])
    return f


# ------------------------------------------------------------------ build per shot
if SHOT in (1, 6, 7):
    room()
    CAL = calendar("cal", 29, (0.12, 0, 3.0), 1.4)
    if SHOT in (1, 6):
        U = under_page(CAL, 30, GLOWRED)
if SHOT == 6:
    K = king()
    CF = [box(f"conf{i}", (0, 0, -50), (0.06, 0.12, 0.02), mat(f"conf{i % 4}", [(0.95, 0.75, 0.1), (0.85, 0.1, 0.1), (0.1, 0.3, 0.8), (1, 1, 1)][i % 4], 0.4), bevel=0) for i in range(60)]

if SHOT in (2, 3, 4, 5):
    snow_ground()
    set_sun(14, -60, energy=3.2, col=(1.0, 0.82, 0.65), sky_strength=0.16)
if SHOT == 2:
    cols = [(0.62, 0.12, 0.08), (0.85, 0.72, 0.35), (0.62, 0.12, 0.08), (0.88, 0.86, 0.8), (0.3, 0.42, 0.55)]
    rr = random.Random(2)
    for i in range(9):
        snow_house(f"h{i}", (rr.uniform(6, 40), (-1) ** i * rr.uniform(5, 16), 0), rr.uniform(0, 3), cols[i % 5])
    for i in range(25):
        tree(f"tree{i}", (rr.uniform(10, 70), rr.choice((-1, 1)) * rr.uniform(8, 40), 0), rr.uniform(1.0, 1.7), rng=rr)
    church = empty("church", (40, 6, 0))
    box("ch_body", (0, 0, 2.5), (5, 4, 5), mat("chwall", (0.92, 0.88, 0.8), 0.8), church)
    box("ch_tower", (0, 0, 6.5), (1.8, 1.8, 5), mat("chwall", (0.92, 0.88, 0.8), 0.8), church)
    cyl("ch_spire", (0, 0, 10.4), 1.2, 3.0, mat("copper", (0.2, 0.45, 0.38), 0.5), church, verts=4)
    clockface = cyl("ch_clock", (0.92, 0, 7.6), 0.6, 0.05, PAPER, church, rot=(0, math.pi / 2, 0))
    hand = box("ch_hand", (0.97, 0, 7.6), (0.02, 0.06, 0.5), INK, church, bevel=0)
    FL, FS = flag_sweden("flag", (3, -2.2, 0), 1.0)
    SN = Snow(120, (-2, 20, -12, 12, 0, 10))
if SHOT == 3:
    CALS = []
    for i in range(5):
        c = calendar(f"c{i}", 29, (0, -6 + i * 3.0, 1.4), 1.0)
        box(f"ped{i}", (0, -6 + i * 3.0, 0.3), (1.0, 2.0, 0.6), mat("ped", (0.25, 0.16, 0.1), 0.5), bevel=0.05)
        CALS.append(c)
    XS = []
    SN = Snow(80, (-4, 10, -12, 12, 0, 8))
if SHOT == 4:
    sw = [soldier(f"sw{i}", SWB, SWYEL, (0, -7 + i * 1.6, 0), facing=-math.pi / 2) for i in range(0)]
    SW = [soldier(f"sw{i}", SWB, SWYEL, (6.8 - (i % 2) * 0.9, -2.0 + i * 0.8, 0), facing=0.0) for i in range(6)]
    RU = [soldier(f"ru{i}", RUG, RUG, (11.2 + (i % 2) * 0.9, -2.0 + i * 0.8, 0), facing=math.pi) for i in range(6)]
    C1 = cannon("can1", (5.3, 2.8, 0), 0.0); C2 = cannon("can2", (12.7, 2.8, 0), math.pi)
    P1 = Puffs(10, "pa"); P2 = Puffs(10, "pb")
    CAL4 = calendar("cal4", 29, (9, -1.0, -3), 1.6)
    CAL4["root"].rotation_euler = (0, 0, -math.pi / 2)
    SN = Snow(90, (0, 20, -12, 12, 0, 9))
if SHOT == 5:
    RING = []
    for i in range(10):
        a = i / 10 * math.tau
        c = calendar(f"r{i}", 12, (math.cos(a) * 7, math.sin(a) * 7, 1.6), 0.9)
        c["root"].rotation_euler = (0, 0, a + math.pi)  # face the centre
        RING.append(c)
    CEN = calendar("cen", 11, (0, 0, 2.0), 1.4, numcol=GLOWRED)
    box("cenped", (0, 0, 0.45), (1.5, 2.6, 0.9), mat("ped", (0.25, 0.16, 0.1), 0.5), bevel=0.05)
    FLc, FSc = flag_sweden("cflag", (-0.4, -1.8, 0), 0.75)
    SN = Snow(70, (-10, 10, -10, 10, 0, 8))


# ------------------------------------------------------------------ shots
def shot1(t, D):
    # Hook: slam in on the wall calendar, page 29 rips away to reveal a glowing red 30
    k = ease(t / D)
    fk = min(1, max(0, (t - 1.0) / 0.9))
    flip(CAL, fk)
    look(cam, vlerp((8.5, 1.8, 3.5), (5.6, 0.6, 3.1), ease(t / 2.2)), (0.1, 0, 2.95), lens=lerp(30, 34, k), focus=None)
    # little shake on the reveal
    if 1.6 < t < 2.2:
        cam.location.z += 0.04 * math.sin(t * 60); cam.location.y += 0.03 * math.cos(t * 50)


def shot2(t, D):
    k = ease(t / D)
    SN.update(t); wave_flag(FS, t)
    hand.rotation_euler = (t * 0.6, 0, 0)
    look(cam, vlerp((-7, -9, 3.2), (-4, 6, 4.5), k), (8, lerp(-2, 1, k), 3.4), lens=30)


def shot3(t, D):
    SN.update(t)
    k = ease(t / D)
    # stamps land one by one
    for i, c in enumerate(CALS):
        t0 = 1.1 + i * 1.35
        kk = (t - t0) / 0.35
        nm = f"x{i}"
        o = bpy.data.objects.get(nm)
        if o is None:
            o = cross(nm, (0.25, -6 + i * 3.0, 1.0), 1.0, 0)
        sc = pop(kk) * 1.0; o.scale = (max(sc, 0.001),) * 3
    yy = lerp(-7.5, 7.0, k)
    look(cam, (6.5, yy - 2.0, 2.4), (0, yy + 0.8, 1.3), lens=32)


def shot4(t, D):
    SN.update(t)
    for i, f in enumerate(SW + RU):
        pose_stand(f)
        sh, el, _ = f["arms"]["L"]; sh.rotation_euler = (0.2, -1.2, 0); el.rotation_euler = (0, -0.4, 0)
        f["body"].location.z = 0.92 * f["s"] + 0.015 * math.sin(t * 6 + i)
    P1.burst(t, 0.4, (6.9, 2.8, 0.9), 1); P2.burst(t, 1.3, (11.1, 2.8, 0.9), -1)
    # the 29 pops out of the snow twice
    for t0 in (3.1, 5.4):
        if t >= t0: pass
    a = (t - 3.1) / 0.5; b = (t - 5.4) / 0.5
    h = -3 + 6.0 * pop(a) if t < 5.0 else -3 + 6.0 * (1 - ease((t - 5.0) / 0.3)) if t < 5.4 else -3 + 6.0 * pop(b)
    CAL4["root"].location.z = h
    CAL4["root"].rotation_euler = (0, 0, -math.pi / 2 + 0.15 * math.sin(t * 3))
    k = ease(t / D)
    look(cam, vlerp((9.4, -15, 4.2), (9.1, -11.5, 3.0), k), (9, 0.5, 1.4), lens=26)


def shot5(t, D):
    SN.update(t); wave_flag(FSc, t)
    for i, c in enumerate(RING):
        a = i / 10 * math.tau + t * 0.25
        c["root"].location = (math.cos(a) * 7, math.sin(a) * 7, 1.6 + 0.15 * math.sin(t * 2 + i))
        c["root"].rotation_euler = (0, 0, a + math.pi)
    CEN["root"].rotation_euler = (0, 0, 0.3 * math.sin(t * 1.3))
    k = ease(t / D)
    look(cam, vlerp((12, -5, 7), (8.5, -2, 4.0), k), (0, 0, 2.4), lens=30)


def shot6(t, D):
    # king at the calendar: 28 -> 29 -> 30 then confetti
    K["root"].location = (2.4, -1.5, 0); K["root"].rotation_euler = (0, 0, math.radians(-18))
    pose_stand(K)
    sh, el, _ = K["arms"]["L"]
    if t < 3.0:
        shr, elr, _ = K["arms"]["R"]; shr.rotation_euler = (-0.15, -0.9, 0); elr.rotation_euler = (0, -1.9, 0)  # hand on chin
        K["head"].rotation_euler = (0.12 * math.sin(t * 2), 0.05, 0.25 * math.sin(t * 1.2))
    else:
        g = ease((t - 3.0) / 0.4)
        sh.rotation_euler = (1.5 * g, -0.5 * g, 0); el.rotation_euler = (0, -0.1, 0)  # sweeps an arm toward the calendar
        K["head"].rotation_euler = (0, 0, 0.5 * g)
    mouth_open(K, 0.6 if 3.0 < t < 4.5 else 0.15 * (1 + math.sin(t * 9)))
    if t < 4.6:
        set_num(CAL, 28); U.data.body = "29"; U.data.materials.clear(); U.data.materials.append(INK)
        flip(CAL, 0 if t < 4.2 else (t - 4.2) / 0.4)
    else:
        set_num(CAL, 29); U.data.body = "30"; U.data.materials.clear(); U.data.materials.append(GLOWRED)
        flip(CAL, 0 if t < 6.8 else (t - 6.8) / 0.8)
    for i, o in enumerate(CF):
        age = t - 7.4 - (i % 12) * 0.04
        if age < 0: o.location = (0, 0, -50); continue
        rr = random.Random(i)
        o.location = (rr.uniform(0.5, 4), rr.uniform(-3, 3), 6.5 - age * rr.uniform(1.2, 2.2))
        o.rotation_euler = (age * rr.uniform(3, 8), age * rr.uniform(2, 6), age * 3)
    k = ease(t / D)
    if t < 7.0:
        look(cam, vlerp((9.0, -4.8, 2.8), (7.6, -3.4, 2.8), ease(t / 7.0)), (0.9, -0.7, 2.3), lens=29)
    else:
        kk = ease((t - 7.0) / 1.5)
        look(cam, vlerp((7.6, -3.4, 2.8), (5.8, -1.4, 3.0), kk), vlerp((0.9, -0.7, 2.3), (0.1, 0, 2.95), kk), lens=lerp(29, 32, kk))


def shot7(t, D):
    set_num(CAL, 30, GLOWRED)
    k = ease(t / D)
    look(cam, vlerp((3.6, 0.3, 3.0), (10.5, 2.4, 3.6), k), (0.1, lerp(0, -0.6, k), 2.95), lens=lerp(36, 28, k))


FN = {1: shot1, 2: shot2, 3: shot3, 4: shot4, 5: shot5, 6: shot6, 7: shot7}[SHOT]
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
