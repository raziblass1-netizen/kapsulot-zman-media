"""Render one shot of the 3D short 040: Irving Berlin (Israel Beilin, a cantor's son) wrote "White Christmas".
Toy-diorama look, Blender Cycles.  usage: python3.11 shots.py -- SHOT OUTDIR [fps] [preview]"""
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


def night_sky(col=(0.012, 0.02, 0.06), strength=1.0):
    w = bpy.context.scene.world; N = w.node_tree.nodes; L = w.node_tree.links
    bg = N.get("Background")
    for n in list(N):
        if n.type == "TEX_SKY": N.remove(n)
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sep.inputs[0])
    cr = N.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.5; cr.color_ramp.elements[0].color = (0.09, 0.08, 0.16, 1)
    cr.color_ramp.elements[1].position = 0.62; cr.color_ramp.elements[1].color = (*col, 1)
    L.new(sep.outputs["Z"], cr.inputs[0]); L.new(cr.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = strength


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


def city_mat(name, wall, lit=(1.0, 0.75, 0.4), scale=1.6, bias=0.45, emit=2.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = N.get("Principled BSDF"); b.inputs["Roughness"].default_value = 0.8
    tc = N.new("ShaderNodeTexCoord"); br = N.new("ShaderNodeTexBrick")
    br.offset = 0.0; br.squash = 1.0
    br.inputs["Color1"].default_value = (*lit, 1); br.inputs["Color2"].default_value = (0.03, 0.035, 0.05, 1)
    br.inputs["Mortar"].default_value = (*wall, 1); br.inputs["Scale"].default_value = scale
    br.inputs["Mortar Size"].default_value = 0.08; br.inputs["Bias"].default_value = bias
    br.inputs["Brick Width"].default_value = 0.55; br.inputs["Row Height"].default_value = 0.5
    sx = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sx.inputs[0])
    ad = N.new("ShaderNodeMath"); ad.operation = "ADD"; L.new(sx.outputs["X"], ad.inputs[0]); L.new(sx.outputs["Y"], ad.inputs[1])
    cb = N.new("ShaderNodeCombineXYZ"); L.new(ad.outputs[0], cb.inputs["X"]); L.new(sx.outputs["Z"], cb.inputs["Y"])
    L.new(cb.outputs[0], br.inputs["Vector"])
    L.new(br.outputs["Color"], b.inputs["Base Color"])
    L.new(br.outputs["Color"], b.inputs["Emission Color"])
    # only the lit windows glow: emission strength from the brick colour's brightness
    sep = N.new("ShaderNodeSeparateColor"); L.new(br.outputs["Color"], sep.inputs[0])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.6; mr.inputs["From Max"].default_value = 0.9
    mr.inputs["To Max"].default_value = emit
    L.new(sep.outputs[0], mr.inputs["Value"]); L.new(mr.outputs["Result"], b.inputs["Emission Strength"])
    return m


def water_mat():
    m = bpy.data.materials.new("water"); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = N.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (0.02, 0.07, 0.1, 1); b.inputs["Roughness"].default_value = 0.08
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.name = "wmap"
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.35; nz.inputs["Detail"].default_value = 6
    L.new(tc.outputs["Object"], mp.inputs["Vector"]); L.new(mp.outputs["Vector"], nz.inputs["Vector"])
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.35
    L.new(nz.outputs["Fac"], bump.inputs["Height"]); L.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def snow_ground(size=600):
    bpy.ops.mesh.primitive_plane_add(size=size); g = bpy.context.object; g.name = "snow"
    m = bpy.data.materials.new("snowmat"); m.use_nodes = True
    N = m.node_tree.nodes; Lk = m.node_tree.links; b = N.get("Principled BSDF")
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.0; nz.inputs["Detail"].default_value = 8
    cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.62, 0.68, 0.8, 1); cr.color_ramp.elements[1].color = (0.92, 0.94, 1.0, 1)
    Lk.new(nz.outputs["Fac"], cr.inputs[0]); Lk.new(cr.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.7
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.4
    Lk.new(nz.outputs["Fac"], bump.inputs["Height"]); Lk.new(bump.outputs["Normal"], b.inputs["Normal"])
    g.data.materials.append(m)
    return g


SNOWM = mat("snowcap", (0.9, 0.93, 1.0), 0.6)
PINE = mat("pine", (0.04, 0.17, 0.08), 0.8)
PINE2 = mat("pine2", (0.06, 0.22, 0.1), 0.8)
BARK = mat("bark", (0.25, 0.15, 0.08), 0.9)
PIANO = mat("pianowood", (0.09, 0.04, 0.025), 0.25)
IVORY = mat("ivory", (0.93, 0.9, 0.82), 0.3)
EBONY = mat("ebony", (0.02, 0.02, 0.025), 0.25)
GOLDM = mat("goldm", (1.0, 0.72, 0.18), 0.25, metal=0.9)
BULBS = [glow(f"bulb{i}", c, 6) for i, c in enumerate(((1, 0.15, 0.1), (1, 0.75, 0.2), (0.2, 0.5, 1), (0.2, 1, 0.4), (1, 0.95, 0.8)))]


def xmas_tree(name, loc, s=1.0, bulbs=True, seed=1):
    R = empty(name, loc); rng = random.Random(seed)
    cyl(name + "_tr", (0, 0, 0.3 * s), 0.18 * s, 0.6 * s, BARK, R, verts=10)
    for i, (z, r, h) in enumerate(((0.5, 1.5, 1.6), (1.3, 1.2, 1.4), (2.0, 0.9, 1.2), (2.6, 0.6, 1.0))):
        bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=r * s, radius2=0.0, depth=h * s, location=(0, 0, 0))
        c = bpy.context.object; c.name = f"{name}_c{i}"; c.data.materials.append(PINE if i % 2 else PINE2); c.parent = R
        c.location = (0, 0, (z + h / 2) * s)
        bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=r * s * 0.85, radius2=0.0, depth=h * s * 0.35, location=(0, 0, 0))
        c = bpy.context.object; c.name = f"{name}_sc{i}"; c.data.materials.append(SNOWM); c.parent = R
        c.location = (0, 0, (z + h * 0.88) * s)
    out = []
    if bulbs:
        for i in range(46):
            zz = rng.uniform(0.6, 3.3); rr = max(0.1, 1.45 * (1 - (zz - 0.5) / 3.2)) * 0.98
            a = rng.uniform(0, math.tau)
            out.append(ell(f"{name}_b{i}", (math.cos(a) * rr * s, math.sin(a) * rr * s, zz * s), (0.07 * s,) * 3, BULBS[i % 5], R, seg=8))
        star = ell(name + "_star", (0, 0, 3.75 * s), (0.22 * s, 0.08 * s, 0.22 * s), glow("star", (1, 0.8, 0.3), 10), R, seg=12)
        out.append(star)
    return R, out


def lamp(name, loc, h=3.2):
    R = empty(name, loc)
    iron = mat("lampiron", (0.06, 0.06, 0.07), 0.4, metal=0.7)
    cyl(name + "_p", (0, 0, h / 2), 0.06, h, iron, R, verts=8)
    box(name + "_box", (0, 0, h + 0.18), (0.3, 0.3, 0.36), iron, R, bevel=0.02)
    ell(name + "_g", (0, 0, h + 0.18), (0.13, 0.13, 0.15), glow("lampglow", (1, 0.75, 0.4), 12), R, seg=10)
    point(name + "_L", (loc[0], loc[1], h + 0.1), 120, (1, 0.7, 0.4), 0.15)
    return R


def brownstones(x, y0, y1, rot=0.0, seed=2, depth=6):
    rng = random.Random(seed)
    walls = [city_mat(f"bs{i}", c, scale=1.0, bias=0.2 + 0.1 * i, emit=3.0) for i, c in enumerate(((0.32, 0.16, 0.1), (0.4, 0.22, 0.14), (0.28, 0.2, 0.17)))]
    y = y0
    while y < y1:
        w = rng.uniform(3.0, 4.5); h = rng.uniform(5, 9)
        b = box(f"bs_{x}_{y:.1f}", (x, y + w / 2, h / 2), (depth, w - 0.1, h), walls[int(y) % 3], bevel=0.03)
        box(f"bsr_{x}_{y:.1f}", (x, y + w / 2, h + 0.12), (depth + 0.2, w, 0.25), SNOWM, bevel=0.02)
        y += w


def skyline(xc, seed=5, n=40, spread=160, dist=(70, 120)):
    rng = random.Random(seed)
    ms = [city_mat(f"sky{i}", c, scale=1.2, bias=0.1 + 0.12 * i, emit=2.2) for i, c in enumerate(((0.16, 0.17, 0.22), (0.22, 0.2, 0.2), (0.12, 0.13, 0.17)))]
    for i in range(n):
        h = rng.uniform(8, 22) if rng.random() < 0.85 else rng.uniform(24, 34)
        x = xc + rng.uniform(dist[0], dist[1]); y = rng.uniform(-spread / 2, spread / 2)
        w = rng.uniform(4, 9)
        box(f"tw{i}", (x, y, h / 2), (w, w, h), ms[i % 3], bevel=0.0)
        if h > 24:
            bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=w * 0.7, radius2=0.0, depth=w * 0.9, location=(x, y, h + w * 0.45))
            c = bpy.context.object; c.data.materials.append(mat("greenroof", (0.25, 0.45, 0.38), 0.6)); c.rotation_euler = (0, 0, math.pi / 4)


def moon(loc, r=6):
    ell("moon", loc, (r, r, r), glow("moonm", (1, 0.96, 0.85), 3.0), seg=24)


def stars(n=160, seed=9, R0=400):
    rng = random.Random(seed); sm = glow("starm", (1, 1, 1), 6)
    for i in range(n):
        a = rng.uniform(-1.2, 1.2); el = rng.uniform(0.12, 0.9)
        ell(f"st{i}", (math.cos(a) * math.cos(el) * R0, math.sin(a) * math.cos(el) * R0, math.sin(el) * R0), (rng.uniform(0.6, 1.3),) * 3, sm, seg=6)


FLAKES = []
def snowfall(center, n=160, box_=(14, 14, 9), seed=4, size=0.025):
    rng = random.Random(seed); fm = glow("flake", (0.95, 0.97, 1.0), 1.2)
    for i in range(n):
        o = ell(f"fl{i}", (0, 0, 0), (size,) * 3, fm, seg=6)
        FLAKES.append((o, rng.uniform(-box_[0] / 2, box_[0] / 2), rng.uniform(-box_[1] / 2, box_[1] / 2), rng.uniform(0, box_[2]), rng.uniform(0.5, 1.0), rng.uniform(0, 6.28)))
    return center, box_


def snow_step(t, center, box_):
    cx, cy, cz = center
    for o, x, y, z0, sp, ph in FLAKES:
        z = (z0 - t * sp) % box_[2]
        o.location = (cx + x + 0.25 * math.sin(t * 1.3 + ph), cy + y + 0.2 * math.cos(t * 1.1 + ph), cz + z)


def upright_piano(name, loc, rz=0.0):
    """Upright piano, keyboard faces +X (player stands at -X... we rotate as needed). Returns root and key parent."""
    R = empty(name, loc); R.rotation_euler = (0, 0, rz)
    box(name + "_body", (0.0, 0, 0.7), (0.55, 1.5, 1.4), PIANO, R, bevel=0.03)
    box(name + "_lid", (0.02, 0, 1.42), (0.62, 1.56, 0.05), PIANO, R, bevel=0.01)
    box(name + "_shelf", (0.42, 0, 0.72), (0.32, 1.5, 0.05), PIANO, R, bevel=0.01)
    box(name + "_keys", (0.43, 0, 0.765), (0.22, 1.3, 0.04), IVORY, R, bevel=0.005)
    for i in range(26):
        if i % 7 in (2, 6): continue
        box(name + f"_bk{i}", (0.38, -0.65 + (i + 1) * 1.3 / 27, 0.79), (0.13, 0.025, 0.03), EBONY, R, bevel=0.003)
    for dy in (-0.7, 0.7):
        box(name + f"_leg{dy}", (0.5, dy, 0.36), (0.07, 0.07, 0.72), PIANO, R, bevel=0.01)
    box(name + "_music", (0.25, 0, 1.0), (0.04, 0.5, 0.34), IVORY, R, rot=(0, -0.25, 0), bevel=0.0)
    return R


def berlin_fig(name, height=0.62, coat=(0.12, 0.12, 0.16)):
    return figure(name, skin="light", shirt=coat, shorts=(0.1, 0.1, 0.12), hair=(0.06, 0.04, 0.03), height=height,
                  moustache=False, hat=None, long_sleeves=True, long_pants=True, shoes=(0.05, 0.05, 0.05), slim=0.95)


def square_set(seed=3):
    """Snowy 1940s New York square at night: tree, lamps, piano, brownstones, skyline horizon, moon, stars."""
    night_sky(); set_sun(25, -40, energy=0.9, col=(0.6, 0.7, 1.0), sky_strength=1.0)
    snow_ground()
    T, B = xmas_tree("tree", (5.0, 2.5, 0), 1.5, seed=seed)
    lamp("lampA", (2.5, -3.6, 0)); lamp("lampB", (7.0, -3.0, 0)); lamp("lampC", (3.0, 6.0, 0))
    brownstones(17, -30, 30, seed=seed)
    for yy in (-16, 16):
        for i in range(6): box(f"side{yy}{i}", (-4 + i * 5.2, yy + (2 if yy > 0 else -2), 3.5), (5, 4, 7), city_mat(f"sidem{yy}{i}", (0.3, 0.18, 0.12), scale=2.2, bias=0.3, emit=3.0), bevel=0.03)
    skyline(17, n=46, dist=(30, 110))
    moon((-160, 60, 110), 9); stars()
    rng = random.Random(seed)
    for i in range(22):
        ell(f"drift{i}", (rng.uniform(-10, 10), rng.choice((-1, 1)) * rng.uniform(3, 12), 0), (rng.uniform(0.4, 1.2), rng.uniform(0.4, 1.2), rng.uniform(0.15, 0.35)), SNOWM, seg=12)
    for i in range(8):
        xmas_tree(f"pt{i}", (rng.uniform(11, 13), rng.uniform(-20, 20), 0), rng.uniform(0.5, 0.8), bulbs=(i % 2 == 0), seed=i)
    for i in range(3):  # benches
        box(f"bench{i}", (9.0, -4 + i * 3.5, 0.45), (0.5, 1.6, 0.08), mat("benchw", (0.35, 0.2, 0.1), 0.8), bevel=0.01)
        box(f"benchs{i}", (9.0, -4 + i * 3.5, 0.52), (0.5, 1.6, 0.05), SNOWM, bevel=0.01)
    area("treeglow", (1, -1, 5), (5, 2.5, 2.5), 500, 6, (1, 0.75, 0.5))
    area("fill", (-6, -8, 6), (1, 0, 1), 450, 8, (0.55, 0.65, 1.0))
    return T, B


# ------------------------------------------------------------------ build
if SHOT in (1, 4, 5):
    T, BULB = square_set()
    P = upright_piano("piano", (1.0, -1.0, 0), rz=math.pi)   # keyboard faces -X... rotated so keyboard faces -X
    BER = berlin_fig("berlin", height=0.62)
    BER["root"].rotation_euler = (0, 0, math.pi)
    box("stool", (-0.3, -1.0, 0.17), (0.32, 0.32, 0.34), PIANO, bevel=0.02)
    point("pianolamp", (-0.4, -1.8, 1.9), 80, (1, 0.75, 0.45), 0.2)
    SC, SB = snowfall((0.0, -1.0, 0.0), n=200, box_=(14, 14, 8))
    if SHOT == 4:
        REC = empty("record", (5.0, 2.5, -20))
        cyl("rec_disc", (0, 0, 0), 1.6, 0.06, EBONY, REC, rot=(0, math.pi / 2, 0), verts=64)
        for rr in (1.45, 1.25, 1.05, 0.85):
            torus(f"rec_g{rr}", (-0.035, 0, 0), rr, 0.008, mat("groove", (0.15, 0.15, 0.17), 0.2), REC, rot=(0, math.pi / 2, 0))
        cyl("rec_label", (-0.04, 0, 0), 0.55, 0.02, GOLDM, REC, rot=(0, math.pi / 2, 0), verts=48)
        cyl("rec_rim", (0.0, 0, 0), 1.62, 0.04, GOLDM, REC, rot=(0, math.pi / 2, 0), verts=64)
        point("recglow", (2, 0, 7), 0, (1, 0.8, 0.4), 0.5)
        SPARK = [ell(f"spark{i}", (0, 0, -20), (0.06, 0.06, 0.06), glow("spark", (1, 0.85, 0.4), 12), seg=6) for i in range(30)]
        CROWD = []
        cols = [(0.6, 0.1, 0.1), (0.1, 0.25, 0.5), (0.2, 0.4, 0.2), (0.45, 0.35, 0.25), (0.5, 0.45, 0.6)]
        for i in range(7):
            f = figure(f"cr{i}", skin=["light", "pale", "tan", "dark"][i % 4], shirt=cols[i % 5], shorts=(0.12, 0.12, 0.16), hair=(0.1, 0.07, 0.05),
                       height=0.58, moustache=(i % 3 == 0), hat=("bowler" if i % 2 else "ladyhat" if i % 3 == 0 else None), long_sleeves=True, long_pants=True, dress=(i % 3 == 0))
            CROWD.append(f)

if SHOT == 2:
    set_sun(6, -70, energy=3.2, col=(1.0, 0.62, 0.38), sky_strength=0.18)
    bpy.ops.mesh.primitive_plane_add(size=2000); wt = bpy.context.object; wt.name = "sea"; wt.data.materials.append(water_mat())
    skyline(30, seed=7, n=70, spread=160, dist=(55, 120))
    # Manhattan shore strip + docks
    box("shore", (105, 0, 0.3), (60, 240, 1.2), mat("shore", (0.35, 0.33, 0.3), 0.9), bevel=0)
    for i in range(10): box(f"pier{i}", (72, -80 + i * 16, 0.5), (8, 2.5, 0.6), mat("pierw", (0.35, 0.25, 0.15), 0.8), bevel=0.02)
    rr = random.Random(2)
    for i in range(10): tree(f"shtree{i}", (rr.uniform(78, 90), rr.uniform(-60, 60), 0.9), rr.uniform(1.0, 1.5), rng=rr)
    # Liberty island with a simplified statue
    ell("island", (30, 24, -0.8), (10, 9, 2.0), mat("isle", (0.22, 0.32, 0.14), 0.9), seg=24)
    LIB = empty("liberty", (30, 24, 0.8)); LIB.rotation_euler = (0, 0, -2.3)
    box("lib_base", (0, 0, 1.5), (4, 4, 3), mat("libstone", (0.7, 0.62, 0.5), 0.85), LIB, bevel=0.05)
    box("lib_ped", (0, 0, 4.3), (2.4, 2.4, 2.6), mat("libstone", (0.7, 0.62, 0.5), 0.85), LIB, bevel=0.05)
    VERD = mat("verdigris", (0.35, 0.62, 0.52), 0.6)
    bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=0.9, radius2=0.45, depth=3.6, location=(0, 0, 0))
    c = bpy.context.object; c.data.materials.append(VERD); c.parent = LIB; c.location = (0, 0, 7.4)
    ell("lib_head", (0, 0, 9.6), (0.42, 0.42, 0.5), VERD, LIB)
    for i in range(7):
        a = i / 7 * math.pi - math.pi / 2
        bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.08, radius2=0.0, depth=0.6, location=(0, 0, 0))
        c = bpy.context.object; c.data.materials.append(VERD); c.parent = LIB; c.location = (0, math.sin(a) * 0.35, 10.0 + math.cos(a) * 0.3); c.rotation_euler = (-a, 0, 0)
    cyl("lib_arm", (0, -0.55, 10.4), 0.16, 2.4, VERD, LIB, rot=(0.15, 0, 0))
    ell("lib_torch", (0, -0.75, 11.7), (0.25, 0.25, 0.35), glow("torch", (1, 0.75, 0.25), 14), LIB)
    box("lib_tab", (0.3, 0.55, 8.6), (0.2, 0.5, 0.8), VERD, LIB)
    # steamship
    SHIP = empty("ship", (0, 0, 0))
    HULL = mat("hull", (0.06, 0.06, 0.08), 0.5)
    box("sh_hull", (0, 0, 0.9), (18, 3.2, 2.2), HULL, SHIP, bevel=0.3)
    box("sh_red", (0, 0, 0.0), (18.05, 3.25, 0.5), mat("redhull", (0.5, 0.08, 0.06), 0.6), SHIP, bevel=0.2)
    ell("sh_bow", (9.0, 0, 0.9), (1.6, 1.6, 1.1), HULL, SHIP)
    box("sh_deck", (0, 0, 2.05), (17, 3.0, 0.1), mat("deck", (0.55, 0.42, 0.28), 0.8), SHIP, bevel=0)
    WH = mat("superw", (0.92, 0.9, 0.84), 0.6)
    box("sh_sup", (-1, 0, 2.9), (8, 2.4, 1.6), WH, SHIP, bevel=0.05)
    box("sh_sup2", (-0.5, 0, 4.0), (4.5, 2.0, 0.9), WH, SHIP, bevel=0.05)
    for i in range(14): box(f"sh_win{i}", (-4.6 + i * 0.6, 1.21, 2.9), (0.3, 0.03, 0.3), glow("portw", (1, 0.8, 0.5), 3), SHIP, bevel=0)
    FUN = []
    for i, x in enumerate((-2.5, 1.0)):
        cyl(f"sh_f{i}", (x, 0, 5.4), 0.55, 2.6, mat("funnel", (0.75, 0.15, 0.08), 0.5), SHIP, verts=20)
        cyl(f"sh_ft{i}", (x, 0, 6.6), 0.57, 0.4, HULL, SHIP, verts=20)
        FUN.append(x)
    for i, x in enumerate((-7.5, 6.5)): cyl(f"sh_mast{i}", (x, 0, 4.5), 0.08, 5, mat("mast", (0.4, 0.3, 0.2), 0.7), SHIP, verts=8)
    PASS = []
    cols = [(0.4, 0.3, 0.25), (0.2, 0.25, 0.4), (0.55, 0.15, 0.15), (0.3, 0.3, 0.3), (0.6, 0.55, 0.4)]
    for i in range(9):
        f = figure(f"pa{i}", skin=["light", "pale", "tan"][i % 3], shirt=cols[i % 5], shorts=(0.15, 0.15, 0.18), hair=(0.12, 0.08, 0.05),
                   height=0.75 if i != 4 else 0.5, moustache=(i % 2 == 0), hat=("flatcap" if i % 3 == 0 else "ladyhat" if i % 3 == 1 else None),
                   long_sleeves=True, long_pants=True, dress=(i % 3 == 1))
        f["root"].parent = SHIP; f["root"].location = (2.5 + (i % 5) * 1.1, 0.9 + 0.35 * (i // 5), 2.1); f["root"].rotation_euler = (0, 0, -math.pi / 2)
        PASS.append(f)
    SMOKE = [ell(f"smoke{i}", (0, 0, -30), (0.7, 0.7, 0.6), mat("smoke", (0.55, 0.53, 0.52), 0.95), seg=10) for i in range(16)]
    GULL = []
    for i in range(5):
        g = empty(f"gull{i}", (0, 0, -30))
        for sd in (-1, 1): box(f"gw{i}{sd}", (0, 0.2 * sd, 0), (0.12, 0.4, 0.03), mat("gullw", (0.95, 0.95, 0.95), 0.6), g, rot=(0.3 * sd, 0, 0), bevel=0)
        GULL.append(g)
    BUOY = [cyl(f"buoy{i}", (rng_x, rng_y, 0.3), 0.3, 1.0, mat("buoy", (0.85, 0.2, 0.1), 0.5), verts=10) for i, (rng_x, rng_y) in enumerate(((-8, 10), (12, 14), (20, -14)))]

if SHOT == 3:
    # interior: Berlin at his special piano at night, snowy street outside the window
    night_sky(); set_sun(10, -40, energy=0.25, col=(0.6, 0.7, 1.0), sky_strength=1.0)
    WALL = mat("wallpaper", (0.42, 0.18, 0.14), 0.85)
    FLOOR = mat("floorw", (0.32, 0.18, 0.09), 0.6)
    box("floor", (0, 0, -0.05), (8, 8, 0.1), FLOOR, bevel=0)
    box("rug", (-0.8, 0, 0.005), (2.4, 2.8, 0.01), mat("rug", (0.45, 0.06, 0.08), 0.9), bevel=0)
    # back wall at x=+1.0 with a big window at y in [0.9, 2.6], z in [0.9, 2.6]
    box("wbL", (1.05, -2.0, 1.6), (0.1, 4.2, 3.2), WALL, bevel=0)
    box("wbR", (1.05, 3.4, 1.6), (0.1, 1.6, 3.2), WALL, bevel=0)
    box("wbB", (1.05, 1.75, 0.45), (0.1, 1.7, 0.9), WALL, bevel=0)
    box("wbT", (1.05, 1.75, 2.9), (0.1, 1.7, 0.6), WALL, bevel=0)
    FR = mat("frame", (0.9, 0.88, 0.82), 0.5)
    for zz in (0.9, 2.6): box(f"wf{zz}", (1.0, 1.75, zz), (0.14, 1.8, 0.08), FR, bevel=0.01)
    for yy in (0.9, 1.75, 2.6): box(f"wfv{yy}", (1.0, yy, 1.75), (0.14, 0.06, 1.8), FR, bevel=0.01)
    box("wfm", (1.0, 1.75, 1.75), (0.14, 1.8, 0.05), FR, bevel=0.01)
    box("sill", (0.92, 1.75, 0.88), (0.3, 1.9, 0.06), FR, bevel=0.01)
    box("wsideL", (-1.2, -4.0, 1.6), (4.6, 0.1, 3.2), WALL, bevel=0)
    box("wainscot", (1.0, -2.0, 0.4), (0.12, 4.2, 0.8), mat("wains", (0.3, 0.16, 0.08), 0.5), bevel=0.01)
    for i, (yy, zz) in enumerate(((-1.6, 1.9), (-2.7, 2.0))):  # framed pictures
        box(f"pic{i}", (0.98, yy, zz), (0.04, 0.6, 0.45), GOLDM, bevel=0.01)
        box(f"picc{i}", (0.96, yy, zz), (0.02, 0.5, 0.35), mat(f"picm{i}", (0.15, 0.3, 0.45) if i else (0.5, 0.35, 0.15), 0.6), bevel=0)
    # outside: snowy street, brownstones, skyline, moon
    snow_ground();
    box("street", (6, 0, 0.01), (5, 80, 0.02), mat("streetm", (0.35, 0.37, 0.45), 0.8), bevel=0)
    brownstones(14, -30, 30, seed=5)
    skyline(10, seed=11, n=40, dist=(40, 100))
    moon((140, 70, 60), 8); stars(seed=3)
    for i in range(4): lamp(f"slamp{i}", (4.0, -6 + i * 5, 0))
    for i in range(5): xmas_tree(f"ot{i}", (8.5, -8 + i * 4.5, 0), 0.45, bulbs=(i % 2 == 0), seed=i)
    SC, SB = snowfall((6.0, 2.0, 0.0), n=140, box_=(8, 12, 7), size=0.04)
    # the special piano against the wall, keyboard facing -X
    PR = empty("pianoR", (0.6, 0, 0))
    box("p_body", (0, 0, 0.7), (0.55, 1.6, 1.4), PIANO, PR, bevel=0.03)
    box("p_lid", (0.0, 0, 1.42), (0.62, 1.66, 0.05), PIANO, PR, bevel=0.01)
    box("p_shelf", (-0.42, 0, 0.7), (0.32, 1.62, 0.06), PIANO, PR, bevel=0.01)
    for dy in (-0.78, 0.78):
        box(f"p_cheek{dy}", (-0.44, dy, 0.8), (0.34, 0.06, 0.16), PIANO, PR, bevel=0.01)
        box(f"p_leg{dy}", (-0.52, dy, 0.35), (0.07, 0.07, 0.7), PIANO, PR, bevel=0.01)
    box("p_music", (-0.26, 0, 1.0), (0.03, 0.55, 0.36), IVORY, PR, rot=(0, 0.25, 0), bevel=0)
    for i in range(5): box(f"p_note{i}", (-0.28, -0.2 + i * 0.08 * 0, 0.9 + i * 0.05), (0.005, 0.45, 0.008), EBONY, PR, rot=(0, 0.25, 0), bevel=0)
    KB = empty("keyboard", (-0.43, 0, 0.75), PR)
    NW = 36; KW = 1.44 / NW
    WKEYS = []; BKEYS = []
    for i in range(NW):
        WKEYS.append(box(f"wk{i}", (0, -0.72 + (i + 0.5) * KW, 0.0), (0.22, KW * 0.92, 0.03), IVORY, KB, bevel=0.003))
    BKG = glow("blackglow", (1.0, 0.7, 0.2), 0.0)
    for i in range(NW - 1):
        if i % 7 in (2, 6): continue
        o = box(f"bk{i}", (0.045, -0.72 + (i + 1) * KW, 0.03), (0.13, KW * 0.55, 0.035), EBONY, KB, bevel=0.003)
        BKEYS.append(o)
    # the lever (the "magic" handle under the keyboard on the left cheek)
    LEV = empty("lever", (-0.55, -0.7, 0.62), PR)
    cyl("lev_rod", (0, 0, 0.16), 0.02, 0.34, GOLDM, LEV, verts=10)
    ell("lev_knob", (0, 0, 0.34), (0.045, 0.045, 0.045), mat("levknob", (0.1, 0.05, 0.03), 0.3), LEV)
    LGL = point("levglow", (-0.75, -0.7, 0.9), 0, (1, 0.75, 0.3), 0.05)
    point("candleL", (-0.25, 0.75, 1.55), 25, (1, 0.7, 0.4), 0.1)
    for dy in (-0.7, 0.7):
        cyl(f"cand{dy}", (0.4, dy, 1.53), 0.025, 0.16, IVORY, verts=8)
        ell(f"flame{dy}", (0.4, dy, 1.65), (0.02, 0.02, 0.04), glow("flame", (1, 0.75, 0.3), 12), seg=8)
    box("bench", (-0.95, 0, 0.25), (0.4, 0.9, 0.5), PIANO, bevel=0.02)
    BER = berlin_fig("berlin", height=0.78, coat=(0.14, 0.14, 0.2))
    BER["root"].location = (-1.07, -0.1, -0.2)
    ell("tie", (0.0, 0, 0), (0.001,) * 3, PIANO)  # placeholder
    area("key3", (-3, -3, 3.2), (0, 0, 0.9), 160, 3, (1, 0.8, 0.6))
    area("rim3", (-1, 3, 3), (0, 0, 1.0), 70, 2, (0.6, 0.7, 1.0))
    point("lampint", (-1.8, 1.4, 2.2), 70, (1, 0.7, 0.45), 0.3)
    area("outside", (5, 1.5, 6), (8, 1.5, 0), 200, 8, (0.55, 0.65, 1.0))


def stand_pose_t(f, t, ph=0.0):
    pose_stand(f); f["head"].rotation_euler = (0, 0, 0.2 * math.sin(t * 1.3 + ph))


def play_piano(f, t, base_z, energy=1.0):
    pose_sit(f)
    f["root"].location.z = base_z
    for key, sg in (("L", 1), ("R", -1)):
        sh, el, _ = f["arms"][key]
        sh.rotation_euler = (0.15 * sg + 0.12 * energy * math.sin(t * 5 + sg), -1.05, 0)
        el.rotation_euler = (0.1 * energy * math.sin(t * 7 + sg), -0.55 + 0.12 * energy * math.sin(t * 9 + sg * 2), 0)
    f["head"].rotation_euler = (0.06 * math.sin(t * 2.2), 0.1 + 0.05 * math.sin(t * 4.4), 0)
    f["body"].rotation_euler = (0.05 * math.sin(t * 2.2), 0.08, 0)


# ------------------------------------------------------------------ shots
def shot1(t, D):
    # hook: night square, tree lights twinkle, pianist plays in the snow; camera pushes in from low
    snow_step(t, SC, SB)
    BER["root"].location.x = -0.25; BER["root"].location.y = -1.0
    BER["root"].rotation_euler = (0, 0, 0)
    play_piano(BER, t, base_z=-0.12)
    for i, b in enumerate(BULB[:-1]):
        b.scale = (0.07 * 1.5 * (0.7 + 0.5 * (math.sin(t * 6 + i * 1.7) > 0)),) * 3
    k = ease(t / D)
    look(cam, vlerp((-4.6, -5.2, 1.0), (-3.4, -4.0, 1.25), k), (2.8, 0.6, 2.0), lens=24)


def shot4(t, D):
    # 1940 "White Christmas": a giant golden record rises over the tree and spins; crowd cheers; sparks at the record line
    snow_step(t, SC, SB)
    BER["root"].location.x = -0.25; BER["root"].location.y = -1.0; BER["root"].rotation_euler = (0, 0, 0)
    play_piano(BER, t, base_z=-0.12, energy=0.6)
    r = pop((t - 0.4) / 1.4)
    REC.location = (5.0, 2.5, (-10 + (10 + 7.0) * min(1, r)) if r > 0 else -20)
    REC.scale = (max(r, 0.001),) * 3
    REC.rotation_euler = (t * 3.0, 0, 0)
    for i, b in enumerate(BULB[:-1]):
        b.scale = (0.07 * 1.5 * (0.7 + 0.5 * (math.sin(t * 8 + i * 1.7) > 0)),) * 3
    bpy.data.objects["recglow"].data.energy = 900 * min(1, max(0, r))
    for i, f in enumerate(CROWD):
        a = -1.0 + i * 0.33
        f["root"].location = (2.2 + 0.7 * (i % 2), 4.2 + i * 0.75, 0); f["root"].rotation_euler = (0, 0, -0.6)
        pose_stand(f)
        if t > PUNCH4:
            j = abs(math.sin((t - PUNCH4) * 7 + i))
            f["root"].location.z = 0.15 * j
            for key, sg in (("L", 1), ("R", -1)):
                sh, el, _ = f["arms"][key]; sh.rotation_euler = (2.5 * sg, 0, 0); el.rotation_euler = (0.3 * sg, 0, 0)
            mouth_open(f, 1.0)
        else:
            f["head"].rotation_euler = (0, -0.35, 0.1 * math.sin(t + i))
    for i, s in enumerate(SPARK):
        if t < PUNCH4: s.location = (0, 0, -20); continue
        a = t - PUNCH4; ang = i / len(SPARK) * math.tau
        rr = 1.8 + 3.0 * ease(a / 1.2)
        s.location = (4.8, 2.5 + math.cos(ang) * rr, 7.0 + math.sin(ang) * rr - 0.8 * a * a)
        s.scale = (0.08 * max(0, 1 - a / 2.0),) * 3
    k = ease(t / D)
    look(cam, vlerp((-6.5, -5.0, 1.3), (-8.0, -4.0, 2.6), k), vlerp((3.0, 1.0, 4.0), (4.0, 2.0, 6.2), k), lens=24)
    if PUNCH4 < t < PUNCH4 + 0.5:
        cam.location.z += 0.08 * math.sin(t * 60); cam.location.y += 0.06 * math.cos(t * 47)


def shot5(t, D):
    # closing: crane up from the pianist past the glowing tree to the city skyline and moon
    snow_step(t, SC, SB)
    BER["root"].location.x = -0.25; BER["root"].location.y = -1.0; BER["root"].rotation_euler = (0, 0, 0)
    play_piano(BER, t, base_z=-0.12, energy=0.8)
    for i, b in enumerate(BULB[:-1]):
        b.scale = (0.07 * 1.5 * (0.7 + 0.5 * (math.sin(t * 5 + i * 1.7) > 0)),) * 3
    k = ease(t / D)
    look(cam, vlerp((-1.9, -2.9, 1.0), (-8.0, -6.5, 4.0), k), vlerp((0.4, -0.9, 0.95), (4.0, 1.5, 3.2), k), lens=26)


def shot2(t, D):
    # immigrant ship sails into New York harbour at sunset: Liberty, skyline, smoke, gulls
    x = lerp(-14, 6, t / D)
    SHIP.location = (x, 0, 0.1 * math.sin(t * 1.4)); SHIP.rotation_euler = (0.015 * math.sin(t * 1.1), 0.01 * math.sin(t * 0.9), 0)
    for i, f in enumerate(PASS):
        pose_stand(f, wave=("R" if i % 2 == 0 and t > 2.0 else None), t=t + i)
        f["head"].rotation_euler = (0, -0.1, 0.3 * math.sin(t * 0.7 + i))
    for i, s in enumerate(SMOKE):
        age = (t * 1.6 + i * 0.35) % 5.6
        fx = FUN[i % 2]
        s.location = (x + fx - age * 1.5, 0.3 * math.sin(i), 6.9 + age * 0.9)
        sc = 0.5 + age * 0.45; s.scale = (sc, sc, sc * 0.8)
    for i, g in enumerate(GULL):
        g.location = (x + 4 + 3 * math.sin(t * 0.8 + i * 2), -6 + i * 2.5 + 2 * math.cos(t * 0.7 + i), 9 + 1.2 * math.sin(t * 1.5 + i))
        for c in g.children: c.rotation_euler = (0.5 * math.sin(t * 9 + i) * (1 if "1" in c.name[-1:] else -1), 0, 0)
    mp = bpy.data.materials["water"].node_tree.nodes.get("wmap"); mp.inputs["Location"].default_value = (t * 0.4, t * 0.15, t * 0.2)
    look(cam, (x - 9.0, -17.0, 3.0 + 0.6 * ease(t / D)), (x + 9.0, 0, 3.6), lens=22)


PUNCH3 = 4.45  # Bogi: "a special piano with a lever that moves the whole keyboard!"
def shot3(t, D):
    snow_step(t, SC, SB)
    play_piano(BER, t, base_z=-0.2, energy=1.0 if t < PUNCH3 else 0.4)
    # black keys get pressed and glow gold while he plays (only the black ones)
    for i, o in enumerate(BKEYS):
        on = math.sin(t * 9 + i * 2.3) > 0.55 and t < PUNCH3 + 0.2
        o.location.z = 0.03 - (0.012 if on else 0)
        o.data.materials[0] = BKG if on else EBONY
    bpy.data.materials["blackglow"].node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"].default_value = 5.0
    if t >= PUNCH3:
        a = t - PUNCH3
        LEV.rotation_euler = (0, -1.0 * ease(a / 0.35), 0)
        KB.location.y = -0.24 * ease((a - 0.25) / 0.9)
        bpy.data.objects["levglow"].data.energy = 40 * max(0, 1 - abs(a - 0.4) / 0.8)
        BER["head"].rotation_euler = (0, 0.25, -0.5 * ease(a / 0.4))
        mouth_open(BER, 0.6)
    else:
        LEV.rotation_euler = (0, 0, 0); KB.location.y = 0
    k = ease(t / D)
    if t < PUNCH3:
        look(cam, vlerp((-2.7, -2.3, 1.65), (-2.4, -2.0, 1.55), k), (-0.45, 0.0, 0.98), lens=28)
    else:
        a = ease((t - PUNCH3) / 0.6)
        P0 = vlerp((-2.7, -2.3, 1.65), (-2.4, -2.0, 1.55), k)
        look(cam, vlerp(P0, (-2.3, -1.95, 1.45), a), vlerp((-0.45, 0.0, 0.98), (-0.45, -0.1, 0.92), a), lens=28)
    if PUNCH3 < t < PUNCH3 + 0.45:
        cam.location.z += 0.02 * math.sin(t * 60); cam.location.y += 0.015 * math.cos(t * 47)


PUNCH4 = 5.2
FN = {1: shot1, 2: shot2, 3: shot3, 4: shot4, 5: shot5}[SHOT]
cam.data.shift_y = {1: -0.06, 2: 0.04, 3: -0.03, 4: 0.03, 5: -0.06}[SHOT]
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
