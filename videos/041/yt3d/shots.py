"""Render one shot of the 3D short 041: Salvador Dali drew the Chupa Chups lollipop logo in about an hour (1969).
Toy-diorama look, Blender Cycles. Catalan seaside town at golden hour: plaza, cafe terrace, white houses,
pines and cypresses, sea with boats, hills on the horizon.  usage: python3.11 shots.py -- SHOT OUTDIR [fps] [preview]
(The logo shown is a generic yellow daisy with no lettering, not a copy of the real wordmark.)"""
import sys, os, time, math, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector, Euler
from world import *

args = sys.argv[sys.argv.index("--") + 1:]
SHOT = int(args[0]); OUT = args[1]; FPS = int(args[2]) if len(args) > 2 else 10
PREVIEW = len(args) > 3 and args[3] == "preview"
DUR = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "durs.json")))[str(SHOT)]
PUNCH3 = 6.94; PUNCH4 = 5.56; MOVE4 = 2.2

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


def point(name, loc, energy, col=(1, 0.8, 0.55), r=0.2):
    bpy.ops.object.light_add(type="POINT", location=loc); L = bpy.context.object; L.name = name
    L.data.energy = energy; L.data.color = col; L.data.shadow_soft_size = r
    return L


def glow(name, col, strength=4.0):
    m = mat(name, col, 0.4, emit=col)
    m.node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"].default_value = strength
    return m


def water_mat():
    m = bpy.data.materials.new("water"); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = N.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (0.03, 0.12, 0.2, 1); b.inputs["Roughness"].default_value = 0.06
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.name = "wmap"
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.4; nz.inputs["Detail"].default_value = 6
    L.new(tc.outputs["Object"], mp.inputs["Vector"]); L.new(mp.outputs["Vector"], nz.inputs["Vector"])
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.35
    L.new(nz.outputs["Fac"], bump.inputs["Height"]); L.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def tile_mat():
    m = bpy.data.materials.new("tiles"); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; b = N.get("Principled BSDF")
    tc = N.new("ShaderNodeTexCoord"); ch = N.new("ShaderNodeTexChecker"); ch.inputs["Scale"].default_value = 60
    ch.inputs["Color1"].default_value = (0.62, 0.36, 0.22, 1); ch.inputs["Color2"].default_value = (0.78, 0.62, 0.45, 1)
    L.new(tc.outputs["UV"], ch.inputs["Vector"]); L.new(ch.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.8
    return m


WHITE = mat("whitewash", (0.92, 0.88, 0.8), 0.85)
ROOF = mat("terracotta", (0.62, 0.25, 0.12), 0.8)
PINEM = mat("pinem", (0.1, 0.25, 0.1), 0.8)
CYPM = mat("cypm", (0.06, 0.18, 0.08), 0.8)
BARK = mat("bark2", (0.3, 0.2, 0.12), 0.9)
STICK = mat("stick", (0.97, 0.96, 0.93), 0.4)
YEL = mat("petal", (1.0, 0.78, 0.05), 0.4)
ORG = mat("dcenter", (0.95, 0.3, 0.05), 0.4)
WRAPS = [mat(f"wrap{i}", c, 0.25, spec=0.8) for i, c in enumerate(((0.85, 0.08, 0.08), (0.95, 0.55, 0.05), (0.2, 0.55, 0.2), (0.5, 0.15, 0.6), (0.15, 0.35, 0.8)))]
CAFE_W = mat("cafewood", (0.42, 0.24, 0.12), 0.7)
PAPER = mat("paper", (0.9, 0.88, 0.8), 0.9)
INK = mat("ink", (0.25, 0.25, 0.28), 0.9)


def cypress(name, loc, s=1.0):
    R = empty(name, loc)
    cyl(name + "_t", (0, 0, 0.4 * s), 0.1 * s, 0.8 * s, BARK, R, verts=8)
    ell(name + "_c", (0, 0, 2.4 * s), (0.55 * s, 0.55 * s, 2.0 * s), CYPM, R, seg=14)
    return R


def pine(name, loc, s=1.0, rng=random):
    R = empty(name, loc)
    cyl(name + "_t", (0, 0, 1.6 * s), 0.14 * s, 3.2 * s, BARK, R, verts=8, rot=(0, rng.uniform(-0.15, 0.15), 0))
    for k in range(3):
        ell(name + f"_c{k}", (rng.uniform(-0.6, 0.6) * s, rng.uniform(-0.6, 0.6) * s, (3.3 + 0.3 * k) * s), (1.5 * s, 1.4 * s, 0.55 * s), PINEM, R, seg=14)
    return R


def med_house(name, loc, w=4, d=4, h=3.5, rot=0.0, seed=0):
    rng = random.Random(seed)
    R = empty(name, loc); R.rotation_euler = (0, 0, rot)
    wall = mat(f"medw{seed % 3}", [(0.93, 0.89, 0.8), (0.95, 0.82, 0.62), (0.9, 0.78, 0.68)][seed % 3], 0.85)
    box(name + "_w", (0, 0, h / 2), (d, w, h), wall, R, bevel=0.05)
    box(name + "_r", (0, 0, h + 0.12), (d + 0.3, w + 0.3, 0.25), ROOF, R, bevel=0.03)
    shut = mat("shutter", [(0.1, 0.35, 0.25), (0.15, 0.3, 0.55)][seed % 2], 0.6)
    for i in range(int(w // 1.4)):
        for j in range(int(h // 1.6)):
            yy = -w / 2 + 0.9 + i * 1.4
            if yy > w / 2 - 0.5: continue
            box(name + f"_win{i}{j}", (-d / 2 - 0.02, yy, 1.0 + j * 1.5), (0.05, 0.5, 0.8), shut, R, bevel=0)
    if rng.random() < 0.5:
        box(name + "_bal", (-d / 2 - 0.3, 0, h * 0.6), (0.6, w * 0.6, 0.08), mat("iron2", (0.1, 0.1, 0.1), 0.5, metal=0.6), R, bevel=0)
    return R


def lollipop(name, loc, s=1.0, wrap=0, emblem=True):
    """Stick along +Z, wrapped ball on top. Returns (root, emblem_pivot)."""
    R = empty(name, loc)
    cyl(name + "_st", (0, 0, 0.6 * s), 0.035 * s, 1.2 * s, STICK, R, verts=10)
    ell(name + "_ball", (0, 0, 1.38 * s), (0.3 * s, 0.3 * s, 0.3 * s), WRAPS[wrap % 5], R, seg=24)
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.15 * s, radius2=0.04 * s, depth=0.2 * s)
    c = bpy.context.object; c.data.materials.append(WRAPS[wrap % 5]); c.parent = R; c.location = (0, 0, 1.08 * s); c.rotation_euler = (math.pi, 0, 0)
    E = None
    if emblem:
        E = empty(name + "_E", (0, 0, 1.38 * s), R)        # rotate this pivot to slide the daisy over the ball
        D = empty(name + "_D", (0.305 * s, 0, 0), E)        # daisy sits on the +X surface, facing +X
        daisy(name + "_dz", D, 0.16 * s)
    return R, E


def daisy(name, parent, r, petals=12, glowing=False):
    pm = glow("petalglow", (1.0, 0.7, 0.02), 0.9) if glowing else YEL
    for i in range(petals):
        a = i / petals * math.tau
        ell(f"{name}_p{i}", (0, math.cos(a) * r * 0.62, math.sin(a) * r * 0.62), (0.02 * r / 0.16, r * 0.42, r * 0.2), pm, parent, rot=(a, 0, 0), seg=10)
    ell(f"{name}_c", (0.01 * r / 0.16, 0, 0), (0.03 * r / 0.16, r * 0.36, r * 0.36), ORG, parent, seg=12)


def dali_fig(name, height=0.7):
    f = figure(name, skin="light", shirt=(0.08, 0.08, 0.1), shorts=(0.07, 0.07, 0.09), hair=(0.03, 0.02, 0.02), height=height,
               moustache=False, hat=None, long_sleeves=True, long_pants=True, shoes=(0.05, 0.05, 0.05), slim=0.9)
    s = f["s"]; hm = mat("dalimst", (0.03, 0.02, 0.02), 0.5)
    for sd in (-1, 1):   # the famous upturned moustache: two thin curved spikes
        for j in range(5):
            u = j / 4
            ell(f"{name}_m{sd}{j}", (0.205 * s, sd * (0.03 + 0.11 * u) * s, (-0.07 + 0.15 * u ** 2.2) * s), (0.012 * s, 0.02 * s, (0.012 - 0.006 * u) * s * 1.6), hm, f["head"], seg=8)
    ell(name + "_tie", (0.19 * s, 0, 0.62 * s), (0.02 * s, 0.05 * s, 0.07 * s), mat("dalitie", (0.75, 0.6, 0.15), 0.4), f["body"])
    cane = cyl(name + "_cane", (0.25 * s, -0.32 * s, 0.45 * s), 0.012, 0.9 * s, mat("cane", (0.25, 0.12, 0.05), 0.4), f["root"], verts=8)
    ell(name + "_knob", (0.25 * s, -0.32 * s, 0.92 * s), (0.035 * s,) * 3, mat("goldk", (1, 0.75, 0.2), 0.25, metal=0.9), f["root"])
    return f


def bernat_fig(name, height=0.7):
    return figure(name, skin="light", shirt=(0.85, 0.84, 0.8), shorts=(0.25, 0.22, 0.2), hair=(0.15, 0.1, 0.07), height=height,
                  moustache=False, hat=None, long_sleeves=True, long_pants=True, shoes=(0.2, 0.12, 0.06), slim=1.0)


def town(seed=3, plaza=True):
    """Golden hour Catalan seaside town. Camera usually looks toward +X (the sea)."""
    set_sun(12, -140, energy=6.5, col=(1.0, 0.66, 0.38), sky_strength=0.16)
    rng = random.Random(seed)
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0)); p = bpy.context.object; p.name = "plaza"; p.data.materials.append(tile_mat())
    bpy.ops.mesh.primitive_plane_add(size=3000, location=(0, 0, -0.6)); s = bpy.context.object; s.name = "sea"; s.data.materials.append(water_mat())
    box("seawall", (20.5, 0, -0.2), (1.0, 40, 0.8), WHITE, bevel=0.05)
    for i in range(14):
        box(f"bal{i}", (20.2, -18 + i * 2.8, 0.45), (0.15, 0.15, 0.7), WHITE, bevel=0.02)
    box("railt", (20.2, 0, 0.82), (0.2, 40, 0.08), WHITE, bevel=0.02)
    # houses on both sides of the plaza (y), receding toward the sea
    for side in (-1, 1):
        y = side * 12; x = -14
        k = 0
        while x < 17:
            w = rng.uniform(3.2, 5); h = rng.uniform(3.5, 7)
            med_house(f"h{side}_{k}", (x + w / 2, y + side * 2, 0), w=w, d=4, h=h, rot=math.pi / 2 * side, seed=k + (side > 0) * 7)
            x += w + 0.1; k += 1
    for i in range(6): med_house(f"hb{i}", (-16, -12 + i * 4.6, 0), w=4.4, d=4, h=rng.uniform(4, 8), rot=math.pi, seed=i + 3)
    # trees and planters
    for i, (x, y) in enumerate(((-6, -7), (2, -8), (9, -7), (-6, 7.5), (3, 8), (10, 7.5))):
        pine(f"pine{i}", (x, y, 0), rng.uniform(0.7, 0.95), rng=rng)
    for i in range(6): cypress(f"cyp{i}", (16.5, -9 + i * 3.6, 0), rng.uniform(0.8, 1.1))
    for i in range(10):
        cyl(f"pot{i}", (rng.uniform(-10, 15), rng.choice((-1, 1)) * rng.uniform(5, 9), 0.25), 0.3, 0.5, ROOF, verts=12)
        ell(f"potf{i}", (0, 0, 0), (0.35, 0.35, 0.3), mat(f"flw{i % 3}", [(0.85, 0.15, 0.35), (0.95, 0.6, 0.1), (0.3, 0.55, 0.2)][i % 3], 0.7), seg=10).location = (bpy.data.objects[f"pot{i}"].location.x, bpy.data.objects[f"pot{i}"].location.y, 0.6)
    # fountain in the plaza
    if plaza:
        cyl("fount", (-2, 0, 0.3), 1.6, 0.6, WHITE, verts=32)
        cyl("fountw", (-2, 0, 0.55), 1.45, 0.1, water_mat(), verts=32)
        cyl("fountc", (-2, 0, 1.1), 0.25, 1.4, WHITE, verts=16)
    # sea: boats, buoys; horizon: headland hills with houses, distant mountains
    for i in range(7):
        bx, by = rng.uniform(35, 140), rng.uniform(-60, 60)
        box(f"boat{i}", (bx, by, -0.3), (3.0, 1.1, 0.6), mat(f"boatc{i % 3}", [(0.9, 0.9, 0.85), (0.15, 0.35, 0.6), (0.75, 0.25, 0.15)][i % 3], 0.5), bevel=0.2)
        cyl(f"mast{i}", (bx, by, 1.6), 0.04, 3.4, CAFE_W, verts=6)
        bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=1.0, radius2=0, depth=2.6, location=(bx + 0.5, by, 1.8))
        c = bpy.context.object; c.data.materials.append(mat("sail", (0.97, 0.94, 0.88), 0.7)); c.scale = (1.0, 0.05, 1)
    hm = mat("hill2", (0.33, 0.36, 0.18), 0.95); hm2 = mat("hill3", (0.42, 0.38, 0.3), 0.95)
    for i in range(8):
        ell(f"headl{i}", (rng.uniform(90, 260), rng.choice((-1, 1)) * rng.uniform(70, 160), -8), (rng.uniform(40, 80), rng.uniform(30, 60), rng.uniform(16, 34)), hm, seg=28)
    for i in range(5):
        ell(f"mtn{i}", (rng.uniform(400, 700), rng.uniform(-300, 300), -30), (rng.uniform(120, 200), rng.uniform(100, 160), rng.uniform(60, 110)), hm2, seg=28)
    for i in range(18):   # little white villages on the headlands
        hx, hy = rng.uniform(100, 170), rng.choice((-1, 1)) * rng.uniform(55, 90)
        box(f"vh{i}", (hx, hy, rng.uniform(4, 10)), (3, 3, 3), WHITE, bevel=0.1)
    area("warm", (-6, -10, 8), (2, 0, 1), 900, 10, (1, 0.8, 0.6))
    area("fill", (-10, 8, 6), (2, 0, 1), 350, 10, (0.6, 0.7, 1.0))


# ------------------------------------------------------------------ build
town()
if SHOT in (1, 4, 5):
    BIG, BIGE = lollipop("big", (6.0, 0, -0.01), 3.2, wrap=0)
    DALI = dali_fig("dali", 0.7); DALI["root"].location = (2.6, -1.8, 0); DALI["root"].rotation_euler = (0, 0, -2.4)
    point("bigkey", (3.0, -3.5, 6.0), 400, (1, 0.8, 0.55), 0.5)
    EASEL = empty("easel", (3.6, -2.4, 0)); EASEL.rotation_euler = (0, 0, -0.6)
    for sd in (-1, 1): cyl(f"eleg{sd}", (0, sd * 0.25, 0.7), 0.02, 1.5, CAFE_W, EASEL, rot=(sd * 0.15, 0, 0), verts=6)
    box("canvas", (0.04, 0, 1.0), (0.03, 0.6, 0.5), PAPER, EASEL, bevel=0)
    CD = empty("canvasD", (0.07, 0, 1.0), EASEL); daisy("cdz", CD, 0.18)
    SPARK = [ell(f"spark{i}", (0, 0, -20), (0.06,) * 3, glow("spark", (1, 0.85, 0.4), 10), seg=6) for i in range(36)]
    if SHOT == 4:
        SMALL = [lollipop(f"sm{i}", (0, 0, -20), 0.9, wrap=i + 1) for i in range(10)]
        CROWD = []
        cols = [(0.6, 0.1, 0.1), (0.1, 0.25, 0.5), (0.2, 0.4, 0.2), (0.85, 0.7, 0.3), (0.5, 0.45, 0.6)]
        for i in range(7):
            f = figure(f"cr{i}", skin=["light", "pale", "tan", "dark"][i % 4], shirt=cols[i % 5], shorts=(0.15, 0.15, 0.2), hair=(0.1, 0.07, 0.05),
                       height=0.55 if i % 3 else 0.42, moustache=False, hat=None, long_sleeves=(i % 2 == 0), long_pants=(i % 2 == 0), dress=(i % 3 == 1))
            CROWD.append(f)

if SHOT == 2:
    # sweet cart in the plaza: Bernat sells lollipops, people walk by with them
    CART = empty("cart", (2.0, 0, 0))
    box("cart_b", (0, 0, 0.75), (1.0, 2.4, 0.9), mat("cartc", (0.75, 0.15, 0.12), 0.5), CART, bevel=0.05)
    box("cart_t", (0, 0, 1.22), (1.1, 2.5, 0.06), CAFE_W, CART, bevel=0.02)
    for sd in (-1, 1):
        cyl(f"cart_w{sd}", (0, sd * 1.0, 0.3), 0.3, 0.08, mat("wheel", (0.12, 0.1, 0.08), 0.5), CART, rot=(math.pi / 2, 0, 0), verts=20)
        cyl(f"cart_p{sd}", (0.0, sd * 1.15, 1.8), 0.025, 1.2, CAFE_W, CART, verts=6)
    for i in range(6):
        box(f"awn{i}", (0, -1.25 + i * 0.5 + 0.25, 2.42), (1.3, 0.5, 0.06), mat(f"awn{i % 2}", [(0.95, 0.92, 0.85), (0.8, 0.12, 0.1)][i % 2], 0.6), CART, rot=(0, -0.12, 0), bevel=0)
    POPS = []
    for i in range(24):
        L, E = lollipop(f"pp{i}", (0, 0, 0), 0.32, wrap=i, emblem=False); L.parent = CART
        L.location = (-0.2 + 0.25 * (i // 8), -1.0 + (i % 8) * 0.28, 1.25); POPS.append(L)
    BER = bernat_fig("bernat", 0.72); BER["root"].location = (1.6, -1.75, 0); BER["root"].rotation_euler = (0, 0, -2.5)
    WALK = []
    for i in range(3):
        f = figure(f"w{i}", skin=["pale", "tan", "light"][i], shirt=[(0.2, 0.45, 0.75), (0.85, 0.65, 0.2), (0.3, 0.6, 0.3)][i], shorts=(0.15, 0.15, 0.2),
                   hair=(0.2, 0.12, 0.05), height=[0.45, 0.4, 0.62][i], moustache=False, hat=None, dress=(i == 1))
        L, _ = lollipop(f"wl{i}", (0, 0, 0), 0.22, wrap=i + 2, emblem=False)
        sh, el, hand = f["arms"]["R"]; L.parent = hand; L.location = (0.02, 0, 0); L.rotation_euler = (0, -0.4, 0)
        WALK.append(f)
    PL = empty("plainpop", (2.0, 0.0, -20))   # the boring old logo: a plain grey label that spins on the cart
    point("cartkey", (0.5, -3.0, 3.0), 160, (1, 0.8, 0.55), 0.4)

if SHOT == 3:
    # cafe terrace by the sea wall: Bernat and Dali at a table, coffee, a newspaper -> a glowing daisy rises from it
    TB = empty("table", (14.0, 0, 0))
    cyl("tb_top", (0, 0, 0.74), 0.55, 0.04, WHITE, TB, verts=32)
    cyl("tb_leg", (0, 0, 0.37), 0.04, 0.74, mat("iron3", (0.1, 0.1, 0.1), 0.4, metal=0.7), TB, verts=8)
    for i, (x, y) in enumerate(((0.15, -0.2), (-0.1, 0.25))):
        cyl(f"cup{i}", (x, y, 0.8), 0.05, 0.08, WHITE, TB, verts=12)
        cyl(f"cof{i}", (x, y, 0.84), 0.045, 0.005, mat("coffee", (0.15, 0.07, 0.03), 0.2), TB, verts=12)
    NEWS = box("news", (0.05, 0.0, 0.765), (0.4, 0.55, 0.01), PAPER, TB, bevel=0)
    for j in range(6): box(f"col{j}", (0.05 - 0.15 + j * 0.06, 0.0, 0.771), (0.04, 0.48, 0.002), INK, TB, bevel=0)
    for i, (x, y, rz) in enumerate(((0.0, -0.95, math.pi / 2), (0.0, 0.95, -math.pi / 2))):
        cyl(f"chs{i}", (x, y, 0.45), 0.22, 0.04, mat("chair", (0.12, 0.3, 0.25), 0.5), TB, verts=16)
        box(f"chb{i}", (x, y * 1.2, 0.75), (0.4, 0.04, 0.5), mat("chair", (0.12, 0.3, 0.25), 0.5), TB, bevel=0.02)
    DALI = dali_fig("dali", 0.62); DALI["root"].parent = TB; DALI["root"].location = (0.0, 0.92, -0.08); DALI["root"].rotation_euler = (0, 0, -math.pi / 2)
    BER = bernat_fig("bernat", 0.62); BER["root"].parent = TB; BER["root"].location = (0.0, -0.92, -0.08); BER["root"].rotation_euler = (0, 0, math.pi / 2)
    for i in range(3):   # other tables on the terrace
        cyl(f"ot{i}", (11.0 + i * 1.6, 3.0 + (i % 2) * 1.5, 0.74), 0.5, 0.04, WHITE, verts=24)
        cyl(f"otl{i}", (11.0 + i * 1.6, 3.0 + (i % 2) * 1.5, 0.37), 0.04, 0.74, mat("iron3", (0.1, 0.1, 0.1), 0.4, metal=0.7), verts=8)
    for i in range(5):
        box(f"umb{i}", (11 + i * 2.2, -3.5, 2.3), (1.8, 1.8, 0.06), mat(f"umb{i % 2}", [(0.95, 0.92, 0.85), (0.8, 0.15, 0.12)][i % 2], 0.6), bevel=0.02)
        cyl(f"umbp{i}", (11 + i * 2.2, -3.5, 1.15), 0.03, 2.3, WHITE, verts=6)
    DZ = empty("bigdaisy", (14.05, 0, 0.78)); DZ.rotation_euler = (0, 0, 0)
    DZI = empty("bigdaisy_i", (0, 0, 0), DZ); DZI.rotation_euler = (0, 0, math.pi)  # face the camera (-X)
    daisy("bdz", DZI, 0.34, petals=14, glowing=True)
    DZL = point("dzlight", (13.6, 0, 1.6), 0, (1, 0.8, 0.3), 0.3)
    SPARK = [ell(f"spark{i}", (0, 0, -20), (0.04,) * 3, glow("spark", (1, 0.85, 0.4), 10), seg=6) for i in range(30)]
    PEN = cyl("pencil", (0, 0, 0), 0.008, 0.16, mat("pencil", (1, 0.75, 0.1), 0.5), DALI["arms"]["R"][2], verts=6)
    point("tablekey", (12.6, -1.2, 2.2), 120, (1, 0.8, 0.55), 0.3)


def talk(f, t, on, ph=0.0):
    mouth_open(f, (0.5 + 0.5 * math.sin(t * 17 + ph)) * 0.8 if on else 0.0)


# ------------------------------------------------------------------ shots
def shot1(t, D):
    # hook: the giant lollipop pops up in the golden plaza next to the painter with the famous moustache
    r = pop((t + 0.3) / 0.9)
    BIG.scale = (max(r, 0.001),) * 3; BIG.rotation_euler = (0, 0, 0.6 * t + 0.4)
    pose_stand(DALI, t=t); DALI["head"].rotation_euler = (0, -0.1, 0.15 * math.sin(t * 1.5))
    sh, el, _ = DALI["arms"]["L"]; sh.rotation_euler = (1.2 + 0.3 * math.sin(t * 3), -0.6, 0); el.rotation_euler = (0, -0.6, 0)
    for i, s in enumerate(SPARK):
        a = t - 0.3; ang = i / len(SPARK) * math.tau
        if a < 0: s.location = (0, 0, -20); continue
        rr = 1.2 + 3.0 * ease(a / 1.4)
        s.location = (6.0, math.cos(ang) * rr, 4.4 + math.sin(ang) * rr - 0.6 * a * a); s.scale = (0.07 * max(0, 1 - a / 2.0),) * 3
    k = ease(t / D)
    look(cam, vlerp((-2.2, -4.4, 0.8), (-0.6, -3.4, 1.1), k), (4.6, 0.0, 2.8), lens=22)


def shot2(t, D):
    # Bernat's lollipop cart: people walk past eating lollipops on a stick, clean hands
    pose_stand(BER, t=t); talk(BER, t, True)
    sh, el, _ = BER["arms"]["L"]; sh.rotation_euler = (0.9 + 0.2 * math.sin(t * 2.5), -0.8, 0); el.rotation_euler = (0, -0.7, 0)
    BER["head"].rotation_euler = (0, 0, 0.25 * math.sin(t * 0.9))
    for i, f in enumerate(WALK):
        x = lerp(-1.5 - i * 2.0, 1.0 - i * 1.2, t / D); y = -2.2 - 0.9 * i + (1.2 if i == 1 else 0)
        f["root"].location = (x, y, 0); f["root"].rotation_euler = (0, 0, 0)
        pose_run(f, t * 6 + i, amp=0.35, speed_lean=0.02, bob=0.02)
        sh, el, _ = f["arms"]["R"]; sh.rotation_euler = (-0.3, -1.1, 0); el.rotation_euler = (0, -1.3, 0)
    for i, L in enumerate(POPS):
        L.rotation_euler = (0, 0, 0.3 * math.sin(t * 2 + i))
    k = ease(t / D)
    look(cam, vlerp((-2.8, -5.2, 1.4), (-1.6, -3.6, 1.2), k), vlerp((2.2, -0.6, 1.2), (2.2, 0.0, 1.3), k), lens=24)


def sit_at_table(f, t, on, ph):
    pose_sit(f); f["root"].location.z = -0.08
    talk(f, t, on, ph)
    sh, el, _ = f["arms"]["L"]; sh.rotation_euler = (0.1, -1.2, 0); el.rotation_euler = (0, -0.5, 0)
    f["head"].rotation_euler = (0, 0.05, 0.08 * math.sin(t * 1.4 + ph))


def shot3(t, D):
    # 1969 coffee by the sea: Dali doodles on the newspaper; at the punch a glowing daisy rises from it
    bern_talk = t < PUNCH3 and int(t * 1.2) % 2 == 0
    sit_at_table(BER, t, bern_talk, 0.0); sit_at_table(DALI, t, not bern_talk and t < PUNCH3, 1.3)
    sh, el, _ = DALI["arms"]["R"]
    sh.rotation_euler = (-0.1 + 0.08 * math.sin(t * 9), -1.0, 0); el.rotation_euler = (0.15 * math.sin(t * 11), -0.6, 0)
    a = t - PUNCH3
    if a > 0:
        r = pop(a / 0.6)
        DZ.location.z = 0.78 + 0.6 * ease(a / 0.8); DZ.scale = (max(r, 0.001),) * 3; DZ.rotation_euler = (0, 0, 0.0)
        DZI.rotation_euler = (math.sin(a * 2) * 0.15 + a * 1.5, 0, math.pi)
        DZL.data.energy = 140 * min(1, a / 0.4)
        for f in (BER, DALI):
            f["head"].rotation_euler = (0, -0.35, 0); mouth_open(f, 0.9)
        for i, s in enumerate(SPARK):
            ang = i / len(SPARK) * math.tau; rr = 0.4 + 0.9 * ease(a / 1.2)
            s.location = (13.95, math.cos(ang) * rr, 1.53 + math.sin(ang) * rr - 0.4 * a * a); s.scale = (0.035 * max(0, 1 - a / 2.0),) * 3
    else:
        DZ.scale = (0.001,) * 3
    k = ease(t / D)
    P0 = vlerp((11.0, -2.6, 1.7), (11.8, -1.8, 1.45), k)
    if a > 0:
        b = ease(a / 0.6); look(cam, vlerp(P0, (12.2, -1.3, 1.5), b), vlerp((14.0, 0.0, 0.85), (14.0, 0.0, 1.35), b), lens=28)
    else:
        look(cam, P0, (14.0, 0.0, 0.85), lens=28)
    if 0 < a < 0.45:
        cam.location.z += 0.015 * math.sin(t * 60); cam.location.y += 0.012 * math.cos(t * 47)


def shot4(t, D):
    # "put the logo on top": the daisy slides from the side of the giant lollipop to the top; then lollipops pop up everywhere
    BIG.scale = (1, 1, 1); BIG.rotation_euler = (0, 0, 0.35 * t - 0.3)
    m = ease((t - MOVE4) / 1.4)
    BIGE.rotation_euler = (0, -math.pi / 2 * m, 0)       # rotate around Y: +X surface -> top (+Z)
    pose_stand(DALI, t=t); DALI["head"].rotation_euler = (0, -0.25, 0.1)
    sh, el, _ = DALI["arms"]["L"]
    if t < MOVE4 + 1.4:
        sh.rotation_euler = (1.6 + 0.6 * ease((t - MOVE4 + 0.5) / 1.0), -0.3, 0); el.rotation_euler = (0, -0.4, 0)
    else:
        sh.rotation_euler = (2.4, 0, 0); el.rotation_euler = (0.2, 0, 0)
    a = t - PUNCH4
    for i, (L, E) in enumerate(SMALL):
        r = pop((a - i * 0.07) / 0.5) if a > 0 else 0
        ang = i / len(SMALL) * math.tau
        L.location = (6.0 + math.cos(ang) * 4.2, math.sin(ang) * 4.2, 0) if r > 0 else (0, 0, -20)
        L.scale = (max(r, 0.001),) * 3; L.rotation_euler = (0, 0, t * 1.5 + i)
        if E: E.rotation_euler = (0, -math.pi / 2, 0)
    for i, f in enumerate(CROWD):
        f["root"].location = (1.8 + 0.6 * (i % 2), -5.0 + i * 1.3, 0); f["root"].rotation_euler = (0, 0, 0.1 * (i - 3))
        pose_stand(f)
        if a > 0:
            j = abs(math.sin(a * 7 + i)); f["root"].location.z = 0.12 * j
            for key, sg in (("L", 1), ("R", -1)):
                sh2, el2, _ = f["arms"][key]; sh2.rotation_euler = (2.5 * sg, 0, 0); el2.rotation_euler = (0.3 * sg, 0, 0)
            mouth_open(f, 1.0)
    for i, s in enumerate(SPARK):
        if a < 0: s.location = (0, 0, -20); continue
        ang = i / len(SPARK) * math.tau; rr = 1.5 + 3.0 * ease(a / 1.2)
        s.location = (6.0, math.cos(ang) * rr, 5.5 + math.sin(ang) * rr - 0.8 * a * a); s.scale = (0.08 * max(0, 1 - a / 2.0),) * 3
    k = ease(t / D)
    look(cam, vlerp((-2.0, -6.5, 2.0), (-1.0, -4.0, 3.4), k), vlerp((6.0, 0.0, 3.8), (6.0, 0.0, 4.6), k), lens=24)
    if 0 < a < 0.45:
        cam.location.z += 0.06 * math.sin(t * 60); cam.location.y += 0.05 * math.cos(t * 47)


def shot5(t, D):
    # closing: crane up past the giant lollipop (daisy on top) to the sea and the sunset horizon
    BIG.scale = (1, 1, 1); BIG.rotation_euler = (0, 0, 0.4 * t); BIGE.rotation_euler = (0, -math.pi / 2, 0)
    pose_stand(DALI, wave="L", t=t)
    k = ease(t / D)
    look(cam, vlerp((-1.0, -4.0, 1.5), (-6.0, -2.0, 7.5), k), vlerp((5.0, 0.0, 3.6), (40.0, 0.0, 3.0), k), lens=24)


def anim_water(t):
    mp = bpy.data.materials["water"].node_tree.nodes.get("wmap"); mp.inputs["Location"].default_value = (t * 0.4, t * 0.15, t * 0.2)


FN = {1: shot1, 2: shot2, 3: shot3, 4: shot4, 5: shot5}[SHOT]
cam.data.shift_y = {1: 0.05, 2: 0.02, 3: -0.08, 4: 0.08, 5: -0.04}[SHOT]
od = os.path.join(OUT, f"s{SHOT}"); os.makedirs(od, exist_ok=True)
nfr = int(round(DUR * FPS))
frames = range(nfr) if not PREVIEW else [0, nfr // 3, 2 * nfr // 3, nfr - 1]
T0 = time.time()
for fi in frames:
    path = os.path.join(od, f"{fi + 1:04d}.jpg")
    if os.path.exists(path) and not PREVIEW: continue
    FN(fi / FPS, DUR); anim_water(fi / FPS)
    bpy.context.view_layer.update()
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
print(f"SHOT {SHOT} done {len(frames)} frames in {time.time() - T0:.0f}s")
