"""Render one shot of the 3D 'Emu War 1932' Reel (toy-diorama look, Cycles).
usage: python3 -I shots.py -- SHOT OUTDIR [fps] [preview]"""
import sys, os, time, math, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector, Euler
from world import *

args = sys.argv[sys.argv.index("--") + 1:]
SHOT = int(args[0]); OUT = args[1]; FPS = int(args[2]) if len(args) > 2 else 12
PREVIEW = len(args) > 3 and args[3] == "preview"
DUR = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "durs.json")))[str(SHOT)]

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


# ------------------------------------------------------------ materials
KHAKI = (0.42, 0.36, 0.2)
EMU_B = mat("emu_body", (0.13, 0.09, 0.06), 0.95)
EMU_B2 = mat("emu_body2", (0.2, 0.14, 0.09), 0.95)
EMU_N = mat("emu_neck", (0.30, 0.34, 0.42), 0.7)
EMU_L = mat("emu_leg", (0.33, 0.31, 0.29), 0.7)
BEAK = mat("beak", (0.12, 0.11, 0.1), 0.4)
GUNM = mat("gunmetal", (0.06, 0.065, 0.07), 0.35, metal=0.8)
WOOD = mat("wood", (0.35, 0.2, 0.09), 0.6)
ARMY = mat("army_green", (0.22, 0.25, 0.13), 0.6)
TIN = mat("tin", (0.62, 0.63, 0.64), 0.35, metal=0.9)
PAPER = mat("paper", (0.95, 0.93, 0.87), 0.6)
WATER = mat("water", (0.12, 0.32, 0.42), 0.05)
SMOKE = mat("smoke", (0.85, 0.85, 0.85), 0.9)
REDM = mat("redsign", (0.85, 0.12, 0.08), 0.4)
WHEAT = [mat("wheat%d" % i, c, 0.8) for i, c in enumerate(((0.78, 0.6, 0.2), (0.68, 0.5, 0.15), (0.86, 0.7, 0.3)))]


def emu(name, loc=(0, 0, -50), s=1.0, shade=0):
    R = empty(name, loc)
    body = empty(name + "_body", (0, 0, 1.05 * s), R)
    bm = EMU_B if shade == 0 else EMU_B2
    ell(name + "_tor", (0, 0, 0), (0.5 * s, 0.32 * s, 0.36 * s), bm, body, seg=16)
    ell(name + "_tail", (-0.42 * s, 0, -0.08 * s), (0.22 * s, 0.26 * s, 0.26 * s), bm, body, rot=(0, 0.5, 0), seg=12)
    neck = empty(name + "_neck", (0.36 * s, 0, 0.12 * s), body)
    ell(name + "_n1", (0.08 * s, 0, 0.28 * s), (0.08 * s, 0.08 * s, 0.32 * s), EMU_N, neck, rot=(0, 0.25, 0), seg=12)
    head = empty(name + "_head", (0.18 * s, 0, 0.62 * s), neck)
    ell(name + "_hd", (0, 0, 0), (0.13 * s, 0.09 * s, 0.09 * s), EMU_N, head, seg=12)
    ell(name + "_bk", (0.14 * s, 0, -0.02 * s), (0.09 * s, 0.035 * s, 0.03 * s), BEAK, head, seg=8)
    for sd in (-1, 1):
        ell(name + f"_ey{sd}", (0.05 * s, 0.07 * sd * s, 0.025 * s), (0.03 * s, 0.02 * s, 0.03 * s), mat("eye_black", (0.02, 0.02, 0.03), 0.15), head, seg=8)
    legs = {}
    for sd, key in ((1, "L"), (-1, "R")):
        hp = empty(name + "_hip" + key, (0.0, 0.13 * sd * s, -0.2 * s), body)
        ell(name + "_th" + key, (0, 0, -0.2 * s), (0.06 * s, 0.06 * s, 0.24 * s), EMU_L, hp, seg=10)
        kn = empty(name + "_kn" + key, (0, 0, -0.42 * s), hp)
        ell(name + "_sh" + key, (0, 0, -0.22 * s), (0.04 * s, 0.04 * s, 0.24 * s), EMU_L, kn, seg=10)
        ell(name + "_ft" + key, (0.08 * s, 0, -0.44 * s), (0.12 * s, 0.06 * s, 0.025 * s), EMU_L, kn, seg=8)
        legs[key] = (hp, kn)
    return dict(root=R, body=body, neck=neck, head=head, legs=legs, s=s)


def emu_run(e, ph, amp=1.0):
    s = e["s"]
    e["body"].location.z = 1.05 * s + abs(math.sin(ph)) * 0.08 * s * amp
    e["body"].rotation_euler = (0, 0.12 * amp, 0)
    e["neck"].rotation_euler = (0, 0.35 * amp + 0.08 * math.sin(ph * 2), 0)
    for key, sg in (("L", 0), ("R", math.pi)):
        hp, kn = e["legs"][key]
        sw = math.sin(ph + sg)
        hp.rotation_euler = (0, -0.75 * amp * sw, 0)
        kn.rotation_euler = (0, max(0.0, 1.3 * amp * math.sin(ph + sg - 1.2)), 0)


def emu_stand(e, t=0.0, peck=0.0, look=0.0):
    s = e["s"]
    e["body"].location.z = 1.05 * s; e["body"].rotation_euler = (0, 0, 0)
    e["neck"].rotation_euler = (0, 1.6 * peck, 0)
    e["head"].rotation_euler = (0, 0, look)
    for key in ("L", "R"):
        hp, kn = e["legs"][key]; hp.rotation_euler = (0, 0, 0); kn.rotation_euler = (0, 0, 0)


def soldier(name, height=1.0, officer=False):
    f = figure(name, skin="light", shirt=KHAKI, shorts=KHAKI, hair=(0.2, 0.13, 0.07), height=height, moustache=officer,
               long_sleeves=True, long_pants=True, socks=KHAKI, shoes=(0.12, 0.08, 0.05))
    s = height; hm = mat("slouch", (0.36, 0.3, 0.17), 0.85)
    cyl(name + "_hbrim", (0, 0, 0.17 * s), 0.36 * s, 0.025 * s, hm, f["head"])
    ell(name + "_hcrown", (0, 0, 0.24 * s), (0.2 * s, 0.2 * s, 0.12 * s), hm, f["head"])
    box(name + "_upbrim", (0, 0.3 * s, 0.25 * s), (0.4 * s, 0.03 * s, 0.16 * s), hm, f["head"], bevel=0.01)
    box(name + "_belt", (0, 0, 0.12 * s), (0.42 * s, 0.52 * s, 0.07 * s), mat("belt", (0.3, 0.2, 0.1), 0.5), f["body"], bevel=0.01)
    if officer:
        for sd in (-1, 1):
            box(name + f"_pip{sd}", (0, 0.25 * sd * s, 0.66 * s), (0.12 * s, 0.1 * s, 0.03 * s), mat("pip", (0.85, 0.65, 0.2), 0.3, metal=0.9), f["body"], bevel=0)
    return f


def farmer(name, shirt, hat=True):
    f = figure(name, skin="tan", shirt=shirt, shorts=(0.25, 0.22, 0.3), hair=(0.25, 0.18, 0.1), long_sleeves=True, long_pants=True,
               hat="straw" if hat else None, moustache=True)
    return f


def lewis_gun(name, loc=(0, 0, -50), parent=None, s=1.0):
    R = empty(name, loc, parent)
    cyl(name + "_jacket", (0.35 * s, 0, 0), 0.07 * s, 0.75 * s, GUNM, R, rot=(0, math.pi / 2, 0), verts=16)
    cyl(name + "_barrel", (0.85 * s, 0, 0), 0.025 * s, 0.35 * s, GUNM, R, rot=(0, math.pi / 2, 0), verts=10)
    box(name + "_recv", (-0.15 * s, 0, 0), (0.4 * s, 0.1 * s, 0.13 * s), GUNM, R, bevel=0.01)
    box(name + "_stock", (-0.5 * s, 0, -0.04 * s), (0.4 * s, 0.07 * s, 0.14 * s), WOOD, R, bevel=0.02)
    drum = cyl(name + "_drum", (-0.08 * s, 0, 0.11 * s), 0.17 * s, 0.06 * s, GUNM, R, verts=24)
    for sd in (-1, 1):
        cyl(name + f"_bip{sd}", (0.6 * s, 0.12 * sd * s, -0.2 * s), 0.012 * s, 0.45 * s, GUNM, R, rot=(0.35 * sd, 0, 0), verts=6)
    return dict(root=R, drum=drum)


def truck(name="truck", loc=(0, 0, 0)):
    R = empty(name, loc)
    ch = empty(name + "_ch", (0, 0, 0), R)
    tire = mat("tire", (0.03, 0.03, 0.03), 0.8)
    box(name + "_hood", (1.55, 0, 1.0), (1.2, 1.2, 0.7), ARMY, ch, bevel=0.1)
    box(name + "_grill", (2.17, 0, 1.0), (0.06, 1.0, 0.6), GUNM, ch, bevel=0.02)
    box(name + "_cab", (0.55, 0, 1.45), (0.9, 1.6, 1.4), ARMY, ch, bevel=0.08)
    box(name + "_win", (1.01, 0, 1.75), (0.03, 1.3, 0.5), mat("glass", (0.2, 0.28, 0.32), 0.05), ch, bevel=0)
    box(name + "_bed", (-1.2, 0, 0.95), (2.6, 1.9, 0.12), WOOD, ch, bevel=0.02)
    for sd in (-1, 1):
        box(name + f"_side{sd}", (-1.2, 0.93 * sd, 1.2), (2.6, 0.06, 0.45), WOOD, ch, bevel=0.01)
        box(name + f"_fend{sd}", (1.5, 0.7 * sd, 0.75), (1.0, 0.3, 0.1), GUNM, ch, rot=(0, -0.15, 0), bevel=0.03)
        ell(name + f"_lamp{sd}", (2.18, 0.45 * sd, 1.1), (0.05, 0.09, 0.09), mat("lens", (1, 0.95, 0.8), 0.05, emit=(1, 0.9, 0.6)), ch)
    box(name + "_back", (-2.47, 0, 1.2), (0.06, 1.9, 0.45), WOOD, ch, bevel=0.01)
    wheels = []
    for i, (x, y) in enumerate(((1.5, 0.85), (1.5, -0.85), (-1.6, 0.85), (-1.6, -0.85))):
        w = empty(f"{name}_w{i}", (x, y, 0.45), R)
        cyl(f"{name}_tire{i}", (0, 0, 0), 0.45, 0.28, tire, w, rot=(math.pi / 2, 0, 0), verts=24)
        cyl(f"{name}_hub{i}", (0, 0.0, 0), 0.2, 0.3, ARMY, w, rot=(math.pi / 2, 0, 0), verts=12)
        wheels.append(w)
    return dict(root=R, ch=ch, wheels=wheels)


def gum_tree(name, loc, s=1.0, rng=random):
    R = empty(name, loc)
    bark = mat("gumbark", (0.78, 0.74, 0.66), 0.8)
    cyl(name + "_trunk", (0, 0, 1.4 * s), 0.14 * s, 2.8 * s, bark, R, rot=(0, rng.uniform(-0.12, 0.12), 0), verts=8)
    cyl(name + "_br", (0.4 * s, 0, 2.6 * s), 0.07 * s, 1.4 * s, bark, R, rot=(0, 0.7, 0), verts=6)
    leaf = mat("gumleaf%d" % rng.randint(0, 1), [(0.25, 0.32, 0.17), (0.32, 0.36, 0.2)][rng.randint(0, 1)], 0.85)
    for k in range(4):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1)
        o = bpy.context.object; o.name = f"{name}_lf{k}"; o.data.materials.append(leaf); o.parent = R
        o.location = (rng.uniform(-0.9, 0.9) * s, rng.uniform(-0.9, 0.9) * s, (3.0 + rng.uniform(0, 1.0)) * s)
        r = rng.uniform(0.7, 1.1) * s; o.scale = (r, r, r * 0.55)
    return R


def farmhouse(name, loc, rot=0.0):
    R = empty(name, loc); R.rotation_euler = (0, 0, rot)
    box(name + "_walls", (0, 0, 1.3), (4.5, 3.2, 2.6), mat("weather", (0.82, 0.76, 0.62), 0.85), R, bevel=0.04)
    for sd in (-1, 1):
        box(name + f"_roof{sd}", (0, 0.95 * sd, 3.0), (5.0, 2.2, 0.08), TIN, R, rot=(0.5 * sd, 0, 0), bevel=0.01)
    box(name + "_gable", (0, 0, 2.8), (4.45, 2.2, 0.6), mat("weather", (0.82, 0.76, 0.62), 0.85), R, bevel=0)
    box(name + "_veranda", (2.7, 0, 2.3), (1.4, 3.6, 0.06), TIN, R, rot=(0, 0.25, 0), bevel=0)
    for dy in (-1.6, 1.6):
        box(name + f"_post{dy}", (3.3, dy, 1.1), (0.1, 0.1, 2.2), WOOD, R, bevel=0)
    box(name + "_door", (2.26, 0, 0.8), (0.05, 0.7, 1.6), mat("door", (0.3, 0.42, 0.32), 0.6), R, bevel=0)
    cyl(name + "_tank", (-1.2, 2.1, 1.0), 0.6, 2.0, TIN, R, verts=20)
    return R


def windmill(name, loc):
    R = empty(name, loc)
    for dx in (-1, 1):
        for dy in (-1, 1):
            cyl(f"{name}_l{dx}{dy}", (0.35 * dx, 0.35 * dy, 3.0), 0.04, 6.2, GUNM, R, rot=(-0.11 * dy, 0.11 * dx, 0), verts=6)
    hub = empty(name + "_hub", (0.25, 0, 6.2), R)
    for k in range(14):
        a = k * math.tau / 14
        box(f"{name}_bl{k}", (0, math.cos(a) * 0.85, math.sin(a) * 0.85), (0.02, 0.22, 1.2), TIN, hub, rot=(a - math.pi / 2, 0.3, 0), bevel=0)
    box(name + "_vane", (-1.1, 0, 6.2), (1.6, 0.03, 0.6), TIN, R, bevel=0)
    return dict(root=R, hub=hub)


def outback(seed=3, x0=-60, x1=160, house_at=None, mills=((70, 30),), dam=None):
    ground(6000)
    rng = random.Random(seed)
    post = mat("post", (0.4, 0.28, 0.17), 0.9)
    for sd in (-1, 1):
        for x in range(x0, x1, 5):
            box(f"post{sd}_{x}", (x, 3.1 * sd, 0.55), (0.12, 0.12, 1.1), post, bevel=0)
        box(f"wire{sd}", ((x0 + x1) / 2, 3.1 * sd, 0.9), (x1 - x0, 0.02, 0.02), GUNM, bevel=0)
        box(f"wire2{sd}", ((x0 + x1) / 2, 3.1 * sd, 0.5), (x1 - x0, 0.02, 0.02), GUNM, bevel=0)
    for i in range(34):
        sd = rng.choice((-1, 1)); x = rng.uniform(x0, x1); y = sd * rng.uniform(16, 80)
        gum_tree(f"gum{i}", (x, y, 0), rng.uniform(1.0, 1.8), rng=rng)
    if house_at:
        farmhouse("farm", house_at, 0.4)
    MILLS = [windmill(f"mill{i}", (x, y, 0)) for i, (x, y) in enumerate(mills)]
    for i in range(10):  # haystacks
        x = rng.uniform(x0 + 20, x1); y = rng.choice((-1, 1)) * rng.uniform(8, 40)
        cyl(f"hay{i}", (x, y, 0.55), 0.6, 1.1, WHEAT[1], rot=(math.pi / 2, 0, rng.uniform(0, 3)), verts=16)
    hm = mat("hill", (0.55, 0.3, 0.16), 0.95); hm2 = mat("hill2", (0.42, 0.36, 0.2), 0.95)
    for i in range(16):
        ell(f"hill{i}", (rng.uniform(x0, x1 + 60), rng.choice((-1, 1)) * rng.uniform(130, 240), -12),
            (rng.uniform(40, 90), rng.uniform(40, 70), rng.uniform(16, 28)), [hm, hm2][i % 2], seg=24)
    if dam:
        cyl("dam", (dam[0], dam[1], 0.09), dam[2], 0.05, WATER, verts=40)
        cyl("dambank", (dam[0], dam[1], 0.0), dam[2] + 0.6, 0.12, mat("mud", (0.35, 0.18, 0.08), 0.9), verts=40)
    set_sun(26, -50, energy=5.0, col=(1.0, 0.84, 0.62), sky_strength=0.17)
    return MILLS


def wheat_patch(name, cx, cy, w, d, n, rng, h=0.9):
    """Fake wheat: clusters of thin golden cones."""
    out = []
    for i in range(n):
        x = cx + rng.uniform(-w / 2, w / 2); y = cy + rng.uniform(-d / 2, d / 2)
        bpy.ops.mesh.primitive_cone_add(vertices=5, radius1=0.09, radius2=0.0, depth=h * rng.uniform(0.8, 1.2), location=(x, y, h / 2))
        o = bpy.context.object; o.name = f"{name}{i}"; o.data.materials.append(WHEAT[i % 3])
        o.rotation_euler = (rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), 0)
        out.append(o)
    return out


def flock(n, rng, name="e"):
    return [emu(f"{name}{i}", s=rng.uniform(0.9, 1.1), shade=i % 2) for i in range(n)]


# ------------------------------------------------------------------ build per shot
rng = random.Random(SHOT * 11)
MILLS = []
if SHOT == 1:
    MILLS = outback(3, house_at=(60, 22, 0))
    WH = wheat_patch("wf", 8, 6, 10, 6, 160, rng) + wheat_patch("wf2", 8, -6, 10, 6, 160, rng)
    EM = flock(26, rng)
    SOL = soldier("sol", 1.0)
    GUN = lewis_gun("gun1", (0, 0, 0))
if SHOT == 2:
    MILLS = outback(4, house_at=(40, -18, 0), mills=((30, 14),))
    WH = wheat_patch("wf", 10, 7, 16, 7, 260, rng) + wheat_patch("wf2", 10, -7, 16, 7, 220, rng)
    EM = flock(22, rng)
if SHOT == 3:
    MILLS = outback(5, house_at=(14, 9, 0), mills=((24, 16),))
    FARM = [farmer("f1", (0.45, 0.25, 0.2)), farmer("f2", (0.3, 0.4, 0.55)), farmer("f3", (0.7, 0.66, 0.55), hat=False)]
    for f in FARM[:2]:
        for sd in (-1, 1):  # WWI medal
            pass
    MEDALS = [cyl(f"medal{i}", (0.2, 0.12, 0.55), 0.05, 0.02, mat("medal", (0.9, 0.7, 0.2), 0.3, metal=1), FARM[i]["body"], rot=(0, math.pi / 2, 0)) for i in range(3)]
    LET = empty("letter", (0, 0, -50))
    box("let_p", (0, 0, 0), (0.02, 0.5, 0.32), PAPER, LET, bevel=0)
    box("let_s", (0.015, 0, 0), (0.01, 0.12, 0.12), REDM, LET, bevel=0)
    WH = wheat_patch("stub", 4, 5, 8, 4, 60, rng, h=0.25)
    EM = flock(6, rng)
if SHOT == 4:
    MILLS = outback(6)
    TR = truck("truck")
    SOLS = [soldier("maj", 1.0, officer=True), soldier("s1", 0.97), soldier("s2", 1.02)]
    GUNS = [lewis_gun("g1"), lewis_gun("g2")]
    CR = [box(f"crate{i}", (0, 0, -50), (0.6, 0.4, 0.35), mat("crate", (0.3, 0.34, 0.18), 0.7), bevel=0.02) for i in range(10)]
if SHOT == 5:
    MILLS = outback(7, mills=((40, -20),))
    WH = wheat_patch("wf", 0, 9, 14, 6, 140, rng) + wheat_patch("wf2", 0, -9, 14, 6, 140, rng)
    EM = flock(30, rng)
if SHOT == 6:
    MILLS = outback(8, x0=-40, x1=260, mills=((80, 25), (170, -30)))
    TR = truck("truck")
    GUNNER = soldier("gunner", 1.0); MAJ = soldier("maj", 1.0, officer=True)
    GUN = lewis_gun("gun6")
    EM = flock(5, rng)
    DUST = [ell(f"dust{i}", (0, 0, -50), (0.4, 0.4, 0.3), mat("dust", (0.55, 0.35, 0.2), 0.95), seg=8) for i in range(14)]
if SHOT == 7:
    MILLS = outback(9, mills=((14, -12),), dam=(10, 0, 5.0))
    EM = flock(40, rng)
    SOL = soldier("s7", 1.0); GUN = lewis_gun("gun7")
    PUFF = [ell(f"puff{i}", (0, 0, -50), (0.3, 0.3, 0.3), SMOKE, seg=10) for i in range(6)]
    SIGN = empty("sign", (0, 0, -50))
    box("sg_bar", (0, 0, 0.25), (0.06, 0.18, 0.6), REDM, SIGN, bevel=0.02)
    ell("sg_dot", (0, 0, -0.2), (0.07, 0.1, 0.1), REDM, SIGN, seg=10)
if SHOT == 8:
    MILLS = outback(10, x0=-60, x1=200)
    TR = truck("truck")
    EM = flock(9, rng)
if SHOT == 9:
    MILLS = outback(11, x0=-80, x1=200, house_at=(30, -26, 0), mills=((50, 30), (110, -40)))
    EM = flock(70, rng)
    WH = wheat_patch("wf", 6, 7, 12, 6, 120, rng)


# ------------------------------------------------------------------ shots
def spin_mills(t):
    for m in MILLS: m["hub"].rotation_euler = (t * 2.2, 0, 0)


def shot1(t, D):
    # hook: a wave of emus charges down the dirt road toward a lone soldier with a Lewis gun
    SOL["root"].location = (3.5, 0.1, 0); SOL["root"].rotation_euler = (0, 0, 0.1)
    pose_stand(SOL); SOL["head"].rotation_euler = (0, 0.1, 0.3 * math.sin(t * 3))
    mouth_open(SOL, min(1, max(0, (t - 1.0) / 0.4)))
    sh, el, _ = SOL["arms"]["R"]; sh.rotation_euler = (-0.2, -1.1, 0); el.rotation_euler = (0, -0.4, 0)
    GUN["root"].location = (4.4, -0.2, 0.45); GUN["root"].rotation_euler = (0, 0, 0.1)
    r2 = random.Random(5)
    for i, e in enumerate(EM):
        lane = r2.uniform(-2.2, 3.6); x0 = 11 + r2.uniform(0, 9) + (i % 6) * 1.4
        sp = r2.uniform(2.6, 3.4)
        x = x0 - sp * t
        e["root"].location = (max(x, 6.0 + i * 0.05), lane + 0.3 * math.sin(t * 2 + i), 0)
        e["root"].rotation_euler = (0, 0, math.pi)
        emu_run(e, t * 13 + i * 1.7)
    spin_mills(t)
    look(cam, vlerp((-1.8, -1.9, 0.9), (-0.6, -1.7, 0.85), ease(t / D)), (10, 0.9, 1.7), lens=24)


def shot2(t, D):
    # 20,000 emus pour into the golden wheat field, the wheat disappears under them
    r2 = random.Random(7)
    for i, e in enumerate(EM):
        sd = 1
        tx = 4 + r2.uniform(0, 14); ty = sd * r2.uniform(4.5, 10)
        arr = 0.3 + i * 0.12
        k = min(1, max(0, (t - arr) / 2.2))
        start = (tx + 30, ty + sd * 10)
        x = lerp(start[0], tx, ease(k)); y = lerp(start[1], ty, ease(k))
        e["root"].location = (x, y, 0)
        e["root"].rotation_euler = (0, 0, math.atan2(ty - start[1], tx - start[0]))
        if k < 1: emu_run(e, t * 12 + i)
        else: emu_stand(e, t, peck=0.5 + 0.5 * math.sin(t * 6 + i))
    for j, w in enumerate(WH):  # stalks get eaten (shrink) where emus arrive
        dmin = min(((w.location.x - e["root"].location.x) ** 2 + (w.location.y - e["root"].location.y) ** 2) for e in EM)
        if dmin < 1.4 and t > 2: w.scale = (1, 1, max(0.15, w.scale.z - 0.08))
    spin_mills(t)
    k = ease(t / D)
    look(cam, vlerp((-2.5, -1.0, 2.2), (0.5, -0.5, 3.0), k), vlerp((9, 5, 0.9), (11, 6, 0.8), k), lens=24)


def shot3(t, D):
    # three farmers (WWI veterans with medals) by the eaten field write a letter; it flies off toward the capital
    for i, f in enumerate(FARM):
        f["root"].location = (2.0 + i * 0.2, -1.2 + i * 1.2, 0); f["root"].rotation_euler = (0, 0, math.radians(200 - i * 12))
        pose_stand(f)
        f["head"].rotation_euler = (0, 0, 0.2 * math.sin(t * 1.5 + i))
    # middle farmer shakes fist at the emus
    sh, el, _ = FARM[0]["arms"]["R"]; sh.rotation_euler = (-2.4, 0, 0); el.rotation_euler = (0.4 * math.sin(t * 12), -0.6, 0)
    mouth_open(FARM[0], 0.5 + 0.5 * math.sin(t * 10))
    # farmer 2 holds the letter, then it flies
    sh2, el2, _ = FARM[1]["arms"]["L"]; sh2.rotation_euler = (0.2, -1.2, 0); el2.rotation_euler = (0, -0.6, 0)
    fl = max(0, t - 3.0)
    base = Vector((2.0 + 0.2 - 0.6, 0.0 + 0.4, 1.4))
    if fl <= 0: LET.location = base
    else:
        LET.location = base + Vector((-6 * fl, 1.5 * fl, 1.8 * fl + 0.4 * math.sin(fl * 5)))
    LET.rotation_euler = (0.3 * math.sin(t * 6), 0, 0.5 + fl * 2)
    for i, e in enumerate(EM):
        e["root"].location = (7 + i * 1.3, 4.5 + (i % 3) * 1.2, 0); e["root"].rotation_euler = (0, 0, math.pi + 0.3 * i)
        emu_stand(e, t, peck=0.5 + 0.5 * math.sin(t * 5 + i))
    spin_mills(t)
    k = ease(t / D)
    look(cam, vlerp((-4.0, 0.8, 1.9), (-3.0, 0.4, 2.3), k), vlerp((3, 0.6, 1.5), (2.5, 0.8, 2.2), k), lens=28)


def shot4(t, D):
    # army truck rolls in; Major Meredith + 2 soldiers hop out; 2 Lewis guns appear; ammo crates stack up (10,000 rounds)
    k = ease(t / 2.0)
    TR["root"].location = (lerp(-7, 0, k), 0, 0)
    for w in TR["wheels"]: w.rotation_euler = (0, -lerp(-7, 0, k) / 0.45, 0)
    TR["ch"].location.z = 0.03 * math.sin(t * 25) * (1 - k)
    for i, s in enumerate(SOLS):
        a = ease((t - 2.0 - i * 0.35) / 0.5)
        s["root"].location = (lerp(-1.0, 1.0 + i * 0.9, a), lerp(0, -2.0 - (i % 2) * 0.3, a), 0.0 + 1.0 * (1 - a) * (1 if t > 2.0 + i * 0.35 else 50))
        if t < 2.0 + i * 0.35: s["root"].location = (0, 0, -50)
        s["root"].rotation_euler = (0, 0, -0.5 * math.pi + 0.35)
        pose_stand(s)
        if i == 0 and t > 3:  # major salutes
            sh, el, _ = s["arms"]["R"]; sh.rotation_euler = (-1.8, -0.5, 0); el.rotation_euler = (0, -1.9, 0)
    for j, g in enumerate(GUNS):
        a = pop((t - 3.0 - j * 0.3) / 0.4)
        g["root"].location = (1.8 + j * 1.6, -3.6, 0.35) if t > 3.0 + j * 0.3 else (0, 0, -50)
        g["root"].scale = (max(a, 0.001),) * 3; g["root"].rotation_euler = (0, 0, -0.4)
    for c, o in enumerate(CR):
        a = pop((t - 3.6 - c * 0.15) / 0.3)
        if t < 3.6 + c * 0.15: o.location = (0, 0, -50); continue
        o.location = (-0.8 + (c % 3) * 0.65, -3.4 - 0.0 * (c // 6), 0.18 + 0.36 * (c // 3)); o.scale = (max(a, 0.001),) * 3
    spin_mills(t)
    kk = ease(t / D)
    look(cam, vlerp((5.0, -9.5, 2.4), (4.2, -8.0, 2.2), kk), (0.5, -1.2, 1.2), lens=26)


def shot5(t, D):
    # a big emu herd splits into small groups that scatter in every direction
    r2 = random.Random(3)
    for i, e in enumerate(EM):
        g = i % 6; ang = g * math.tau / 6 + 0.3
        c0 = Vector((0, 0, 0)) + Vector((r2.uniform(-2.5, 2.5), r2.uniform(-2.5, 2.5), 0))
        k = max(0, t - 1.4)
        d = Vector((math.cos(ang), math.sin(ang), 0))
        p = c0 + d * (k * 1.7)
        e["root"].location = p
        if k > 0:
            e["root"].rotation_euler = (0, 0, ang); emu_run(e, t * 13 + i)
        else:
            e["root"].rotation_euler = (0, 0, r2.uniform(0, 6.28)); emu_stand(e, t, look=0.4 * math.sin(t * 3 + i))
    spin_mills(t)
    k = ease(t / D)
    look(cam, vlerp((-7.5, -7.5, 7.5), (-9, -9, 10), k), (0.5, 0.5, 0.4), lens=24)


def shot6(t, D):
    # Lewis gun mounted on the truck; the truck bounces so hard on the bumpy track the gunner can't aim
    x = -6 + 7.0 * t
    TR["root"].location = (x, 0, 0)
    for w in TR["wheels"]: w.rotation_euler = (0, -x / 0.45, 0)
    TR["ch"].location.z = 0.18 * abs(math.sin(t * 9)) + 0.08 * abs(math.sin(t * 23))
    TR["ch"].rotation_euler = (0.08 * math.sin(t * 7), 0.06 * math.sin(t * 11), 0)
    GUNNER["root"].parent = TR["ch"]; GUNNER["root"].location = (-1.4, 0.0, 1.0 + 0.15 * abs(math.sin(t * 9 + 0.6)))
    GUNNER["root"].rotation_euler = (0.15 * math.sin(t * 8), 0, 0.0)
    pose_stand(GUNNER); mouth_open(GUNNER, 0.6 + 0.4 * math.sin(t * 9))
    for key in ("L", "R"):
        sh, el, _ = GUNNER["arms"][key]; sh.rotation_euler = (0.3 * math.sin(t * 9), -1.2, 0); el.rotation_euler = (0, -0.3, 0)
    GUNNER["head"].rotation_euler = (0.2 * math.sin(t * 10), 0, 0)
    GUN["root"].parent = TR["ch"]; GUN["root"].location = (-0.6, 0, 1.75); GUN["root"].rotation_euler = (0.25 * math.sin(t * 13), 0.2 * math.sin(t * 9), 0.3 * math.sin(t * 7))
    MAJ["root"].parent = TR["ch"]; MAJ["root"].location = (0.55, 0.3, 0.45); MAJ["root"].rotation_euler = (0, 0, 0)
    pose_sit(MAJ); MAJ["head"].rotation_euler = (0, 0, 0.4 * math.sin(t * 4))
    for i, e in enumerate(EM):
        e["root"].location = (x + 3.4 + i * 0.85 + 0.3 * math.sin(t * 2 + i), (i - 2) * 0.9 + 0.5 * math.sin(t * 3 + i), 0)
        e["root"].rotation_euler = (0, 0, 0.2 * math.sin(t * 2 + i)); emu_run(e, t * 15 + i)
    for i, dd in enumerate(DUST):
        age = (t * 4 + i * 0.25) % 3.5
        sx = x - 2.8 - age * 1.2
        dd.location = (sx + 0.3 * math.sin(i), 0.9 * ((i % 3) - 1), 0.3 + age * 0.35)
        sc = 0.3 + age * 0.35; dd.scale = (sc, sc, sc * 0.8)
    spin_mills(t)
    look(cam, (x + 1.0, -13.0, 4.6), (x + 1.8, 0, 1.2), lens=18)


PUNCH = 5.45  # gun jams
def shot7(t, D):
    # more than 1,000 emus come to the water dam; the soldier aims... and the gun jams (puff + red "!")
    r2 = random.Random(9)
    for i, e in enumerate(EM):
        ang = r2.uniform(-1.5, 1.5) + math.pi
        R0 = 5.6 + r2.uniform(0, 3.5)
        tgt = Vector((10 + R0 * math.cos(ang + math.pi), R0 * math.sin(ang + math.pi), 0))
        start = tgt + Vector((25, r2.uniform(-12, 12), 0))
        k = min(1, max(0, (t - r2.uniform(0, 1.6)) / 2.0))
        p = start.lerp(tgt, ease(k)); e["root"].location = p
        if t < PUNCH + 0.3:
            e["root"].rotation_euler = (0, 0, math.atan2(tgt.y - start.y, tgt.x - start.x))
            if k < 1: emu_run(e, t * 12 + i)
            else: emu_stand(e, t, peck=0.6 + 0.4 * math.sin(t * 4 + i))
        else:  # after the jam they turn, look, and trot off
            a = min(1, (t - PUNCH - 0.3) / 0.6)
            e["root"].rotation_euler = (0, 0, math.atan2(tgt.y - start.y, tgt.x - start.x) + math.pi * a)
            e["root"].location = p + Vector((max(0, t - PUNCH - 0.8) * 4.5, 0, 0))
            emu_run(e, t * 12 + i, amp=a)
    SOL["root"].location = (3.0, -2.0, 0); SOL["root"].rotation_euler = (0, 0, 0.2)
    pose_stand(SOL)
    # kneel behind gun
    SOL["body"].location.z = 0.92 - 0.35
    GUN["root"].location = (3.9, -1.8, 0.42); GUN["root"].rotation_euler = (0, 0, 0.2)
    sh, el, _ = SOL["arms"]["R"]
    if t < PUNCH:
        sh.rotation_euler = (0, -1.3, 0); el.rotation_euler = (0, -0.2, 0)
    else:  # scratch head in confusion
        sh.rotation_euler = (-2.6, -0.3, 0); el.rotation_euler = (0.4 * math.sin(t * 14), -1.6, 0)
        mouth_open(SOL, 1.0)
    for i, p in enumerate(PUFF):
        age = t - PUNCH - i * 0.06
        if age < 0: p.location = (0, 0, -50); continue
        p.location = (4.5 + age * 0.6, -1.6 + 0.2 * math.sin(i * 2), 0.55 + age * 0.9 + i * 0.05)
        sc = 0.04 + min(age, 1.0) * 0.1; p.scale = (sc,) * 3
    a = pop((t - PUNCH - 0.1) / 0.35)
    SIGN.location = (3.9, -1.9, 1.9) if t > PUNCH else (0, 0, -50); SIGN.scale = (max(a, 0.001) * 0.6,) * 3
    SIGN.rotation_euler = (0, 0, -0.4)
    spin_mills(t)
    k = ease(t / D)
    look(cam, vlerp((-1.2, -4.0, 2.3), (0.2, -3.6, 2.1), k), (7.5, -0.6, 0.9), lens=24)
    if PUNCH < t < PUNCH + 0.45:
        cam.location.z += 0.05 * math.sin(t * 60); cam.location.y += 0.04 * math.cos(t * 47)


def shot8(t, D):
    # army truck drives home; a line of emus stands on the field watching, chests out like tanks
    x = 0 - 6.0 * max(0, t - 0.6)
    TR["root"].location = (x, 0, 0); TR["root"].rotation_euler = (0, 0, math.pi)
    for w in TR["wheels"]: w.rotation_euler = (0, x / 0.45, 0)
    TR["ch"].location.z = 0.03 * math.sin(t * 25)
    for i, e in enumerate(EM):
        e["root"].location = (6 + (i % 3) * 0.3, -2.4 - i * 0.6, 0); e["root"].rotation_euler = (0, 0, math.pi + 0.25)
        emu_stand(e, t, look=0.2 * math.sin(t * 2 + i))
        e["body"].rotation_euler = (0, -0.12, 0); e["neck"].rotation_euler = (0, -0.2, 0)
        a = ease((t - 2.5 - i * 0.08) / 0.4)
        e["root"].location.x -= 0.8 * a  # one step forward together
    spin_mills(t)
    k = ease(t / D)
    look(cam, vlerp((13.5, -10.5, 2.4), (12.5, -9.5, 2.6), k), vlerp((2, -1.5, 1.0), (-2, -1.0, 1.0), k), lens=24)


def shot9(t, D):
    # payoff: crane up over the outback; emus everywhere, running free across the wheat towards the horizon
    r2 = random.Random(21)
    for i, e in enumerate(EM):
        x0 = r2.uniform(-10, 60); y0 = r2.uniform(-30, 30)
        sp = r2.uniform(2.5, 5.0) if i % 3 else 0
        e["root"].location = (x0 + sp * t, y0, 0); e["root"].rotation_euler = (0, 0, 0.1 * math.sin(i))
        if sp: emu_run(e, t * 11 + i)
        else: emu_stand(e, t, peck=0.5 + 0.5 * math.sin(t * 3 + i))
    spin_mills(t)
    k = ease(t / D)
    look(cam, vlerp((-6, -6, 2.2), (-14, -12, 16), k), vlerp((6, 0, 1.4), (20, 0, 0), k), lens=24)


FN = {1: shot1, 2: shot2, 3: shot3, 4: shot4, 5: shot5, 6: shot6, 7: shot7, 8: shot8, 9: shot9}[SHOT]
cam.data.shift_y = 0.06
od = os.path.join(OUT, f"s{SHOT}"); os.makedirs(od, exist_ok=True)
nfr = int(round(DUR * FPS))
frames = range(nfr) if not PREVIEW else [0, nfr // 2, nfr - 1]
T0 = time.time()
for fi in frames:
    path = os.path.join(od, f"{fi + 1:04d}.jpg")
    if os.path.exists(path) and not PREVIEW: continue
    FN(fi / FPS, DUR)
    bpy.context.view_layer.update()
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
print(f"SHOT {SHOT} done {len(frames)} frames in {time.time() - T0:.0f}s")
