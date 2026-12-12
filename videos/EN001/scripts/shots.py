"""Render one shot of the 1904 marathon Short.
usage: python -I shots.py -- SHOT OUTDIR [fps] [preview]
Each shot builds the world, then renders frames OUTDIR/SHOT/0001.jpg ..."""
import sys, os, time, math, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector, Euler
from world import *

args = sys.argv[sys.argv.index("--") + 1:]
SHOT = int(args[0]); OUT = args[1]; FPS = int(args[2]) if len(args) > 2 else 20
PREVIEW = len(args) > 3 and args[3] == "preview"
DUR = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "durs.json")))[str(SHOT)]

bpy.ops.wm.read_factory_settings(use_empty=True)
cam, sun = setup_render(res=(540, 960), samples=10)
rng = random.Random(7)


def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def lerp(a, b, k): return a + (b - a) * k
def vlerp(a, b, k): return tuple(lerp(x, y, k) for x, y in zip(a, b))


def set_sun(elev, rot, energy=5.5, col=(1.0, 0.88, 0.7), sky_strength=0.12):
    sun.rotation_euler = Euler((math.radians(90 - elev), 0, math.radians(rot)))
    sun.data.energy = energy; sun.data.color = col
    w = bpy.context.scene.world; N = w.node_tree.nodes
    for n in N:
        if n.type == "TEX_SKY":
            n.sun_elevation = math.radians(max(elev, 2)); n.sun_rotation = math.radians(rot + 90)
        if n.type == "BACKGROUND": n.inputs[1].default_value = sky_strength


# ------------------------------------------------------------------ dust puffs
DUSTM = None
def dust_mat():
    global DUSTM
    if DUSTM: return DUSTM
    m = bpy.data.materials.new("dust")
    try: m.use_nodes = True
    except Exception: pass
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (0.78, 0.64, 0.45, 1); b.inputs["Roughness"].default_value = 1.0
    b.inputs["Alpha"].default_value = 0.35
    try: m.blend_method = "BLEND"
    except Exception: pass
    DUSTM = m; return m


class Dust:
    def __init__(self, n=14, tag="d"):
        self.p = [ell(f"{tag}{i}", (0, 0, -50), (0.3, 0.3, 0.3), dust_mat(), seg=12) for i in range(n)]
        self.n = n
    def update(self, t, src_fn, life=1.6, size=0.9):
        """src_fn(t_birth) -> world pos of the emitter at that time."""
        for i, o in enumerate(self.p):
            tb = math.floor((t - i * life / self.n) / life) * life + i * life / self.n
            age = t - tb
            if tb < 0: o.location = (0, 0, -50); continue
            base = Vector(src_fn(tb)); k = age / life
            o.location = base + Vector((-(0.3 + 0.6 * k), (i % 3 - 1) * 0.25 * k, 0.15 + 0.5 * k))
            r = size * (0.25 + 0.9 * k); o.scale = (r, r, r * 0.8)
            # fade by shrinking alpha through scale of material is global, so fade by sinking
            if k > 0.85: o.location.z -= (k - 0.85) * 6


# ------------------------------------------------------------------ world
ground()
if SHOT not in (5, 7, 8):
    countryside()
    water_stand((14, 2.5, 0))
else:
    hm = mat("hill", (0.38, 0.42, 0.18), 0.95); rr = random.Random(9)
    for i in range(8):
        cxh = 600 if SHOT in (5, 7) else -600
        ell(f"hill{i}", (cxh + rr.uniform(-150, 150), rr.choice((-1, 1)) * rr.uniform(90, 180), -10), (rr.uniform(40, 90), rr.uniform(40, 70), rr.uniform(18, 30)), hm, seg=32)

RUNNERS = []
looks = [("light", (0.12, 0.14, 0.32), True), ("tan", (0.45, 0.08, 0.08), False), ("pale", (0.08, 0.08, 0.08), True),
         ("dark", (0.12, 0.25, 0.12), False), ("light", (0.3, 0.2, 0.1), False), ("tan", (0.1, 0.1, 0.25), True), ("pale", (0.35, 0.1, 0.1), True)]


def make_runner(i):
    sk, sh, mo = looks[i % len(looks)]
    f = figure(f"run{i}", skin=sk, shorts=sh, moustache=mo, height=rng.uniform(0.92, 1.04),
               hair=[(0.12, 0.08, 0.05), (0.05, 0.04, 0.03), (0.35, 0.22, 0.1)][i % 3], slim=rng.uniform(0.85, 1.05))
    return f


def hide(objroot, flag=True):
    stack = [objroot]
    while stack:
        o = stack.pop(); o.hide_render = flag; stack.extend(o.children)


CROWD_T = None
def crowd_templates():
    """Build 8 crowd-member meshes once; members are cheap linked copies."""
    global CROWD_T
    rngc = random.Random(3); bodies = []; arms = []
    shirts = [(0.85, 0.82, 0.75), (0.2, 0.25, 0.45), (0.5, 0.15, 0.12), (0.3, 0.3, 0.3), (0.75, 0.65, 0.45), (0.9, 0.9, 0.92), (0.25, 0.35, 0.2), (0.6, 0.45, 0.3)]
    skins = list(SKIN.values())
    for v in range(8):
        shirt = shirts[v]; sk = skins[v % len(skins)]; parts = []
        parts.append(ell(f"ct{v}_b", (0, 0, 0.45), (0.25, 0.3, 0.45), mat("cr" + str(v), shirt, 0.8), seg=12))
        parts.append(ell(f"ct{v}_h", (0, 0, 1.08), (0.19, 0.19, 0.21), mat("crs" + str(v), sk, 0.5), seg=12))
        hk = v % 4
        if hk == 0:
            sm = mat("straw", (0.85, 0.72, 0.42), 0.8)
            parts.append(cyl(f"ct{v}_hb", (0, 0, 1.24), 0.3, 0.03, sm, verts=16)); parts.append(cyl(f"ct{v}_hc", (0, 0, 1.31), 0.17, 0.12, sm, verts=16))
        elif hk == 1:
            bm = mat("bowler", (0.06, 0.06, 0.07), 0.45)
            parts.append(ell(f"ct{v}_bo", (0, 0, 1.27), (0.17, 0.17, 0.12), bm, seg=12)); parts.append(cyl(f"ct{v}_bb", (0, 0, 1.2), 0.25, 0.025, bm, verts=16))
        elif hk == 2:
            parts.append(cyl(f"ct{v}_lh", (0, 0, 1.25), 0.36, 0.03, mat("ladyhat", (0.96, 0.93, 0.88), 0.6), verts=16))
            parts.append(ell(f"ct{v}_lf", (0.05, 0.2, 1.3), (0.08, 0.08, 0.06), mat("flower", (0.85, 0.25, 0.35), 0.5), seg=8))
        bpy.ops.object.select_all(action="DESELECT")
        for o in parts: o.select_set(True)
        bpy.context.view_layer.objects.active = parts[0]
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        bpy.ops.object.join(); jb = bpy.context.object
        bodies.append(jb.data); bpy.data.objects.remove(jb)
        ar = ell(f"ct{v}_arm", (0, 0, -0.2), (0.07, 0.07, 0.22), mat("cr" + str(v), shirt, 0.8), seg=10)
        bpy.ops.object.select_all(action="DESELECT"); ar.select_set(True); bpy.context.view_layer.objects.active = ar
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        arms.append(ar.data); bpy.data.objects.remove(ar)
    CROWD_T = (bodies, arms)


def crowd_person(name, loc, rngc):
    if CROWD_T is None: crowd_templates()
    bodies, armm = CROWD_T; v = rngc.randrange(len(bodies))
    col = bpy.context.collection
    R = bpy.data.objects.new(name, bodies[v]); col.objects.link(R); R.location = loc
    arms = []
    for side in (-1, 1):
        a = bpy.data.objects.new(name + f"_a{side}", armm[v]); col.objects.link(a); a.parent = R; a.location = (0, 0.27 * side, 0.75)
        arms.append(a)
    return R, arms


def stadium(X=600):
    """Finish straight at x=X: clay track, bleachers with a cheering crowd, bunting, finish posts and tape."""
    clay = mat("clay", (0.55, 0.25, 0.14), 0.9); white = mat("chalk", (0.95, 0.95, 0.92), 0.6)
    box("track", (X, 0, 0.02), (120, 9, 0.04), clay, bevel=0)
    for y in (-4.5, -1.5, 1.5, 4.5): box(f"lane{y}", (X, y, 0.045), (120, 0.08, 0.01), white, bevel=0)
    box("finishline", (X, 0, 0.05), (0.25, 9, 0.01), white, bevel=0)
    box("infield", (X, -20, 0.01), (120, 30, 0.02), mat("infield", (0.25, 0.42, 0.12), 0.95), bevel=0)
    wood = mat("bleach", (0.62, 0.45, 0.28), 0.85); rail = mat("rail_w", (0.92, 0.9, 0.85), 0.6)
    crowd = []; rngc = random.Random(11)
    for row in range(6):
        y = 8 + row * 1.3; z = 0.5 + row * 0.75
        box(f"bl{row}", (X, y, z / 2), (70, 1.3, z), wood, bevel=0.02)
        for k in range(36):
            x = X - 33 + k * 1.85 + rngc.uniform(-0.3, 0.3)
            p, arms = crowd_person(f"cr{row}_{k}", (x, y + 0.1, z), rngc)
            p.rotation_euler = (0, 0, -math.pi / 2)  # face the track (-Y)
            crowd.append((p, arms, rngc.uniform(0, 6.28), z))
    box("frontwall", (X, 7.2, 0.5), (70, 0.2, 1.0), rail, bevel=0.02)
    # bunting
    cols = [mat("bunR", (0.75, 0.05, 0.06), 0.6), mat("bunW", (0.95, 0.95, 0.95), 0.6), mat("bunB", (0.06, 0.12, 0.45), 0.6)]
    for k in range(60):
        x = X - 33 + k * 1.15
        bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.35, depth=0.02)
        o = bpy.context.object; o.name = f"bunt{k}"; o.data.materials.append(cols[k % 3])
        o.location = (x, 13.5, 6.3 - 0.4 * math.sin((k % 10) / 10 * math.pi)); o.rotation_euler = (math.pi / 2, 0, 0); o.scale = (1, 1.6, 1)
    for x in (X - 34, X + 34): cyl(f"pole{x}", (x, 13.5, 3.5), 0.08, 7, rail)
    # finish posts + tape halves (pivot at each post)
    for side in (-1, 1): cyl(f"fpost{side}", (X, 3.4 * side, 0.75), 0.06, 1.5, rail)
    tapes = []
    for side in (-1, 1):
        pv = empty(f"tapepv{side}", (X, 3.4 * side, 1.2))
        box(f"tape{side}", (0, -1.7 * side, 0), (0.03, 3.4, 0.06), white, pv, bevel=0)
        tapes.append(pv)
    # photographer with box camera
    ph = figure("photog", skin="pale", shirt=(0.15, 0.15, 0.18), shorts=(0.15, 0.15, 0.18), hat="bowler", long_sleeves=True, long_pants=True,
                socks=(0.15, 0.15, 0.18), shoes=(0.05, 0.05, 0.05))
    ph["root"].location = (X + 4.6, -2.4, 0); ph["root"].rotation_euler = (0, 0, math.pi * 0.85); pose_stand(ph)
    tri = empty("tripod", (X + 4.0, -2.2, 0))
    for k in range(3):
        a = k * 2.094; cyl(f"tleg{k}", (math.cos(a) * 0.18, math.sin(a) * 0.18, 0.6), 0.02, 1.25, mat("tripod", (0.3, 0.2, 0.1), 0.7), tri, rot=(math.sin(a) * 0.15, -math.cos(a) * 0.15, 0))
    box("boxcam", (0, 0, 1.3), (0.4, 0.35, 0.35), mat("boxcam", (0.1, 0.07, 0.05), 0.4), tri)
    cyl("lensc", (-0.25, 0, 1.3), 0.09, 0.15, mat("brass", (0.95, 0.7, 0.3), 0.25, metal=1.0), tri, rot=(0, math.pi / 2, 0))
    bpy.ops.object.light_add(type="POINT", location=(X + 4.0, -2.2, 2.0)); flash = bpy.context.object; flash.data.energy = 0
    flash.data.color = (1, 0.97, 0.9); flash.data.shadow_soft_size = 0.3
    return crowd, tapes, flash


def orchard(X=-600):
    rngo = random.Random(5)
    trees = []
    for i in range(5):
        for j in range(4):
            x = X + i * 6 - 12; y = j * 6 - 9 + (3 if i % 2 else 0)
            if abs(y) < 2.8: y += 5
            trees.append(tree(f"apl{i}_{j}", (x, y, 0), rngo.uniform(1.0, 1.25), apples=True, rng=rngo))
    am = mat("apple", (0.75, 0.05, 0.04), 0.35); rot = mat("rotapple", (0.35, 0.22, 0.08), 0.8)
    for k in range(30):
        ell(f"gapple{k}", (X + rngo.uniform(-14, 14), rngo.uniform(2.5, 12) * rngo.choice((-1, 1)), 0.1), (0.11, 0.11, 0.1), am if k % 3 else rot, seg=10)
    return trees


def carry_pose(hicks, h1, h2, t, x, y):
    """Hicks held up between two handlers, feet dragging."""
    s = hicks["s"]
    for f, dy in ((h1, 0.75), (h2, -0.75)):
        f["root"].location = (x, y + dy, 0); f["root"].rotation_euler = (0, 0, 0)
        pose_run(f, t * 7.5, amp=0.55, speed_lean=0.12, bob=0.03)
        key = "R" if dy > 0 else "L"; sg = -1 if dy > 0 else 1
        sh, el, _ = f["arms"][key]; sh.rotation_euler = (1.25 * sg, -0.2, 0); el.rotation_euler = (0.2 * sg, 0, 0)
    hicks["root"].location = (x + 0.05, y, 0.12 + 0.03 * abs(math.sin(t * 7.5)))
    hicks["body"].location.z = 0.92 * s; hicks["body"].rotation_euler = (0.12 * math.sin(t * 3.7), 0.35, 0)
    hicks["head"].rotation_euler = (0.25 * math.sin(t * 2.9), 0.45, 0)
    for key, sg in (("L", 1), ("R", -1)):
        sh, el, _ = hicks["arms"][key]; sh.rotation_euler = (2.0 * sg, 0.1, 0); el.rotation_euler = (-1.2 * sg, 0, 0)
        hp, kn = hicks["legs"][key]
        hp.rotation_euler = (0, 0.25 + 0.25 * math.sin(t * 7.5 + (0 if sg > 0 else math.pi)), 0); kn.rotation_euler = (0, 0.5, 0)


# ------------------------------------------------------------------ characters & props
lorz = figure("lorz", height=1.06, slim=0.88)
driver = figure("driver", skin="pale", shirt=(0.42, 0.3, 0.2), shorts=(0.25, 0.2, 0.15), hat="flatcap", goggles=True,
                long_sleeves=True, long_pants=True, socks=(0.25, 0.2, 0.15), moustache=True, hair=(0.3, 0.3, 0.3))
CAR = car()
dust = Dust(16, "dust")


def place_in_car(f, cx, cy, side, t, wave=None, lounge=False):
    s = f["s"]
    f["root"].location = (cx + 0.38, cy + 0.3 * side, 1.34 - 0.92 * s + 0.12)
    f["root"].rotation_euler = (0, 0, 0)
    pose_sit(f, t, wave=wave, lounge=lounge)


def car_at(cx, cy=0.0, dist=None):
    CAR["root"].location = (cx, cy, 0)
    d = cx if dist is None else dist
    for w in CAR["wheels"]: w.rotation_euler = (0, d / 0.47, 0)
    place_in_car(driver, cx, cy, 1, 0)
    sh, el, _ = driver["arms"]["L"]; sh.rotation_euler = (0.1, -1.1, 0); el.rotation_euler = (0, -0.6, 0)
    sh, el, _ = driver["arms"]["R"]; sh.rotation_euler = (-0.25, -1.1, 0); el.rotation_euler = (0, -0.6, 0)


def steam_setup():
    m = bpy.data.materials.new("steam")
    try: m.use_nodes = True
    except Exception: pass
    b = m.node_tree.nodes.get("Principled BSDF"); b.inputs["Base Color"].default_value = (0.95, 0.95, 0.95, 1); b.inputs["Alpha"].default_value = 0.55
    return [ell(f"steam{i}", (0, 0, -50), (0.2, 0.2, 0.2), m, seg=12) for i in range(10)]


def steam_update(P, t, base):
    for i, o in enumerate(P):
        tb = (t - i * 0.12)
        if tb < 0: o.location = (0, 0, -50); continue
        k = (tb % 1.2) / 1.2
        o.location = Vector(base) + Vector((0.1 * math.sin(i), 0.2 * math.cos(i * 1.7) * k, 0.2 + 1.6 * k))
        r = 0.08 + 0.28 * k; o.scale = (r, r, r)


# per-shot setup -------------------------------------------------------------
others = []
if SHOT in (1, 2, 3, 4, 6, 9):
    others = [make_runner(i) for i in range(7)]
if SHOT in (5, 7):
    CROWD, TAPES, FLASH = stadium()
if SHOT == 7:
    for o in bpy.data.objects:
        if o.name.startswith(("photog", "tripod", "tleg", "boxcam", "lensc")): o.hide_render = True
if SHOT == 5:
    alice = figure("alice", skin="pale", shirt=(0.96, 0.95, 0.92), hair=(0.35, 0.22, 0.1), dress=True, hat="ladyhat",
                   long_sleeves=True, moustache=False, height=0.95, slim=0.85)
if SHOT in (6, 7):
    hicks = figure("hicks", skin="pale", shorts=(0.06, 0.06, 0.07), height=0.97, slim=0.9, hair=(0.3, 0.2, 0.1))
    h1 = figure("hand1", skin="light", shirt=(0.18, 0.18, 0.22), shorts=(0.18, 0.18, 0.22), hat="bowler", long_sleeves=True,
                long_pants=True, socks=(0.18, 0.18, 0.22), shoes=(0.05, 0.05, 0.05))
    h2 = figure("hand2", skin="pale", shirt=(0.3, 0.25, 0.2), shorts=(0.3, 0.25, 0.2), hat="bowler", long_sleeves=True,
                long_pants=True, socks=(0.3, 0.25, 0.2), shoes=(0.05, 0.05, 0.05), moustache=False)
    bottle = empty("bottle")
    cyl("bot_body", (0, 0, 0), 0.05, 0.16, mat("botglass", (0.1, 0.3, 0.12), 0.15), bottle)
    cyl("bot_neck", (0, 0, 0.11), 0.02, 0.07, mat("botglass", (0.1, 0.3, 0.12), 0.15), bottle)
    box("bot_label", (0.051, 0, 0), (0.005, 0.07, 0.08), mat("label", (0.92, 0.88, 0.75), 0.7), bottle, bevel=0)
    for a in (0.7, -0.7):
        box(f"bot_x{a}", (0.056, 0, 0), (0.003, 0.012, 0.075), mat("labelx", (0.6, 0.05, 0.05), 0.7), bottle, rot=(a, 0, 0), bevel=0)
if SHOT == 8:
    orchard()
    carv = figure("carvajal", skin="tan", shirt=(0.95, 0.95, 0.93), shorts=(0.2, 0.2, 0.24), hat="beret", long_sleeves=True,
                  long_pants=True, socks=SKIN["tan"], shoes=(0.04, 0.04, 0.04), moustache=True, hair=(0.04, 0.03, 0.03), height=0.92)
    apple_h = ell("handapple", (0, 0, -50), (0.09, 0.09, 0.09), mat("apple", (0.75, 0.05, 0.04), 0.35), seg=14)
if SHOT == 4:
    STEAM = steam_setup()

# hide what this shot does not use
if SHOT not in (1, 3, 4, 5):
    hide(lorz["root"])
if SHOT not in (1, 3, 4):
    hide(CAR["root"]); hide(driver["root"]); [hide(p) for p in dust.p]


# ------------------------------------------------------------------ shot functions
def shot1(t, D):
    set_sun(40, -120)
    v = 7.5; cx = -1.5 + v * t
    car_at(cx, -0.2)
    place_in_car(lorz, cx, -0.2, -1, t, wave="R")
    lorz["head"].rotation_euler = (0, 0.05, -0.45)
    mouth_open(lorz, 0.35 + 0.25 * math.sin(t * 9))
    camx = cx + 7.5 - 1.2 * t
    for i, f in enumerate(others):
        if i < 4:
            x = 4.5 + i * 2.6 + 2.6 * t; f["root"].location = (x, [1.5, 2.2, 1.2, 2.0][i], 0); f["root"].rotation_euler = (0, 0, 0)
            pose_run(f, x * 2.8 + i, amp=0.85)
            f["head"].rotation_euler = (0, 0, -0.9)  # look back at the car
            mouth_open(f, 0.85)
        else: hide(f["root"])
    dust.update(t, lambda tb: (-1.5 + v * tb - 1.6, -0.2, 0), life=1.1, size=1.1)
    # low camera ahead of the car, trucking a bit slower: the car closes in on the lens
    look(cam, (camx, -2.5, 0.55), (cx + 0.6, -0.1, 1.35), lens=18, focus=(Vector((cx + 0.6, -0.3, 1.5)) - Vector((camx, -2.5, 0.55))).length)


def shot2(t, D):
    set_sun(55, -150, energy=5.5, col=(1.0, 0.9, 0.75))
    for i, f in enumerate(others):
        x = -10 + i * 1.7 + (i % 3) * 1.2 + 2.4 * t; y = [-1.2, 0.3, 1.2, -0.4, 0.9, -1.4, 0.1][i]
        f["root"].location = (x, y, 0); f["root"].rotation_euler = (0, 0, 0)
        pose_run(f, x * 2.6 + i * 1.3, amp=0.6, speed_lean=0.25)
        mouth_open(f, 0.6)
    dust.update(t, lambda tb: (-6 + 2.4 * tb, 0.2 * math.sin(tb * 3), 0), life=1.8, size=1.3)
    k = ease(t / D)
    look(cam, vlerp((16, -2.0, 9.0), (14, -2.2, 2.2), k), vlerp((2, 0, 0), (2, 0.3, 1.0), k), lens=lerp(30, 26, k), focus=lerp(16, 12, k))


def shot3(t, D):
    set_sun(40, -120)
    t_slow, t_stop, t_car, t_hop = 1.3, 2.6, 3.7, 4.2
    # Lorz position along x
    if t < t_slow: x = 2.8 * t
    elif t < t_stop: x = 2.8 * t_slow + 2.8 * (t - t_slow) * (1 - 0.5 * (t - t_slow) / (t_stop - t_slow))
    else: x = 2.8 * t_slow + 2.8 * (t_stop - t_slow) * 0.5
    xs = 2.8 * t_slow + 2.8 * (t_stop - t_slow) * 0.5
    # car arrives from behind and stops beside him
    car_stop = xs - 0.4
    if t < t_car: cx = car_stop - 8 * (1 - ease((t - 1.6) / (t_car - 1.6))) if t > 1.6 else car_stop - 8 - (1.6 - t) * 5
    else: cx = car_stop
    car_at(cx, 1.0)
    for i, f in enumerate(others):
        if i < 2:
            xx = -3 + i * 1.5 + 2.6 * t; f["root"].location = (xx, -1.6 + i * 0.6, 0); pose_run(f, xx * 2.8 + i, amp=0.75)
        else: hide(f["root"])
    if t < t_stop:
        lorz["root"].location = (x, -0.5, 0); lorz["root"].rotation_euler = (0, 0, 0)
        amp = 1.0 if t < t_slow else lerp(1.0, 0.3, (t - t_slow) / (t_stop - t_slow))
        pose_run(lorz, x * 2.8, amp=amp)
        mouth_open(lorz, 0.4)
        if t > t_slow:  # clutch the side
            k = ease((t - t_slow) / 0.5)
            sh, el, _ = lorz["arms"]["R"]; sh.rotation_euler = (lerp(0, -0.5, k), lerp(sh.rotation_euler.y, -0.4, k), 0); el.rotation_euler = (lerp(0, 1.9, k) * -1 * -1, lerp(-1.3, -1.6, k), 0)
            lorz["body"].rotation_euler = (lerp(0, -0.25, k), lerp(0.18, 0.35, k), 0)
            mouth_open(lorz, 1.0)
    elif t < t_hop:
        lorz["root"].location = (x, -0.5, 0); pose_stand(lorz)
        lorz["body"].rotation_euler = (-0.25, 0.4, 0); lorz["head"].rotation_euler = (0, 0, 0.9 * ease((t - t_car + 0.4) / 0.4))  # looks at the car
        sh, el, _ = lorz["arms"]["R"]; sh.rotation_euler = (-0.5, -0.4, 0); el.rotation_euler = (1.9, -1.6, 0)
        mouth_open(lorz, 0.2); lorz["root"].rotation_euler = (0, 0, 0)
    else:
        k = ease((t - t_hop) / 0.6)
        sx, sy = cx + 0.38, 1.0 - 0.3; sz = 1.34 - 0.92 * lorz["s"] + 0.12
        if k < 1:
            lorz["root"].location = (lerp(x, sx, k), lerp(-0.5, sy, k), lerp(0, sz, k) + math.sin(k * math.pi) * 0.9)
            pose_stand(lorz); lorz["root"].rotation_euler = (0, 0, lerp(0, 0.4, k) if k < 0.5 else lerp(0.4, 0, k))
            for key in ("L", "R"):
                hp, kn = lorz["legs"][key]; hp.rotation_euler = (0, -1.4 * k, 0); kn.rotation_euler = (0, 1.4 * k, 0)
        else:
            place_in_car(lorz, cx, 1.0, -1, t, lounge=(t > t_hop + 0.9))
        mouth_open(lorz, 0.0)
    dust.update(t, lambda tb: (CAR["root"].location.x - 1.0, 1.0, 0), life=1.0, size=0.6 if t < t_car else 0.25)
    # camera: side tracking, then settles
    camx = min(x, xs) + 0.4
    kc = ease((t - t_car + 0.6) / 1.2)
    look(cam, (camx + 1.5 - 1.0 * kc, -6.2 - 1.0 * kc, 1.2 + 0.6 * kc), (camx - 0.4 * kc, 0.3 * kc, 1.05 + 0.4 * kc), lens=lerp(30, 24, kc), focus=lerp(6.1, 7.3, kc))


def shot4(t, D):
    set_sun(38, -100)
    t_sput, t_stop = 0.55 * D, 0.72 * D
    v = 5.5
    if t < t_sput: cx = v * t
    elif t < t_stop: cx = v * t_sput + v * (t - t_sput) * (1 - 0.5 * (t - t_sput) / (t_stop - t_sput))
    else: cx = v * t_sput + v * (t_stop - t_sput) * 0.5
    shake = 0.04 * math.sin(t * 60) if t_sput < t < t_stop + 0.3 else 0
    car_at(cx, 0.0 + shake)
    CAR["root"].rotation_euler = (shake * 1.5, 0, 0)
    for i, f in enumerate(others):
        if i < 3:
            xx = -3 + i * 6 + 2.2 * t; f["root"].location = (xx, -1.8 + (i % 2) * 0.3, 0); f["root"].rotation_euler = (0, 0, 0)
            pose_run(f, xx * 2.8 + i, amp=0.65, speed_lean=0.25)
            f["head"].rotation_euler = (0, 0, 0.6); mouth_open(f, 0.9)
        else: hide(f["root"])
    if t < t_stop + 0.25:
        place_in_car(lorz, cx, 0.0, -1, t, lounge=(t < t_sput))
        mouth_open(lorz, 0.0 if t < t_sput else 1.0)
    else:
        k = ease((t - t_stop - 0.25) / 0.45)
        sx, sy, sz = cx + 0.38, -0.3, 1.34 - 0.92 * lorz["s"] + 0.12
        if k < 1:
            lorz["root"].location = (sx + 0.6 * k, lerp(sy, -1.7, k), lerp(sz, 0, k) + math.sin(k * math.pi) * 0.7)
            pose_stand(lorz)
        else:
            tt = t - t_stop - 0.7
            lorz["root"].location = (sx + 0.6 + 2.6 * tt, -1.7, 0); lorz["root"].rotation_euler = (0, 0, 0)
            pose_run(lorz, tt * 7.5, amp=0.9)
        mouth_open(lorz, 0.3)
    steam_update(STEAM, t - t_sput if t > t_sput else -1, (cx + 2.0, 0.0 + shake, 1.3))
    dust.update(t, lambda tb: (min(cx, v * tb) - 1.0, 0.0, 0), life=1.1, size=0.9 if t < t_stop else 0.3)
    camx = cx if t < t_stop + 0.3 else lerp(cx, lorz["root"].location.x - 1, ease((t - t_stop - 0.3) / 0.8))
    look(cam, (camx + 6.0, -4.2, 1.7), (camx + 0.6, -0.3, 1.2), lens=32, focus=7.0)


def shot5(t, D):
    set_sun(45, -110, energy=6.0)
    X = 600
    t_tape, t_pose, t_flash, t_truth = 1.4, 2.4, 3.8, 0.66 * D
    if t < t_tape + 0.5:
        x = X - 2.7 * (t_tape - t) if t < t_tape else X + 2.0 * (t - t_tape) * (1 - (t - t_tape))
        lorz["root"].location = (x, 0, 0); lorz["root"].rotation_euler = (0, 0, 0)
        pose_run(lorz, x * 2.8, amp=0.9)
        if t > t_tape - 0.2:
            for key, sg in (("L", 1), ("R", -1)):
                sh, el, _ = lorz["arms"][key]; sh.rotation_euler = (2.8 * sg, 0, 0); el.rotation_euler = (0, 0, 0)
        mouth_open(lorz, 0.8)
    else:
        lorz["root"].location = (X + 0.45, 0, 0)
        lorz["root"].rotation_euler = (0, 0, lerp(0, -1.2, ease((t - t_tape - 0.5) / 0.6)))
        pose_stand(lorz)
        if t < t_truth:
            for key, sg in (("L", 1), ("R", -1)):
                sh, el, _ = lorz["arms"][key]; sh.rotation_euler = (2.7 * sg, 0, 0); el.rotation_euler = (0.3 * math.sin(t * 8) * sg, 0, 0)
            mouth_open(lorz, 0.15)
        else:
            k = ease((t - t_truth) / 0.4)
            for key, sg in (("L", 1), ("R", -1)):
                sh, el, _ = lorz["arms"][key]; sh.rotation_euler = (lerp(2.7, 0.3, k) * sg, 0, 0)
            mouth_open(lorz, 1.0 * k)
            lorz["head"].rotation_euler = (0, 0, 0.6 * math.sin((t - t_truth) * 7) * k)
    # tape breaks
    kt = ease((t - t_tape) / 0.5) if t > t_tape else 0
    TAPES[0].rotation_euler = (0, 0, 0); TAPES[0].rotation_euler.x = 1.2 * kt
    TAPES[1].rotation_euler = (0, 0, 0); TAPES[1].rotation_euler.x = -1.2 * kt
    # Alice walks in and stands beside him
    ka = ease((t - t_pose) / 0.9)
    alice["root"].location = (X + lerp(3.5, 1.25, ka), lerp(-2.0, -0.1, ka), 0)
    alice["root"].rotation_euler = (0, 0, lerp(2.6, -1.9, ka))
    pose_stand(alice); mouth_open(alice, 0.1)
    if ka >= 1:
        sh, el, _ = alice["arms"]["L"]; sh.rotation_euler = (0.9, -0.3, 0); el.rotation_euler = (0.6, -0.5, 0)
    # flash
    FLASH.data.energy = 2500 * max(0.0, 1 - abs(t - t_flash) / 0.12)
    # crowd cheers, then freezes and points
    for p, arms, ph0, z in CROWD:
        if t < t_truth:
            p.location.z = z + 0.12 * abs(math.sin(t * 9 + ph0))
            for a, sg in zip(arms, (1, -1)): a.rotation_euler = (2.6 * sg * (0.6 + 0.4 * math.sin(t * 9 + ph0)), 0, 0)
        else:
            p.location.z = z
            for i, (a, sg) in enumerate(zip(arms, (1, -1))): a.rotation_euler = ((1.6 * sg if (i == 0 and math.sin(ph0 * 3) > 0) else 0.1 * sg), 0, 0)
    # camera: tracking the run, then a medium two-shot facing the pair from the infield
    k = ease((t - t_tape + 0.3) / 1.2)
    pos = vlerp((lorz["root"].location.x + 3.0, -6.0, 1.1), (X + 0.85, -4.9, 1.35), k)
    tgt = vlerp((lorz["root"].location.x, 0.0, 1.2), (X + 0.85, -0.3, 1.3), k)
    if t > t_truth:
        kk = ease((t - t_truth) / 0.6); pos = vlerp(pos, (X + 0.55, -3.4, 1.5), kk); tgt = vlerp(tgt, (X + 0.5, -0.1, 1.55), kk)
    look(cam, pos, tgt, lens=lerp(28, 30, k), focus=(Vector(pos) - Vector(tgt)).length)


def shot6(t, D):
    set_sun(30, -110, energy=6.0, col=(1.0, 0.82, 0.6))
    x = 1.6 * t
    hicks["root"].location = (x, 0, 0); hicks["root"].rotation_euler = (0, 0, 0)
    pose_run(hicks, x * 4.0, amp=0.45, speed_lean=0.32, bob=0.03)
    hicks["body"].rotation_euler.x = 0.12 * math.sin(t * 3.1)
    hicks["head"].rotation_euler = (0.2 * math.sin(t * 2.3), 0.35, 0)
    mouth_open(hicks, 0.7)
    for f, (dx, dy) in ((h1, (0.55, 0.95)), (h2, (-1.1, 0.7))):
        f["root"].location = (x + dx, dy, 0); f["root"].rotation_euler = (0, 0, 0)
        pose_run(f, x * 4.0 + 1.0, amp=0.5, speed_lean=0.15, bob=0.03)
        mouth_open(f, 0.2)
    t_b = 2.0
    k = ease((t - t_b) / 0.6) * (1 - ease((t - D + 1.2) / 0.5))
    sh, el, hand = h1["arms"]["L"]
    sh.rotation_euler = (lerp(0.1, 1.2, k), lerp(sh.rotation_euler.y, -1.1, k), 0); el.rotation_euler = (lerp(0, 0.6, k), lerp(-1.3, -0.4, k), 0)
    bpy.context.view_layer.update()
    hp = hand.matrix_world.translation
    bottle.location = hp + Vector((0.02, 0.0, 0.06)); bottle.rotation_euler = (0, lerp(0, -1.9, k), 0)
    for i, f in enumerate(others): hide(f["root"])
    look(cam, (x + 0.6, -4.8, 1.15), (x - 0.1, 0.2, 1.35), lens=30, focus=4.9)


def shot7(t, D):
    set_sun(45, -110, energy=6.0)
    X = 600
    x = X - 4.5 + 0.85 * t
    carry_pose(hicks, h1, h2, t, x, 0)
    mouth_open(hicks, 0.5); mouth_open(h1, 0.3); mouth_open(h2, 0.3)
    kt = ease((t - (4.5 / 0.85) + 0.2) / 0.5) if t > (4.5 / 0.85) - 0.2 else 0
    TAPES[0].rotation_euler = (1.2 * kt, 0, 0); TAPES[1].rotation_euler = (-1.2 * kt, 0, 0)
    bottle.location = (0, 0, -50)
    for p, arms, ph0, z in CROWD:
        p.location.z = z + 0.06 * abs(math.sin(t * 6 + ph0))
        for a, sg in zip(arms, (1, -1)): a.rotation_euler = (1.4 * sg * (0.5 + 0.5 * math.sin(t * 6 + ph0)), 0, 0)
    FLASH.data.energy = 0
    look(cam, (X + 4.6, -3.0, 1.05), (x + 0.3, 0.0, 1.15), lens=lerp(34, 24, ease(t / D)), focus=(Vector((X + 4.6, -3.0, 1.05)) - Vector((x, 0, 1.1))).length)


def shot8(t, D):
    set_sun(35, -140, energy=5.5, col=(1.0, 0.86, 0.66))
    X = -600; tx, ty = X + 0.0, 3.55
    t_eat_end, t_lie = 0.45 * D, 0.62 * D
    carv["root"].location = (tx + 0.0, ty - 1.0, 0); carv["root"].rotation_euler = (0, 0, -math.pi / 2)
    s = carv["s"]
    if t < t_lie:
        # sitting on the ground, back against the trunk
        carv["root"].location.z = -0.92 * s + 0.35
        pose_sit(carv, t)
        for key in ("L", "R"):
            hp, kn = carv["legs"][key]; hp.rotation_euler = (0, -1.45, 0); kn.rotation_euler = (0, 0.3, 0)
        if t < t_eat_end:
            bite = 0.5 + 0.5 * math.sin(t * 7)
            sh, el, hand = carv["arms"]["R"]; sh.rotation_euler = (-0.4, -0.9 - 0.4 * bite, 0); el.rotation_euler = (0.2, -1.7 - 0.5 * bite, 0)
            mouth_open(carv, bite)
            bpy.context.view_layer.update(); apple_h.location = hand.matrix_world.translation + Vector((0, 0, 0.06))
        else:
            apple_h.location = (tx + 1.6, ty - 2.0, 0.09)
            k = ease((t - t_eat_end) / 0.4)
            for key, sg in (("L", 1), ("R", -1)):
                sh, el, _ = carv["arms"][key]; sh.rotation_euler = (0.25 * sg, -0.7, 0); el.rotation_euler = (0.9 * sg * k, -1.4, 0)
            mouth_open(carv, 0.6 + 0.3 * math.sin(t * 5))
            carv["body"].rotation_euler = (0.15 * math.sin(t * 4) * k, 0, 0)
    else:
        k = ease((t - t_lie) / 0.6)
        carv["root"].location.z = lerp(-0.92 * s + 0.35, 0.18, k)
        carv["root"].rotation_euler = (lerp(0, -math.pi / 2, k), 0, -math.pi / 2)
        pose_stand(carv); mouth_open(carv, 0.05)
        carv["body"].location.z = 0.92 * s + 0.01 * math.sin(t * 2)
        carv["root"].location.y = ty - 1.0 + lerp(0, -0.9, k)
        apple_h.location = (tx + 1.6, ty - 2.0, 0.09)
    k = ease(t / D)
    cy = ty - 1.0
    look(cam, vlerp((tx + 3.6, cy - 5.2, 1.5), (tx + 2.4, cy - 3.4, 1.0), k), (tx + 0.3, cy - 0.3, 0.55), lens=30, focus=lerp(6.2, 4.0, k))


def shot9(t, D):
    set_sun(7, -70, energy=4.5, col=(1.0, 0.55, 0.3), sky_strength=0.18)
    for i, f in enumerate(others):
        if i < 4:
            x = 6 + i * 5 + 1.6 * t; f["root"].location = (x, [-0.6, 0.8, -1.2, 0.3][i], 0); f["root"].rotation_euler = (0, 0, 0)
            pose_run(f, x * 4 + i, amp=0.45, speed_lean=0.3, bob=0.02)
        else: hide(f["root"])
    k = ease(t / D)
    look(cam, vlerp((-6, 0.6, 1.2), (-8, 0.4, 5.5), k), (20, 0, lerp(1.2, 0.5, k)), lens=lerp(40, 32, k), focus=lerp(14, 20, k))


if SHOT in (3, 4, 6):
    for o in bpy.data.objects:
        if o.name.startswith(("post-1_", "rail-1", "rail2-1")): o.hide_render = True

if SHOT >= 3:
    cam.data.shift_y = 0.07  # keep heads clear of the top titles

FN = {1: shot1, 2: shot2, 3: shot3, 4: shot4, 5: shot5, 6: shot6, 7: shot7, 8: shot8, 9: shot9}[SHOT]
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
