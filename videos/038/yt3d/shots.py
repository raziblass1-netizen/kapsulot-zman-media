"""Render one shot of the 3D 'war saved the Leaning Tower of Pisa' short (toy-diorama look, Cycles).
usage: python3.11 shots.py -- SHOT OUTDIR [fps] [preview]"""
import sys, os, time, math, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector, Euler
from world import *

args = sys.argv[sys.argv.index("--") + 1:]
SHOT = int(args[0]); OUT = args[1]; FPS = int(args[2]) if len(args) > 2 else 10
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


def area(name, loc, target, energy, size=4, col=(1, 0.95, 0.85)):
    bpy.ops.object.light_add(type="AREA", location=loc); L = bpy.context.object; L.name = name
    L.data.energy = energy; L.data.size = size; L.data.color = col
    d = Vector(target) - Vector(loc); L.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    try: L.visible_camera = False
    except Exception: pass
    return L


# ------------------------------------------------------------ materials
MARBLE = mat("marble", (0.93, 0.91, 0.85), 0.35)
MARBLE_D = mat("marble_d", (0.55, 0.52, 0.47), 0.5)
MARBLE_S = mat("marble_s", (0.78, 0.76, 0.70), 0.4)
TERRA = mat("terra", (0.62, 0.25, 0.12), 0.8)
LAWN = mat("lawn", (0.16, 0.32, 0.07), 0.9)
CYP = mat("cypress", (0.06, 0.16, 0.06), 0.85)
STONE = mat("wallstone", (0.72, 0.62, 0.48), 0.9)
WOOD = mat("scaffold", (0.5, 0.33, 0.16), 0.8)
BRONZE = mat("bell", (0.75, 0.5, 0.2), 0.3, metal=1.0)

R0 = 1.0          # tower radius
H_GROUND = 1.4    # ground floor
H_LVL = 0.72      # arcade floors
N_ARC = 6


def level(name, z, h, r, parent, ncol=16, blind=False, mcol=MARBLE):
    """One tower storey: dark core + ring of columns + ledge; origin at its base."""
    L = empty(name, (0, 0, z), parent)
    cyl(name + "_core", (0, 0, h / 2), r * (0.93 if blind else 0.8), h, MARBLE_S if not blind else mcol, L, verts=40)
    if not blind:
        cyl(name + "_dark", (0, 0, h * 0.45), r * 0.79, h * 0.8, MARBLE_D, L, verts=40)
    for i in range(ncol):
        a = i / ncol * math.tau
        cyl(name + f"_c{i}", (math.cos(a) * r * 0.97, math.sin(a) * r * 0.97, h * 0.42), 0.045 * r / R0 * (1.3 if blind else 1), h * 0.84, mcol, L, verts=10)
    cyl(name + "_top", (0, 0, h * 0.92), r * 1.07, h * 0.16, mcol, L, verts=48)
    cyl(name + "_floor", (0, 0, 0.03), r * 1.1, 0.06, mcol, L, verts=48)
    return L


def tower(name="tower", nlev=8, loc=(0, 0, 0)):
    """Returns root (pivot at base centre) and list of storey empties (index 0 = ground)."""
    R = empty(name, loc)
    lv = [level(name + "_g", 0.0, H_GROUND, R0, R, ncol=15, blind=True)]
    z = H_GROUND
    for i in range(N_ARC):
        lv.append(level(name + f"_a{i}", z, H_LVL, R0, R)); z += H_LVL
    B = level(name + "_bell", z, H_LVL * 0.95, R0 * 0.66, R, ncol=12)
    cyl(name + "_roof", (0, 0, H_LVL * 0.95 + 0.06), R0 * 0.7, 0.08, MARBLE, B, verts=40)
    for i in range(3):
        a = i * 2.1
        ell(name + f"_bellb{i}", (math.cos(a) * 0.4, math.sin(a) * 0.4, H_LVL * 0.45), (0.09, 0.09, 0.12), BRONZE, B, seg=12)
    lv.append(B)
    for i, l in enumerate(lv):
        if i >= nlev: l.scale = (0.001,) * 3; l.location.z = -50
    return R, lv


def cypress(name, loc, s=1.0):
    R = empty(name, loc)
    cyl(name + "_t", (0, 0, 0.3 * s), 0.08 * s, 0.6 * s, mat("bark", (0.3, 0.2, 0.1), 0.9), R, verts=8)
    ell(name + "_f", (0, 0, 2.0 * s), (0.45 * s, 0.45 * s, 1.9 * s), CYP, R, seg=14)
    return R


def lawn(size=3000):
    bpy.ops.mesh.primitive_plane_add(size=size); g = bpy.context.object; g.name = "lawn"
    m = bpy.data.materials.new("lawnmat"); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; Lk = nt.links; b = N.get("Principled BSDF")
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.4; nz.inputs["Detail"].default_value = 6
    cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.07, 0.17, 0.03, 1); cr.color_ramp.elements[1].color = (0.2, 0.3, 0.06, 1)
    Lk.new(nz.outputs["Fac"], cr.inputs[0]); Lk.new(cr.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.95
    g.data.materials.append(m)
    return g


def cathedral(loc):
    R = empty("duomo", loc)
    box("d_nave", (0, 0, 1.6), (9, 2.6, 3.2), MARBLE, R, bevel=0.05)
    for z in (0.6, 1.2, 1.8, 2.4):
        box(f"d_str{z}", (0, 0, z), (9.04, 2.64, 0.08), MARBLE_D, R, bevel=0)
    for side in (-1, 1):
        box(f"d_roof{side}", (0, 0.6 * side, 3.55), (9.2, 1.5, 0.1), mat("leadroof", (0.45, 0.47, 0.5), 0.5), R, rot=(0.6 * side, 0, 0), bevel=0.02)
        box(f"d_aisle{side}", (0, 2.0 * side, 1.0), (9, 1.4, 2.0), MARBLE, R, bevel=0.04)
    box("d_tr", (-1.0, 0, 1.6), (2.2, 7.0, 3.2), MARBLE, R, bevel=0.05)
    cyl("d_drum", (-1.0, 0, 3.7), 0.9, 1.0, MARBLE, R, verts=24)
    ell("d_dome", (-1.0, 0, 4.2), (0.95, 0.95, 0.9), mat("leadroof", (0.45, 0.47, 0.5), 0.5), R, seg=24)
    box("d_facade", (4.6, 0, 2.0), (0.3, 3.2, 4.0), MARBLE, R, bevel=0.03)
    for zz in (2.2, 2.9, 3.5):
        for yy in range(-3, 4):
            cyl(f"d_fc{zz}{yy}", (4.78, yy * 0.42, zz), 0.04, 0.5, MARBLE_S, R, verts=8)
    return R


def baptistery(loc):
    R = empty("bapt", loc)
    cyl("b_base", (0, 0, 1.2), 2.2, 2.4, MARBLE, R, verts=48)
    cyl("b_mid", (0, 0, 2.8), 2.0, 0.9, MARBLE_S, R, verts=48)
    ell("b_dome", (0, 0, 3.2), (1.8, 1.8, 1.7), mat("domeroof", (0.62, 0.35, 0.22), 0.7), R, seg=32)
    ell("b_dome2", (0, 0, 4.7), (0.5, 0.5, 0.5), MARBLE, R, seg=16)
    return R


def city_wall(x0, x1, y):
    for x in range(int(x0), int(x1), 2):
        box(f"wall{x}_{y}", (x, y, 1.6), (2.0, 0.8, 3.2), STONE, bevel=0.02)
        box(f"merlon{x}_{y}", (x + 0.5, y, 3.45), (0.6, 0.8, 0.5), STONE, bevel=0.02)


def piazza(seed=4, tower_loc=(0, 0, 0)):
    lawn()
    rng = random.Random(seed)
    cathedral((-7.0, -7.5, 0))
    baptistery((-22, -8, 0))
    city_wall(-40, 30, 16)
    city_wall(-40, 30, -22)
    path = mat("path", (0.75, 0.68, 0.55), 0.9)
    box("path1", (-6, -3.0, 0.01), (40, 1.4, 0.02), path, bevel=0)
    # town roofs beyond the wall
    cols = [(0.85, 0.75, 0.6), (0.9, 0.82, 0.68), (0.8, 0.6, 0.45), (0.92, 0.88, 0.78)]
    for i in range(26):
        house(f"h{i}", (rng.uniform(-60, 40), rng.choice((1, -1)) * rng.uniform(22, 45), 0), rng.uniform(0, 3), cols[i % 4])
    for i in range(40):
        cypress(f"cy{i}", (rng.uniform(-70, 60), rng.choice((1, -1)) * rng.uniform(18, 70), 0), rng.uniform(0.9, 1.6))
    for i in range(18):
        tree(f"tr{i}", (rng.uniform(-70, 60), rng.choice((1, -1)) * rng.uniform(25, 80), 0), rng.uniform(1.0, 1.7), rng=rng)
    hm = mat("tuscan_hill", (0.36, 0.40, 0.2), 0.95); hm2 = mat("tuscan_hill2", (0.42, 0.38, 0.22), 0.95)
    for i in range(16):
        ell(f"hill{i}", (rng.uniform(-200, 160), rng.choice((1, -1)) * rng.uniform(110, 220), -12),
            (rng.uniform(45, 90), rng.uniform(40, 70), rng.uniform(20, 34)), hm if i % 2 else hm2, seg=32)
    rock = mat("pebble", (0.6, 0.58, 0.52), 0.9)
    fl = [mat(f"fl{i}", c, 0.5) for i, c in enumerate(((0.95, 0.85, 0.2), (0.9, 0.3, 0.4), (0.95, 0.95, 0.95)))]
    for i in range(50):
        x, y = rng.uniform(-6, 14), rng.uniform(-6, 8)
        if math.hypot(x - tower_loc[0], y - tower_loc[1]) < 2.0: continue
        if rng.random() < 0.4: ell(f"rk{i}", (x, y, 0.02), (rng.uniform(0.05, 0.15),) * 2 + (0.05,), rock, seg=8)
        else: ell(f"fl{i}", (x, y, 0.05), (0.05, 0.05, 0.04), fl[i % 3], seg=8)


def flag(name, loc, cross_red_on_white, h=4.0):
    """Pisa = white cross on red; Genoa = red cross on white. Returns cloth empty for waving."""
    R = empty(name, loc)
    cyl(name + "_pole", (0, 0, h / 2), 0.05, h, WOOD, R, verts=8)
    cl = empty(name + "_cloth", (0, 0, h - 0.5), R)
    bg = mat("white_cl", (0.95, 0.95, 0.92), 0.7) if cross_red_on_white else mat("red_cl", (0.7, 0.05, 0.05), 0.7)
    fg = mat("red_cl", (0.7, 0.05, 0.05), 0.7) if cross_red_on_white else mat("white_cl", (0.95, 0.95, 0.92), 0.7)
    pieces = []
    for j in range(6):
        p = empty(name + f"_seg{j}", (0.05 + j * 0.25, 0, 0), cl)
        box(name + f"_bg{j}", (0.125, 0, 0), (0.25, 0.03, 0.9), bg, p, bevel=0)
        if j in (2, 3) or True:
            pass
        pieces.append(p)
    # cross: vertical bar on segments 2/3 boundary, horizontal through all
    for j, p in enumerate(pieces):
        box(name + f"_h{j}", (0.125, 0.02, 0), (0.25, 0.01, 0.18), fg, p, bevel=0)
        if j == 2: box(name + "_v", (0.2, 0.02, 0), (0.18, 0.01, 0.9), fg, p, bevel=0)
    return R, pieces


def worker(name, shirt):
    return figure(name, skin="tan", shirt=shirt, shorts=(0.3, 0.25, 0.2), hair=(0.15, 0.1, 0.06), height=0.55,
                  moustache=True, hat="flatcap", long_sleeves=True, long_pants=True)


def scaffold(name, r, h, parent=None):
    R = empty(name, (0, 0, 0), parent)
    for i in range(8):
        a = i / 8 * math.tau + 0.2
        cyl(name + f"_p{i}", (math.cos(a) * (r + 0.35), math.sin(a) * (r + 0.35), h / 2), 0.03, h, WOOD, R, verts=6)
    for z in [0.7 * k for k in range(1, int(h / 0.7) + 1)]:
        torus(name + f"_r{z:.1f}", (0, 0, z), r + 0.35, 0.025, WOOD, R)
    return R


# ------------------------------------------------------------------ build
TILT_REAL = 5.5
if SHOT in (1, 5):
    piazza(4)
    TW, LV = tower()
    if SHOT == 1:
        set_sun(14, -40, energy=4.0, col=(1.0, 0.7, 0.45), sky_strength=0.12)
        TW.rotation_euler = (math.radians(TILT_REAL), 0, 0)
    else:
        set_sun(8, -30, energy=3.6, col=(1.0, 0.6, 0.35), sky_strength=0.1)
        TW.rotation_euler = (math.radians(TILT_REAL), 0, 0)
        TOUR = []
        cols = [(0.85, 0.2, 0.2), (0.2, 0.45, 0.85), (0.95, 0.8, 0.2), (0.3, 0.7, 0.35), (0.9, 0.9, 0.9)]
        for i in range(7):
            f = figure(f"tour{i}", skin=["light", "tan", "pale", "dark"][i % 4], shirt=cols[i % 5], shorts=(0.15, 0.2, 0.35),
                       hair=(0.1, 0.07, 0.05), height=0.5, moustache=(i % 3 == 0), hat=("straw" if i % 2 else None))
            TOUR.append(f)
if SHOT == 2:
    piazza(4)
    set_sun(30, -60, energy=4.5, col=(1.0, 0.88, 0.7), sky_strength=0.15)
    TW, LV = tower(nlev=0)
    SC = scaffold("sc", R0, 3.6)
    WK = [worker(f"wk{i}", c) for i, c in enumerate(((0.75, 0.7, 0.6), (0.55, 0.3, 0.2), (0.35, 0.4, 0.55), (0.7, 0.55, 0.3)))]
    BLOCKS = [box(f"blk{i}", (0, 0, -50), (0.35, 0.22, 0.18), MARBLE, bevel=0.02) for i in range(8)]
if SHOT == 3:
    piazza(4)
    TW, LV = tower(nlev=4)
    TW.rotation_euler = (math.radians(3.5), 0, 0)
    SC = scaffold("sc", R0, 3.6)
    FP, FPP = flag("pisa", (3.8, 2.0, 0), False, h=3.6)
    FG, FGP = flag("genoa", (3.8, -2.0, 0), True, h=3.6)
    FG.rotation_euler = (0, 0, math.pi)
    BUSH = [ell(f"bush{i}", (math.cos(i * 0.9) * (1.6 + 0.3 * (i % 3)), math.sin(i * 0.9) * (1.6 + 0.3 * (i % 3)), 0.0), (0.001,) * 3, mat("bush", (0.12, 0.3, 0.06), 0.9), seg=12) for i in range(14)]
    for i, (dx, dy) in enumerate(((1.6, 0.8), (1.9, -0.6), (2.3, 0.2))):
        box(f"tool{i}", (dx, dy, 0.05), (0.6, 0.05, 0.05), WOOD, rot=(0, 0, i), bevel=0)
    box("stack", (2.4, 1.4, 0.15), (0.5, 0.5, 0.3), MARBLE, bevel=0.02)
if SHOT == 4:
    # cut-away diorama: soil layers under the 3-storey stump, on a dark stage with warm light
    set_sun(25, -60, energy=0.6, col=(1.0, 0.85, 0.7), sky_strength=0.02)
    box("stage", (0, 0, -3.9), (30, 30, 0.2), mat("stage", (0.05, 0.05, 0.06), 0.6), bevel=0)
    BASE = empty("base", (0, 0, 0))
    box("turf", (0, 0, -0.08), (6, 6, 0.16), LAWN, BASE, bevel=0.02)
    SOIL = []
    layers = [("sand", (0.78, 0.62, 0.38), 0.8), ("clay", (0.45, 0.3, 0.18), 1.2), ("shells", (0.62, 0.55, 0.45), 0.6), ("clay2", (0.33, 0.22, 0.14), 1.0)]
    z = -0.16
    for nm, c, hh in layers:
        o = box("soil_" + nm, (0, 0, z - hh / 2), (6, 6, hh), mat("soil_" + nm, c, 0.95), bevel=0.02)
        SOIL.append((o, z, hh)); z -= hh
    POCK = []
    rr = random.Random(3)
    for i in range(36):
        lay = SOIL[1 + (i % 3)]
        POCK.append((ell(f"pocket{i}", (3.0, rr.uniform(-2.6, 2.6), lay[1] - rr.uniform(0.15, lay[2] - 0.15)), (0.06, 0.12, 0.09), mat("pocket", (0.08, 0.05, 0.03), 0.9), seg=10), i))
    TW, LV = tower(nlev=4)
    TW.rotation_euler = (math.radians(3.5), 0, 0)
    GH, GLV = tower("ghost")
    gm = bpy.data.materials.new("ghostm"); gm.use_nodes = True
    gb = gm.node_tree.nodes.get("Principled BSDF"); gb.inputs["Base Color"].default_value = (0.9, 0.15, 0.1, 1)
    gb.inputs["Emission Color"].default_value = (1, 0.2, 0.1, 1); gb.inputs["Emission Strength"].default_value = 1.5
    gb.inputs["Alpha"].default_value = 0.0
    for o in bpy.data.objects:
        if o.name.startswith("ghost") and o.type == "MESH":
            o.data.materials.clear(); o.data.materials.append(gm)
            try: o.visible_shadow = False
            except Exception: pass
    area("key4", (7, -5, 6), (0, 0, 0), 1400, 5, (1, 0.85, 0.65))
    area("rim4", (-6, 4, 5), (0, 0, 2), 700, 4, (0.6, 0.75, 1.0))
    area("front4", (9, 2, -1), (3, 0, -1.5), 500, 5, (1, 0.9, 0.8))


def stand_pose_t(f, t, ph=0.0):
    pose_stand(f); f["head"].rotation_euler = (0, 0, 0.2 * math.sin(t * 1.3 + ph))


# ------------------------------------------------------------------ shots
def shot1(t, D):
    # hook: low angle on the leaning tower at golden hour, it creaks a little further, camera pushes in
    wob = 0.6 * math.sin(t * 7) * max(0, 1 - abs(t - 1.6) / 1.2)
    TW.rotation_euler = (math.radians(TILT_REAL + 1.2 * ease(t / D) + wob), 0, 0)
    k = ease(t / D)
    look(cam, vlerp((-15.0, 9.8, 1.0), (-11.5, 7.5, 1.3), k), (0, 0, 4.4), lens=26)
    cam.rotation_euler.rotate_axis("Z", 0)


def shot2(t, D):
    # 1173: tower rises storey by storey with workers; after storey 3 it starts to lean
    for i in range(4):
        a = pop((t - 0.4 - i * 1.1) / 0.6)
        l = LV[i]
        if a <= 0: l.location.z = -50; l.scale = (0.001,) * 3; continue
        z0 = 0 if i == 0 else H_GROUND + (i - 1) * H_LVL
        l.location.z = z0 + 0.6 * (1 - min(1, a)); l.scale = (1, 1, max(a, 0.001))
    tilt = 4.0 * ease((t - 5.0) / 2.5)
    TW.rotation_euler = (math.radians(tilt), 0, 0)
    SC.rotation_euler = (math.radians(tilt * 0.6), 0, 0)
    for i, w in enumerate(WK):
        a = i / 4 * math.tau + 0.6
        w["root"].location = (math.cos(a) * 2.2, math.sin(a) * 2.2, 0)
        w["root"].rotation_euler = (0, 0, a + math.pi)
        if i % 2 == 0:
            pose_stand(w); sh, el, _ = w["arms"]["R"]; sh.rotation_euler = (0, -1.4 - 0.5 * abs(math.sin(t * 6 + i)), 0); el.rotation_euler = (0, -0.6, 0)
        else:
            pose_run(w, t * 8 + i, amp=0.35)
            w["root"].location = (math.cos(a + 0.25 * math.sin(t * 1.5 + i)) * 2.4, math.sin(a + 0.25 * math.sin(t * 1.5 + i)) * 2.4, 0)
        if t > 5.4:  # everyone looks up, surprised
            pose_stand(w); w["head"].rotation_euler = (0, -0.5, 0); mouth_open(w, 1.0)
            for key, sg in (("L", 1), ("R", -1)):
                sh, el, _ = w["arms"][key]; sh.rotation_euler = (2.4 * sg, 0, 0); el.rotation_euler = (0.3 * sg, 0, 0)
    for i, b in enumerate(BLOCKS):
        a = i / 8 * math.tau
        b.location = (math.cos(a) * 3.2, math.sin(a) * 3.2, 0.09 + 0.18 * (i % 2)); b.rotation_euler = (0, 0, a)
    k = ease(t / D)
    look(cam, vlerp((9.5, 6.0, 2.4), (8.0, 3.0, 3.4), k), (0, 0, 1.6 + 0.6 * k), lens=28)


def shot3(t, D):
    # war Pisa vs Genoa: flags wave, years fly by (day/night cycle), bushes grow around the abandoned stump
    cyc = t / D * 3.0  # three day/night cycles
    ph = (cyc % 1.0)
    sp = math.sin(ph * math.pi)
    set_sun(8 + 52 * sp, -100 + ph * 160, energy=2.2 + 2.4 * sp,
            col=(1.0, 0.62 + 0.28 * sp, 0.4 + 0.42 * sp), sky_strength=0.07 + 0.09 * sp)
    for pieces in (FPP, FGP):
        for j, p in enumerate(pieces):
            p.rotation_euler = (0, 0, 0.25 * math.sin(t * 6 - j * 0.9) * (j > 0))
    for i, b in enumerate(BUSH):
        g = ease((t - 1.0 - i * 0.25) / 1.5) * (0.35 + 0.1 * (i % 3))
        b.scale = (max(g, 0.001),) * 2 + (max(g * 0.8, 0.001),)
    k = ease(t / D)
    look(cam, vlerp((11.5, -2.0, 2.4), (10.0, 1.5, 2.8), k), (0, 0, 2.2), lens=24)


PUNCH = 4.2  # "without the pause it would have collapsed"
def shot4(t, D):
    # soil compacts (layers squeeze, air pockets vanish); at the punch a red ghost tower tips over
    k = ease((t - 0.3) / 2.6)
    z = -0.16
    for i, (o, z0, hh) in enumerate(SOIL):
        sq = 1 - (0.22 if i in (1, 3) else 0.08) * k
        nh = hh * sq; o.scale.z = sq; o.location.z = z - nh / 2 + 0.0 * i; z -= nh
    drop = sum(hh * (0.22 if i in (1, 3) else 0.08) for i, (o, z0, hh) in enumerate(SOIL)) * k
    for o, z0, hh in SOIL: pass
    for (p, i) in POCK:
        s = max(0.001, 1 - ease((t - 0.3 - (i % 12) * 0.15) / 0.8))
        p.scale = (0.06 * s, 0.12 * s, 0.09 * s)
    BASE.location.z = 0
    TW.location.z = 0
    TW.rotation_euler = (math.radians(3.5 + 0.8 * k), 0, 0)
    gb = bpy.data.materials["ghostm"].node_tree.nodes.get("Principled BSDF")
    if t < PUNCH:
        gb.inputs["Alpha"].default_value = 0.0; GH.location.z = -60
    else:
        a = t - PUNCH
        GH.location = (0, 0, 0)
        GH.rotation_euler = (math.radians(3 + 40 * ease(a / 1.6) ** 2), 0, 0)
        gb.inputs["Alpha"].default_value = 0.45 * min(1, a / 0.2) * max(0, 1 - max(0, a - 1.6) / 0.6)
    kk = ease(t / D)
    look(cam, vlerp((11.5, -6.0, 1.2), (10.5, -4.5, 2.2), kk), (0, 0, 0.6), lens=25)
    if PUNCH < t < PUNCH + 0.5:
        cam.location.z += 0.08 * math.sin(t * 60); cam.location.y += 0.06 * math.cos(t * 47)


def shot5(t, D):
    # today: the finished leaning tower at sunset, tourists "holding it up", camera cranes up and around
    for i, f in enumerate(TOUR):
        a = -0.9 + i * 0.32
        f["root"].location = (6.5 + 0.8 * (i % 2) + math.cos(a) * 1.5, math.sin(a) * 4.0, 0)
        f["root"].rotation_euler = (0, 0, math.pi)
        pose_stand(f)
        sh, el, _ = f["arms"]["R" if i % 2 else "L"]; sg = -1 if i % 2 else 1
        sh.rotation_euler = (0.8 * sg, -1.4, 0); el.rotation_euler = (0, -0.3 + 0.1 * math.sin(t * 3 + i), 0)  # "pushing" the tower
    k = ease(t / D)
    look(cam, vlerp((15.5, -7.5, 1.6), (13.5, -1.0, 6.5), k), vlerp((1.0, 0, 3.0), (0.6, 0, 3.6), k), lens=26)


FN = {1: shot1, 2: shot2, 3: shot3, 4: shot4, 5: shot5}[SHOT]
cam.data.shift_y = {1: 0.10, 2: 0.06, 3: 0.06, 4: 0.04, 5: 0.08}[SHOT]
bpy.context.scene.cycles.transparent_max_bounces = 64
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
