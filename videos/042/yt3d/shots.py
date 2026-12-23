"""Render one shot of the 3D Reel 042: Moe Berg, the Jewish baseball catcher sent to Zurich (Dec 1944) to judge
whether Heisenberg's Germany was close to an atomic bomb.  Toy-diorama look, Blender Cycles.
Every shot has a detailed horizon (city lights, trees, harbor + mountain, Alps).  No weapons are shown.
usage: python3.11 shots.py -- SHOT OUTDIR [fps] [preview]"""
import sys, os, time, math, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector, Euler
from world import *

args = sys.argv[sys.argv.index("--") + 1:]
SHOT = int(args[0]); OUT = args[1]; FPS = int(args[2]) if len(args) > 2 else 8
PREVIEW = len(args) > 3 and args[3] == "preview"
DUR = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "durs.json")))[str(SHOT)]
PUNCH3 = 4.4; ROOF4 = 4.7; ORDER7 = 0.6; BOGI7 = 5.26; HOME8 = 4.9; PUNCH8 = 6.0; BOGI9 = 4.43
FONT = "/home/claude/kapsulot-zman-media/tools/fonts/LiberationSans-Bold.ttf"

bpy.ops.wm.read_factory_settings(use_empty=True)
cam, sun = setup_render(res=(432, 768), samples=8)
cam.data.clip_end = 8000
rng = random.Random(42)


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
            n.sun_elevation = math.radians(max(elev, 1)); n.sun_rotation = math.radians(rot + 90)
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


def window_mat(name, wall, lit=(1.0, 0.75, 0.4), scale=1.5, emit=2.5):
    """Brick-texture facade: lit window cells on a dark wall (for distant buildings)."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; b = N.get("Principled BSDF")
    tc = N.new("ShaderNodeTexCoord"); br = N.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = scale; br.inputs["Mortar Size"].default_value = 0.04; br.offset = 0.0
    br.inputs["Color1"].default_value = (*lit, 1); br.inputs["Color2"].default_value = (0.02, 0.02, 0.03, 1)
    br.inputs["Mortar"].default_value = (*wall, 1)
    L.new(tc.outputs["Object"], br.inputs["Vector"])
    nz = N.new("ShaderNodeTexWhiteNoise") if hasattr(bpy.types, "ShaderNodeTexWhiteNoise") else None
    L.new(br.outputs["Color"], b.inputs["Base Color"])
    L.new(br.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = emit
    b.inputs["Roughness"].default_value = 0.8
    return m


def linked(name, src, loc, s=1.0, rz=0.0):
    o = bpy.data.objects.new(name, src.data); bpy.context.collection.objects.link(o)
    o.location = loc; o.scale = (s, s, s) if not isinstance(s, tuple) else s; o.rotation_euler = (0, 0, rz)
    return o


FONTD = None
def text3d(name, body, loc, size, m, parent=None, rot=(math.pi / 2, 0, -math.pi / 2), extrude=0.04):
    global FONTD
    if FONTD is None: FONTD = bpy.data.fonts.load(FONT)
    bpy.ops.object.text_add(location=(0, 0, 0)); o = bpy.context.object; o.name = name
    o.data.body = body; o.data.font = FONTD; o.data.size = size; o.data.extrude = extrude
    o.data.align_x = "CENTER"; o.data.align_y = "CENTER"
    o.data.materials.append(m)
    if parent is not None: o.parent = parent
    o.location = loc; o.rotation_euler = rot
    return o


WIN_SRC = {}
def facade_windows(tag, cx, cy, width, height, face_y, sd, cols=3, rows=3, z0=1.6, dz=2.6):
    """Grid of small window panes on a street-facing wall (face_y = wall plane y, sd = +1/-1 side)."""
    if not WIN_SRC:
        WIN_SRC["lit"] = box("winlit", (0, 0, -999), (0.7, 0.08, 1.0), glow("winglow", (1.0, 0.68, 0.32), 1.1), bevel=0)
        WIN_SRC["dark"] = box("windark", (0, 0, -999), (0.7, 0.08, 1.0), mat("windarkm", (0.04, 0.05, 0.07), 0.2), bevel=0)
    for i in range(cols):
        for j in range(rows):
            z = z0 + j * dz
            if z > height - 0.8: continue
            x = cx - width / 2 + (i + 0.5) * width / cols
            linked(f"w_{tag}_{i}_{j}", WIN_SRC["lit" if rng.random() < 0.6 else "dark"], (x, face_y - sd * 0.02, z))


def stars_moon(moon_loc=(400, -150, 160), n=160, R=900):
    sm = glow("star", (1, 1, 1), 6)
    src = ell("star0", (0, 0, -999), (1.2, 1.2, 1.2), sm, seg=6)
    for i in range(n):
        a = rng.uniform(-1.4, 1.4); e = rng.uniform(0.12, 0.9)
        linked(f"star{i}", src, (R * math.cos(e) * math.cos(a), R * math.cos(e) * math.sin(a), R * math.sin(e)), rng.uniform(0.6, 1.4))
    ell("moon", moon_loc, (14, 14, 14), glow("moonm", (1.0, 0.95, 0.82), 3.5), seg=24)


def night(sky=0.035):
    set_sun(3, -150, energy=0.25, col=(0.5, 0.6, 1.0), sky_strength=sky)


# ------------------------------------------------------------------ materials
WHITE_U = (0.93, 0.92, 0.88); RED = (0.72, 0.05, 0.05); NAVY = (0.06, 0.08, 0.2)
GRASS = mat("grass", (0.08, 0.3, 0.06), 0.9); DIRT = mat("dirt", (0.5, 0.3, 0.16), 0.95); CHALK = mat("chalk", (0.95, 0.95, 0.92), 0.6)
SEAT = mat("seats", (0.12, 0.25, 0.18), 0.7); CONC = mat("concrete", (0.5, 0.5, 0.52), 0.85)
MITT = mat("mitt", (0.42, 0.22, 0.08), 0.5); BALLM = mat("ball", (0.97, 0.96, 0.92), 0.4); STITCH = mat("stitch", (0.75, 0.05, 0.05), 0.5)
WOODB = mat("batwood", (0.75, 0.55, 0.3), 0.45); GOLD = mat("gold", (1.0, 0.72, 0.2), 0.2, metal=1.0)
PAPER = mat("paper", (0.93, 0.9, 0.8), 0.9); STONE = mat("stone", (0.78, 0.74, 0.68), 0.8)
SNOW = mat("snow", (0.92, 0.94, 0.98), 0.7); DARKW = mat("darkwood", (0.25, 0.14, 0.07), 0.6)


def moe(name="moe", height=0.9, outfit="sox"):
    if outfit == "sox":
        f = figure(name, skin="light", shirt=WHITE_U, shorts=WHITE_U, hair=(0.08, 0.06, 0.05), height=height, moustache=False,
                   hat="flatcap", long_sleeves=True, long_pants=True, socks=RED, shoes=(0.05, 0.05, 0.06))
        for o in bpy.data.objects:  # navy cap
            if o.name.startswith(name + "_cap") or o.name.startswith(name + "_brim"): o.data.materials[0] = mat("navycap", NAVY, 0.7)
        # red letters stripe on the chest and red belt
        box(name + "_belt", (0, 0, 0.13 * height), (0.4 * height, 0.5 * height, 0.04 * height), mat("belt", RED, 0.6), f["body"], bevel=0)
        box(name + "_chest", (0.2 * height, 0, 0.45 * height), (0.02, 0.24 * height, 0.05 * height), mat("chestred", RED, 0.6), f["body"], bevel=0)
    elif outfit == "kimono":
        f = figure(name, skin="light", shirt=(0.08, 0.08, 0.1), shorts=(0.08, 0.08, 0.1), hair=(0.08, 0.06, 0.05), height=height, moustache=False,
                   hat=None, long_sleeves=True, long_pants=True, dress=True, shoes=(0.1, 0.07, 0.05))
        for o in bpy.data.objects:
            if o.name == name + "_skirt": o.scale = (o.scale[0] * 0.62, o.scale[1] * 0.62, o.scale[2])
        box(name + "_obi", (0, 0, 0.18 * height), (0.42 * height, 0.52 * height, 0.08 * height), mat("obi", (0.55, 0.45, 0.3), 0.6), f["body"], bevel=0.01)
    else:  # spy: trench coat + fedora
        f = figure(name, skin="light", shirt=(0.62, 0.52, 0.36), shorts=(0.15, 0.14, 0.13), hair=(0.08, 0.06, 0.05), height=height, moustache=False,
                   hat=None, long_sleeves=True, long_pants=True, dress=True, shoes=(0.08, 0.06, 0.05))
        for o in bpy.data.objects:
            if o.name == name + "_skirt": o.scale = (o.scale[0] * 0.62, o.scale[1] * 0.62, o.scale[2])
        hm = mat("fedora", (0.18, 0.16, 0.14), 0.6)
        cyl(name + "_fbrim", (0, 0, 0.15 * height), 0.3 * height, 0.02 * height, hm, f["head"])
        ell(name + "_fcrown", (0, 0, 0.22 * height), (0.19 * height, 0.18 * height, 0.12 * height), hm, f["head"])
        cyl(name + "_fband", (0, 0, 0.18 * height), 0.195 * height, 0.035 * height, mat("fband", (0.05, 0.05, 0.05), 0.6), f["head"])
    return f


def baseball(name, s=0.11):
    R = empty(name)
    ell(name + "_b", (0, 0, 0), (s, s, s), BALLM, R, seg=16)
    torus(name + "_s", (0, 0, 0), s * 1.0, s * 0.08, STITCH, R, rot=(0.5, 0.3, 0))
    return R


def generic_fig(name, shirt, pants, height=0.9, skin="light", hat=None, dress=False):
    return figure(name, skin=skin, shirt=shirt, shorts=pants, hair=(0.1, 0.07, 0.05), height=height, moustache=False, hat=hat,
                  long_sleeves=True, long_pants=True, dress=dress)


# ------------------------------------------------------------------ worlds
def stadium():
    """Night ballpark. Home plate at origin, pitcher at +X 18, outfield wall ~95, city skyline beyond."""
    night(0.04); stars_moon((600, 260, 260))
    bpy.ops.mesh.primitive_plane_add(size=4000, location=(0, 0, -0.01)); g = bpy.context.object; g.data.materials.append(mat("farground", (0.05, 0.08, 0.04), 0.95))
    bpy.ops.mesh.primitive_circle_add(vertices=64, radius=100, fill_type="NGON", location=(0, 0, 0)); fl = bpy.context.object; fl.data.materials.append(GRASS)
    box("infield", (13, 0, 0.005), (19, 19, 0.01), DIRT, rot=(0, 0, math.pi / 4), bevel=0)
    box("infgrass", (13, 0, 0.01), (14, 14, 0.01), GRASS, rot=(0, 0, math.pi / 4), bevel=0)
    cyl("mound", (18.4, 0, 0.0), 2.7, 0.25, DIRT, verts=32)
    box("rubber", (18.4, 0, 0.13), (0.15, 0.6, 0.02), CHALK, bevel=0)
    for i, (x, y) in enumerate(((27.4, 0), (13.7, 13.7), (13.7, -13.7))):
        box(f"base{i}", (x * 0.98, y * 0.98, 0.04), (0.38, 0.38, 0.08), CHALK, rot=(0, 0, math.pi / 4), bevel=0.02)
    box("plate", (0, 0, 0.02), (0.43, 0.43, 0.02), CHALK, bevel=0)
    for sd in (-1, 1):
        box(f"line{sd}", (50, sd * 50, 0.015), (141, 0.1, 0.01), CHALK, rot=(0, 0, sd * math.pi / 4), bevel=0)
        box(f"box{sd}", (0, sd * 0.9, 0.012), (1.8, 0.06, 0.01), CHALK, bevel=0)
    # outfield wall (the tall green wall) + stands around
    for i in range(40):
        a = -0.95 + i * (1.9 / 39); x, y = 98 * math.cos(a), 98 * math.sin(a)
        box(f"wall{i}", (x, y, 3.5 if abs(a) > 0.35 else 6.0), (1.0, 5.2, 7 if abs(a) > 0.35 else 12), mat("greenwall", (0.07, 0.25, 0.12), 0.7), rot=(0, 0, a), bevel=0)
    crowd_src = [ell(f"crs{j}", (0, 0, -999), (0.25, 0.25, 0.4), mat(f"crowd{j}", c, 0.7), seg=8) for j, c in
                 enumerate(((0.8, 0.1, 0.1), (0.9, 0.9, 0.85), (0.15, 0.25, 0.5), (0.6, 0.5, 0.35), (0.2, 0.2, 0.22)))]
    for ring in range(6):
        r = 30 + ring * 1.6; z = 1.0 + ring * 1.0
        for i in range(34):
            a = math.pi * 0.62 + i * (math.pi * 0.76 / 33)
            box(f"st{ring}_{i}", (r * math.cos(a), r * math.sin(a), z / 2), (1.6, 2.9, z), SEAT, rot=(0, 0, a), bevel=0)
            for j in range(3):
                if rng.random() < 0.8:
                    linked(f"cr{ring}_{i}_{j}", rng.choice(crowd_src), ((r - 0.3) * math.cos(a + (j - 1) * 0.025), (r - 0.3) * math.sin(a + (j - 1) * 0.025), z + 0.4))
    # floodlight towers
    for i, (x, y) in enumerate(((-25, 40), (-25, -40), (70, 75), (70, -75))):
        cyl(f"tower{i}", (x, y, 20), 0.5, 40, CONC, verts=10)
        box(f"lamp{i}", (x, y, 41), (1, 7, 3), glow("lampg", (1.0, 0.97, 0.88), 25), bevel=0)
        area(f"flood{i}", (x, y, 40), (10, 0, 0), 60000, 8, (1, 0.96, 0.88))
    # city skyline + trees beyond the outfield
    for i in range(80):
        a = rng.uniform(-math.pi, math.pi); r = rng.uniform(170, 420); h = rng.uniform(15, 70)
        box(f"bld{i}", (r * math.cos(a), r * math.sin(a), h / 2), (rng.uniform(12, 25), rng.uniform(12, 25), h),
            window_mat(f"win{i % 4}", (0.06, 0.06, 0.08), [(1, 0.8, 0.45), (0.9, 0.9, 1.0), (1, 0.7, 0.35), (1, 0.85, 0.6)][i % 4], 0.35, 1.8), rot=(0, 0, a), bevel=0)
    for i in range(40):
        a = rng.uniform(-1.0, 1.0); r = rng.uniform(112, 150)
        tree(f"tr{i}", (r * math.cos(a), r * math.sin(a), 0), rng.uniform(1.6, 2.4), rng=rng)
    for i in range(36):
        a = rng.uniform(math.pi * 0.55, math.pi * 1.45); r = rng.uniform(48, 80)
        tree(f"tb{i}", (r * math.cos(a), r * math.sin(a), 0), rng.uniform(1.8, 2.6), rng=rng)
    ell("hillsN", (900, 0, -40), (200, 900, 90), mat("darkhill", (0.04, 0.06, 0.05), 0.95), seg=32)


def tokyo():
    """Dusk 1934 Tokyo seen from a hospital roof: low city, harbor with ships, a big mountain on the horizon."""
    set_sun(4, -100, energy=3.0, col=(1.0, 0.55, 0.3), sky_strength=0.2)
    bpy.ops.mesh.primitive_plane_add(size=6000, location=(0, 0, -20)); g = bpy.context.object; g.data.materials.append(mat("cityground", (0.15, 0.13, 0.1), 0.95))
    # roof
    box("roof", (0, 0, -0.5), (14, 14, 1), CONC, bevel=0.05)
    box("parapet", (7, 0, 0.45), (0.3, 14, 0.9), CONC, bevel=0.03)
    for sd in (-1, 1): box(f"parapetS{sd}", (0, sd * 7, 0.45), (14, 0.3, 0.9), CONC, bevel=0.03)
    box("hatch", (-3, 2, 0.6), (1.6, 1.6, 1.2), mat("hatch", (0.4, 0.32, 0.25), 0.7), bevel=0.04)
    for i in range(3): cyl(f"vent{i}", (-4 + i * 1.5, -3.5, 0.4), 0.25, 0.8, mat("vent", (0.5, 0.5, 0.5), 0.4, metal=0.6), verts=12)
    # lines of washing / water tank
    cyl("tank", (-5, -5, 1.2), 1.0, 2.4, mat("tank", (0.45, 0.35, 0.28), 0.6), verts=20)
    # city below: many low houses with tiled roofs and a few western buildings
    roofm = [mat(f"jroof{i}", c, 0.6) for i, c in enumerate(((0.18, 0.2, 0.25), (0.25, 0.22, 0.2), (0.35, 0.18, 0.12)))]
    wallm = [mat(f"jwall{i}", c, 0.8) for i, c in enumerate(((0.85, 0.8, 0.7), (0.7, 0.6, 0.48), (0.9, 0.88, 0.82)))]
    hsrc = []
    for j in range(3):
        o = box(f"hsrc{j}", (0, 0, -999), (6, 6, 5), wallm[j], bevel=0)
        hsrc.append(o)
    rsrc = []
    for j in range(3):
        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=5.2, radius2=0.8, depth=3.0, location=(0, 0, -999))
        c = bpy.context.object; c.data.materials.append(roofm[j]); c.rotation_euler = (0, 0, math.pi / 4); rsrc.append(c)
    for i in range(420):
        x = rng.uniform(15, 420); y = rng.uniform(-300, 300)
        if x > 260 and abs(y) < 120: continue   # harbor water
        j = rng.randrange(3); s = rng.uniform(0.8, 1.4)
        h = linked(f"h{i}", hsrc[j], (x, y, -20 + 2.5 * s), s, rng.uniform(-0.2, 0.2))
        r = linked(f"r{i}", rsrc[j], (x, y, -20 + 5 * s + 1.5 * s), s, math.pi / 4 + h.rotation_euler.z)
        if rng.random() < 0.25:
            point(f"lamp{i}", (x - 3.5 * s, y, -20 + 3 * s), 300, (1, 0.65, 0.3), 0.5)
    for i in range(12):
        x = rng.uniform(70, 240); y = rng.uniform(-200, 200); h = rng.uniform(10, 17)
        box(f"west{i}", (x, y, -20 + h / 2), (9, 9, h), mat(f"twest{i % 2}", [(0.75, 0.7, 0.62), (0.6, 0.45, 0.35)][i % 2], 0.8), bevel=0)
    for i in range(40):
        tree(f"tk{i}", (rng.uniform(20, 250), rng.uniform(-250, 250), -20), rng.uniform(1.5, 2.5), rng=rng)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(600, 0, -19.5)); w = bpy.context.object; w.scale = (700, 250, 1)
    w.data.materials.append(mat("harbor", (0.08, 0.13, 0.2), 0.08, spec=0.9))
    # big snowy mountain on the horizon
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=900, radius2=40, depth=520, location=(2600, -500, 200)); m = bpy.context.object
    m.data.materials.append(mat("fuji", (0.32, 0.3, 0.38), 0.9))
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=330, radius2=40, depth=190, location=(2600, -500, 366)); m2 = bpy.context.object
    m2.data.materials.append(mat("fujisnow", (0.95, 0.92, 0.95), 0.7))
    for i in range(5):
        ell(f"ridge{i}", (1800 + i * 300, rng.uniform(-1500, 1500), -60), (500, 600, 160), mat("ridge", (0.22, 0.22, 0.3), 0.95), seg=24)
    area("warm", (-6, -10, 8), (2, 0, 1), 500, 10, (1, 0.7, 0.45))


def spy_street():
    night(0.03); stars_moon((300, 80, 120), n=80, R=600)
    bpy.ops.mesh.primitive_plane_add(size=600, location=(0, 0, 0)); g = bpy.context.object; g.data.materials.append(mat("cobble", (0.18, 0.17, 0.17), 0.35, spec=0.8))
    for sd in (-1, 1):
        box(f"walk{sd}", (60, sd * 5.5, 0.1), (200, 3, 0.2), CONC, bevel=0)
        for i in range(14):
            h = rng.uniform(8, 14)
            box(f"bd{sd}_{i}", (i * 9.5 - 10, sd * 11, h / 2), (9, 7, h), mat(f"brick{(i + sd) % 3}", [(0.42, 0.22, 0.15), (0.55, 0.45, 0.35), (0.35, 0.3, 0.28)][(i + sd) % 3], 0.85), bevel=0)
            facade_windows(f"s{sd}{i}", i * 9.5 - 10, sd * 11, 9, h, sd * 7.5, sd, cols=3, rows=4, z0=2.0, dz=2.8)
        for i in range(8):
            x = i * 12 - 4
            cyl(f"lp{sd}_{i}", (x, sd * 4.6, 2.0), 0.07, 4.0, mat("iron", (0.05, 0.05, 0.05), 0.4, metal=0.7), verts=8)
            ell(f"lg{sd}_{i}", (x, sd * 4.6, 4.1), (0.3, 0.3, 0.35), glow("lampglow", (1, 0.8, 0.45), 12), seg=12)
            point(f"lpl{sd}_{i}", (x, sd * 4.6, 3.9), 280, (1, 0.75, 0.4), 0.3)
    for i in range(12): tree(f"st{i}", (130 + rng.uniform(0, 40), rng.uniform(-30, 30), 0), rng.uniform(1.3, 2.0), rng=rng)
    for i in range(6): ell(f"sh{i}", (300, -200 + i * 80, -20), (80, 60, 50), mat("darkhill", (0.04, 0.06, 0.05), 0.95), seg=24)
    # car parked
    c = car("oldcar")["root"]; c.location = (14, -3.6, 0); c.rotation_euler = (0, 0, math.pi); c.scale = (0.9, 0.9, 0.9)


def alps_backdrop(x0=150, lake=True):
    am = mat("alprock", (0.35, 0.36, 0.42), 0.9)
    for i in range(9):
        y = -900 + i * 230; h = rng.uniform(260, 420); x = x0 + 900 + rng.uniform(0, 300)
        bpy.ops.mesh.primitive_cone_add(vertices=7, radius1=h * 0.9, radius2=4, depth=h, location=(x, y, h / 2 - 30))
        o = bpy.context.object; o.data.materials.append(am); o.rotation_euler = (0, 0, rng.uniform(0, 3))
        bpy.ops.mesh.primitive_cone_add(vertices=7, radius1=h * 0.32, radius2=2, depth=h * 0.36, location=(x, y, h - 30 - h * 0.18 + 2))
        o2 = bpy.context.object; o2.data.materials.append(SNOW); o2.rotation_euler = o.rotation_euler
    if lake:
        bpy.ops.mesh.primitive_plane_add(size=1, location=(x0 + 400, 0, 0.02)); w = bpy.context.object; w.scale = (500, 1400, 1)
        w.data.materials.append(mat("lake", (0.05, 0.08, 0.14), 0.05, spec=0.9))
    for i in range(50):
        x = x0 + rng.uniform(-40, 120); y = rng.uniform(-260, 260)
        pine(f"apine{i}", (x, y, 0), rng.uniform(1.0, 2.0))


PINEM = mat("pinem", (0.06, 0.2, 0.1), 0.8); BARK = mat("bark2", (0.3, 0.2, 0.12), 0.9)
def pine(name, loc, s=1.0, snowy=True):
    R = empty(name, loc)
    cyl(name + "_t", (0, 0, 0.8 * s), 0.18 * s, 1.6 * s, BARK, R, verts=8)
    for k in range(3):
        bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=(1.6 - 0.4 * k) * s, radius2=0, depth=2.2 * s, location=(0, 0, (2.2 + 1.2 * k) * s))
        c = bpy.context.object; c.data.materials.append(PINEM); c.parent = R; c.location = (0, 0, (2.2 + 1.2 * k) * s)
        if snowy:
            bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=(0.7 - 0.15 * k) * s, radius2=0, depth=1.0 * s)
            c2 = bpy.context.object; c2.data.materials.append(SNOW); c2.parent = R; c2.location = (0, 0, (2.85 + 1.2 * k) * s)
    return R


def lecture_hall():
    """Zurich lecture room, Dec 1944: rows of benches, podium, blackboard; big windows to the snowy lake and the Alps."""
    set_sun(8, 160, energy=2.0, col=(0.85, 0.9, 1.0), sky_strength=0.12)
    bpy.ops.mesh.primitive_plane_add(size=3000, location=(0, 0, -0.02)); g = bpy.context.object; g.data.materials.append(SNOW)
    W_ = mat("hallwall", (0.78, 0.72, 0.6), 0.85); FLOOR = mat("hallfloor", (0.38, 0.24, 0.14), 0.6)
    box("floor", (0, 0, 0.0), (22, 16, 0.1), FLOOR, bevel=0)
    box("wallback", (-11, 0, 4), (0.3, 16, 8), W_, bevel=0)
    box("wallR", (0, 8, 4), (22, 0.3, 8), W_, bevel=0)
    box("ceiling", (0, 0, 8.1), (22, 16, 0.2), W_, bevel=0)
    box("wallfront", (11, 0, 4), (0.3, 16, 8), W_, bevel=0)
    # left wall (-Y) with three tall windows: build as pillars + sill + lintel
    for i in range(4):
        box(f"pill{i}", (-9 + i * 6, -8, 4), (2.2, 0.3, 8), W_, bevel=0)
    box("sill", (0, -8, 0.6), (22, 0.3, 1.2), W_, bevel=0)
    box("lintel", (0, -8, 7.3), (22, 0.3, 1.6), W_, bevel=0)
    for i in range(3):
        box(f"mull{i}", (-6 + i * 6, -8, 3.6), (0.08, 0.1, 5.0), DARKW, bevel=0)
        box(f"mullh{i}", (-6 + i * 6, -8, 3.8), (3.8, 0.1, 0.08), DARKW, bevel=0)
    # blackboard + podium at the front (+X)
    box("board", (10.8, 0, 3.4), (0.1, 7, 2.6), mat("blackboard", (0.05, 0.1, 0.07), 0.9), bevel=0.02)
    box("boardframe", (10.83, 0, 3.4), (0.05, 7.3, 2.9), DARKW, bevel=0.02)
    for j in range(9):  # chalk scribbles (abstract)
        box(f"chalk{j}", (10.74, rng.uniform(-3, 3), rng.uniform(2.5, 4.4)), (0.01, rng.uniform(0.5, 1.6), 0.05), CHALK, rot=(rng.uniform(-0.2, 0.2), 0, 0), bevel=0)
    for j in range(5): cyl(f"ring{j}", (10.74, -2.4 + j * 1.2, 2.3), 0.22, 0.01, CHALK, rot=(0, math.pi / 2, 0), verts=16)
    box("podium", (8.6, 0, 0.6), (0.8, 1.4, 1.2), DARKW, bevel=0.03)
    box("podtop", (8.5, 0, 1.24), (1.0, 1.5, 0.06), DARKW, rot=(0, 0.2, 0), bevel=0.01)
    # benches in rows facing +X
    for r in range(6):
        x = 4.5 - r * 2.2
        for side in (-1, 1):
            box(f"bench{r}{side}", (x, side * 3.6, 0.45), (0.5, 5.0, 0.1), DARKW, bevel=0.02)
            box(f"desk{r}{side}", (x + 0.7, side * 3.6, 0.85), (0.4, 5.0, 0.08), DARKW, bevel=0.02)
            box(f"back{r}{side}", (x - 0.3, side * 3.6, 0.75), (0.06, 5.0, 0.6), DARKW, bevel=0.01)
    # hanging lamps
    for i in range(3):
        cyl(f"cord{i}", (-4 + i * 5, 0, 7.4), 0.02, 1.4, DARKW, verts=6)
        ell(f"globe{i}", (-4 + i * 5, 0, 6.6), (0.35, 0.35, 0.35), glow("globeg", (1, 0.85, 0.6), 8), seg=16)
        point(f"gl{i}", (-4 + i * 5, 0, 6.3), 600, (1, 0.82, 0.6), 0.4)
    area("winlight", (0, -14, 5), (0, 0, 1), 1500, 10, (0.8, 0.88, 1.0))
    # outside: snowy town roofs, lake, Alps
    for i in range(16):
        x = rng.uniform(-40, 60); y = -rng.uniform(25, 70)
        box(f"zh{i}", (x, y, 3), (6, 5, 6), mat(f"zwall{i % 3}", [(0.85, 0.8, 0.7), (0.75, 0.6, 0.5), (0.9, 0.86, 0.78)][i % 3], 0.8), bevel=0)
        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=4.8, radius2=0.3, depth=4, location=(x, y, 8)); c = bpy.context.object
        c.data.materials.append(SNOW); c.rotation_euler = (0, 0, math.pi / 4)
    for i in range(30): pine(f"hp{i}", (rng.uniform(-60, 80), -rng.uniform(20, 90), 0), rng.uniform(1.0, 1.8))
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -300, 0.05)); w = bpy.context.object; w.scale = (900, 380, 1)
    w.data.materials.append(mat("lake", (0.05, 0.08, 0.14), 0.05, spec=0.9))
    am = mat("alprock", (0.35, 0.36, 0.42), 0.9)
    for i in range(10):
        x = -700 + i * 170; h = rng.uniform(200, 360); y = -rng.uniform(800, 1100)
        bpy.ops.mesh.primitive_cone_add(vertices=7, radius1=h * 0.9, radius2=4, depth=h, location=(x, y, h / 2 - 20)); o = bpy.context.object; o.data.materials.append(am)
        bpy.ops.mesh.primitive_cone_add(vertices=7, radius1=h * 0.33, radius2=2, depth=h * 0.37, location=(x, y, h - 20 - h * 0.185 + 2)); o2 = bpy.context.object; o2.data.materials.append(SNOW)


def zurich_night():
    """Snowy Zurich street at night: steep-roof houses, a church spire, the lake and the Alps under the moon."""
    night(0.06); stars_moon((500, 200, 200))
    bpy.ops.mesh.primitive_plane_add(size=3000, location=(0, 0, 0)); g = bpy.context.object; g.data.materials.append(SNOW)
    box("road", (40, 0, 0.01), (200, 6, 0.02), mat("snowroad", (0.55, 0.56, 0.62), 0.6), bevel=0)
    for sd in (-1, 1):
        for i in range(12):
            x = i * 8 - 6; h = rng.uniform(6, 10)
            box(f"zh{sd}_{i}", (x, sd * 8, h / 2), (7, 6, h), mat(f"zwall{(i + sd) % 3}", [(0.82, 0.76, 0.64), (0.7, 0.55, 0.45), (0.86, 0.82, 0.74)][(i + sd) % 3], 0.85), bevel=0)
            facade_windows(f"z{sd}{i}", x, sd * 8, 7, h, sd * 5.0, sd, cols=3, rows=3, z0=1.8, dz=2.5)
            bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=5.4, radius2=0.3, depth=4.5, location=(x, sd * 8, h + 2.2)); c = bpy.context.object
            c.data.materials.append(SNOW); c.rotation_euler = (0, 0, math.pi / 4); c.scale = (1.0, 0.8, 1)
        for i in range(6):
            x = i * 14
            cyl(f"lp{sd}{i}", (x, sd * 4.2, 1.8), 0.07, 3.6, mat("iron", (0.05, 0.05, 0.05), 0.4, metal=0.7), verts=8)
            ell(f"lg{sd}{i}", (x, sd * 4.2, 3.7), (0.28, 0.28, 0.32), glow("lampglow", (1, 0.8, 0.45), 12), seg=12)
            point(f"lpl{sd}{i}", (x, sd * 4.2, 3.5), 250, (1, 0.75, 0.4), 0.3)
    # church with spire at the end of the street
    box("church", (110, 0, 9), (14, 12, 18), STONE, bevel=0.1)
    box("tower", (100, 0, 20), (5, 5, 40), STONE, bevel=0.05)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=3.6, radius2=0, depth=16, location=(100, 0, 48)); sp = bpy.context.object
    sp.data.materials.append(mat("spire", (0.15, 0.35, 0.3), 0.5, metal=0.5)); sp.rotation_euler = (0, 0, math.pi / 4)
    cyl("clock", (97.4, 0, 34), 1.4, 0.2, glow("clockg", (1, 0.9, 0.7), 3), rot=(0, math.pi / 2, 0), verts=24)
    alps_backdrop(160)
    SN = [ell(f"snow{i}", (0, 0, 0), (0.03, 0.03, 0.03), glow("snowflake", (1, 1, 1), 1.5), seg=6) for i in range(220)]
    return SN


def garden():
    """Sunny garden in front of a white columned government building; flag, trees, city and hills behind."""
    set_sun(35, -130, energy=4.5, col=(1, 0.92, 0.82), sky_strength=0.2)
    ground()
    bw = mat("whitebld", (0.94, 0.93, 0.9), 0.7)
    box("bld", (30, 0, 7), (14, 40, 14), bw, bevel=0.1)
    box("portico_roof", (21.5, 0, 12.6), (4, 14, 1.2), bw, bevel=0.05)
    for i in range(6): cyl(f"col{i}", (20.5, -6 + i * 2.4, 6.1), 0.55, 12.2, bw, verts=20)
    for i in range(10):
        for j in range(2): box(f"bw{i}{j}", (22.9, -18 + i * 4, 4 + j * 5.5), (0.1, 1.4, 2.4), mat("winb", (0.2, 0.25, 0.3), 0.15), bevel=0)
    box("lawnpath", (8, 0, 0.02), (30, 3, 0.03), mat("path", (0.75, 0.72, 0.65), 0.8), bevel=0)
    cyl("flagpole", (12, -9, 6), 0.08, 12, mat("pole", (0.85, 0.85, 0.85), 0.3, metal=0.8), verts=10)
    FLAG = empty("flag", (12, -9, 11.2))
    for i in range(7):
        box(f"fs{i}", (0, 0.9, -0.12 * i), (0.04, 1.8, 0.12), mat(f"fstripe{i % 2}", [(0.75, 0.1, 0.12), (0.95, 0.95, 0.95)][i % 2], 0.7), FLAG, bevel=0)
    box("fcanton", (0.03, 0.4, -0.18), (0.05, 0.8, 0.48), mat("fblue", (0.1, 0.15, 0.4), 0.7), FLAG, bevel=0)
    for i in range(16):
        tree(f"gt{i}", (rng.uniform(-10, 40), rng.choice((-1, 1)) * rng.uniform(14, 40), 0), rng.uniform(1.2, 1.9), rng=rng)
    for i in range(30):
        tree(f"ft{i}", (rng.uniform(60, 160), rng.uniform(-120, 120), 0), rng.uniform(1.5, 2.5), rng=rng)
    for i in range(10):
        ell(f"gh{i}", (rng.uniform(250, 500), rng.uniform(-400, 400), -15), (rng.uniform(60, 120), rng.uniform(60, 100), rng.uniform(25, 45)), mat("hill", (0.32, 0.4, 0.18), 0.95), seg=28)
    for i in range(8):  # obelisk-free distant city blocks
        box(f"cb{i}", (rng.uniform(200, 320), rng.uniform(-200, 200), 10), (16, 16, rng.uniform(12, 30)), mat("cityb", (0.75, 0.72, 0.66), 0.8), bevel=0)
    for i in range(14):
        ell(f"bush{i}", (rng.uniform(15, 19), -10 + i * 1.5, 0.5), (0.9, 0.8, 0.7), mat("bush", (0.15, 0.32, 0.1), 0.8), seg=12)
    area("fill", (-6, -6, 6), (5, 0, 1.5), 500, 8, (0.8, 0.85, 1.0))
    return FLAG


# ------------------------------------------------------------------ build per shot
if SHOT in (1, 2, 3):
    stadium()
    MOE = moe("moe", 0.9)
    BALL = baseball("ball")
    PIT = generic_fig("pitcher", (0.6, 0.6, 0.62), (0.6, 0.6, 0.62), 0.9, hat="flatcap"); PIT["root"].location = (18.4, 0, 0.25); PIT["root"].rotation_euler = (0, 0, math.pi)
    UMP = generic_fig("ump", (0.1, 0.1, 0.12), (0.25, 0.25, 0.28), 0.9, hat="flatcap"); UMP["root"].location = (-1.6, 0.1, 0)
    MITTO = ell("mitt", (0.05, 0.05, -0.32 * 0.9), (0.13, 0.08, 0.15), MITT, MOE["arms"]["L"][1], seg=14)
    if SHOT == 3:
        BAT = cyl("bat", (0, 0, 0), 0.04, 0.95, WOODB, verts=12)
        BAT.parent = MOE["arms"]["R"][1]; BAT.location = (0.04, 0, -0.05); BAT.rotation_euler = (0, 0, 0)
        MITTO.hide_render = True
        CAT = generic_fig("catcher2", (0.6, 0.6, 0.62), (0.6, 0.6, 0.62), 0.9, hat="flatcap"); CAT["root"].location = (-1.1, 0, 0)
        letters = ["A", "Б", "Ω", "א", "É", "Ñ", "ß"]
        LET = [text3d(f"let{i}", ch, (0, 0, -50), 0.32, glow(f"letg{i}", [(1, 0.8, 0.2), (0.4, 0.8, 1), (1, 0.4, 0.4)][i % 3], 4)) for i, ch in enumerate(letters)]
        point("batkey", (-2, -3, 3), 300, (1, 0.9, 0.8), 0.5)

if SHOT == 4:
    tokyo()
    MOE = moe("moe", 0.9, "kimono"); MOE["root"].location = (4.6, -1.0, 0)
    TRI = empty("tripod", (5.6, -1.0, 0))
    for i in range(3):
        a = i / 3 * math.tau
        cyl(f"tleg{i}", (0.18 * math.cos(a), 0.18 * math.sin(a), 0.6), 0.02, 1.25, DARKW, TRI, rot=(0.15 * math.sin(a), -0.15 * math.cos(a), 0), verts=6)
    CAMB = box("cambody", (0, 0, 1.32), (0.4, 0.22, 0.3), mat("camblack", (0.05, 0.05, 0.05), 0.4), TRI, bevel=0.02)
    cyl("lens", (0.27, 0, 1.32), 0.06, 0.16, mat("lensm", (0.1, 0.1, 0.12), 0.2, metal=0.7), TRI, rot=(0, math.pi / 2, 0), verts=16)
    for sd in (-1, 1): cyl(f"reel{sd}", (-0.05 + 0.12 * sd, 0, 1.6), 0.13, 0.04, mat("reelm", (0.15, 0.15, 0.15), 0.4, metal=0.6), TRI, rot=(math.pi / 2, 0, 0), verts=20)
    SHIP = empty("ship", (380, 40, -19.5))
    box("hull", (0, 0, 2), (40, 7, 5), mat("hullw", (0.92, 0.92, 0.9), 0.5), SHIP, bevel=0.5)
    box("deck", (0, 0, 5.5), (24, 5, 3), mat("deckw", (0.95, 0.95, 0.93), 0.5), SHIP, bevel=0.2)
    for i in range(3): cyl(f"funnel{i}", (-6 + i * 6, 0, 9), 1.1, 5, mat("funnel", (0.85, 0.7, 0.2), 0.4), SHIP, verts=16)
    point("shiplight", (380, 40, -10), 2000, (1, 0.8, 0.5), 2)
    FILM = [ell(f"film{i}", (0, 0, -50), (0.05, 0.05, 0.05), glow("filmg", (1, 0.9, 0.6), 6), seg=6) for i in range(10)]

if SHOT == 5:
    spy_street()
    MOE = moe("moe", 0.9, "spy")
    BRIEF = box("brief", (0, 0, -0.34 * 0.9), (0.22, 0.06, 0.16), mat("briefm", (0.3, 0.16, 0.07), 0.5), MOE["arms"]["R"][1], bevel=0.01)
    HQ = [text3d("hq", "סודי ביותר"[::-1], (0, 0, -50), 0.42, glow("stamp", (1, 0.08, 0.05), 8))]

if SHOT in (6, 7):
    lecture_hall()
    HEIS = generic_fig("heis", (0.22, 0.22, 0.25), (0.22, 0.22, 0.25), 0.9, skin="pale"); HEIS["root"].location = (9.3, 0, 0); HEIS["root"].rotation_euler = (0, 0, math.pi)
    AUD = []
    cols = [(0.2, 0.2, 0.25), (0.35, 0.28, 0.2), (0.15, 0.2, 0.3), (0.3, 0.3, 0.3), (0.4, 0.35, 0.3)]
    for r in range(5):
        for side in (-1, 1):
            for j in range(3):
                if r == 2 and side == -1 and j == 1: continue
                if rng.random() < 0.3: continue
                f = generic_fig(f"aud{r}{side}{j}", cols[(r + j) % 5], (0.15, 0.15, 0.17), 0.85, skin=["light", "pale", "tan"][(r + j) % 3])
                f["root"].location = (4.5 - r * 2.2, side * 3.6 + (j - 1) * 1.4, -0.16); pose_sit(f); AUD.append(f)
    MOE = moe("moe", 0.85, "spy"); MOE["root"].location = (4.5 - 2 * 2.2, -3.6, -0.16)
    for o in bpy.data.objects:
        if o.name.startswith("moe_skirt"): o.scale.z *= 0.75
    if SHOT == 7:
        ORDER = empty("order", (0, 0, -50))
        box("ord_p", (0, 0, 0), (0.02, 0.9, 0.62), PAPER, ORDER, bevel=0.005)
        for j in range(5): box(f"ord_l{j}", (0.012, -0.08, 0.18 - j * 0.09), (0.005, 0.6, 0.025), mat("inkk", (0.15, 0.15, 0.18), 0.8), ORDER, bevel=0)
        cyl("ord_seal", (0.02, 0.3, -0.2), 0.11, 0.02, glow("seal", (0.85, 0.08, 0.06), 2.5), ORDER, rot=(0, math.pi / 2, 0), verts=20)
        REDL = point("redl", (2.6, -4.6, 2.2), 0, (1, 0.15, 0.1), 0.5)

if SHOT == 8:
    SN = zurich_night()
    MOE = moe("moe", 0.9, "spy")
    STEPS = [box(f"step{i}", (0, 0, -50), (0.3, 0.14, 0.02), mat("footprint", (0.6, 0.62, 0.7), 0.7), bevel=0) for i in range(24)]

if SHOT == 9:
    FLAG = garden()
    TRU = generic_fig("truman", (0.3, 0.3, 0.33), (0.3, 0.3, 0.33), 0.88, skin="pale"); TRU["root"].location = (9.2, 0.9, 0); TRU["root"].rotation_euler = (0, 0, math.pi)
    for sd in (-1, 1):
        torus(f"glass{sd}", (0.2 * 0.88, 0.075 * sd * 0.88, 0.05 * 0.88), 0.045 * 0.88, 0.008, mat("glassf", (0.05, 0.05, 0.05), 0.3, metal=0.5), TRU["head"], rot=(0, math.pi / 2, 0))
    MOE = moe("moe", 0.9, "spy"); MOE["root"].location = (7.6, -0.9, 0); MOE["root"].rotation_euler = (0, 0, 0.0)
    MED = empty("medal", (0, 0, -50))
    cyl("med_d", (0, 0, 0), 0.14, 0.025, GOLD, MED, rot=(0, math.pi / 2, 0), verts=32)
    torus("med_r", (0.015, 0, 0), 0.1, 0.012, mat("goldd", (0.9, 0.6, 0.1), 0.2, metal=1.0), MED, rot=(0, math.pi / 2, 0))
    box("ribbon", (0, 0, 0.22), (0.01, 0.12, 0.28), mat("ribbon", (0.15, 0.25, 0.6), 0.6), MED, bevel=0)
    BIGB = baseball("bigball", 0.7); BIGB.location = (0, 0, -50)
    SPARK = [ell(f"spark{i}", (0, 0, -50), (0.05,) * 3, glow("spark", (1, 0.85, 0.4), 10), seg=6) for i in range(30)]
    point("medkey", (7.0, -2.5, 3.0), 200, (1, 0.85, 0.6), 0.4)


def talk(f, t, on, ph=0.0):
    mouth_open(f, (0.5 + 0.5 * math.sin(t * 17 + ph)) * 0.8 if on else 0.0)


def crouch(f, t):
    pose_stand(f, t=t); s = f["s"]
    f["body"].location.z = 0.5 * s; f["body"].rotation_euler = (0, 0.25, 0)
    for key in ("L", "R"):
        hp, kn = f["legs"][key]; hp.rotation_euler = (0, -1.45, 0); kn.rotation_euler = (0, 2.2, 0)
    f["head"].rotation_euler = (0, -0.25, 0)


def ball_path(t, t0, t1, p0, p1, arc=1.2):
    k = (t - t0) / (t1 - t0)
    if k < 0 or k > 1: return None
    p = vlerp(p0, p1, k); return (p[0], p[1], p[2] + arc * 4 * k * (1 - k))


# ------------------------------------------------------------------ shots
def shot1(t, D):
    # hook: night ballpark, the catcher crouches; a fastball smacks into his mitt (thump at ~1.2 s)
    crouch(MOE, t); MOE["root"].location = (-0.9, 0, 0)
    sh, el, _ = MOE["arms"]["L"]; sh.rotation_euler = (0.3, -1.3, 0); el.rotation_euler = (0, -0.6, 0)
    crouch(UMP, t); UMP["root"].location = (-1.9, 1.3, 0)
    pose_stand(PIT, t=t); sh2, el2, _ = PIT["arms"]["R"]; k = ease(t / 0.8); sh2.rotation_euler = (-0.2, lerp(1.8, -1.4, k), 0)
    p = ball_path(t, 0.55, 1.15, (17.6, -0.3, 2.0), (-0.55, 0.05, 0.62), 0.5)
    if p: BALL.location = p
    elif t >= 1.15: BALL.location = (-0.55, 0.05, 0.62)
    else: BALL.location = (17.8, -0.4, 2.0)
    BALL.rotation_euler = (t * 20, t * 13, 0)
    kz = ease(t / D)
    look(cam, vlerp((-3.9, -0.9, 1.9), (-3.2, -0.6, 1.7), kz), vlerp((4.0, 0.0, 0.2), (5.0, 0.0, 0.5), kz), lens=26)
    if 1.15 < t < 1.5:
        cam.location.z += 0.03 * math.sin(t * 70); cam.location.y += 0.02 * math.cos(t * 51)


def shot2(t, D):
    # Moe Berg stands up, pulls the mask, throws the ball back; side orbit with the crowd and floodlights
    a = min(1, t / 0.8)
    if a < 1:
        crouch(MOE, t); MOE["body"].location.z = lerp(0.5 * 0.9, 0.92 * 0.9, ease(a))
    else:
        pose_stand(MOE, t=t)
    MOE["root"].location = (-0.9, 0, 0)
    talk(MOE, t, False)
    sh, el, _ = MOE["arms"]["R"]
    th = ease((t - 1.2) / 0.5)
    sh.rotation_euler = (-0.3, lerp(2.4, -1.2, th) if t > 1.0 else 0.0, 0); el.rotation_euler = (0, -0.6, 0)
    p = ball_path(t, 1.6, 2.4, (-0.6, -0.3, 1.9), (18.0, 0.2, 1.6), 1.5)
    BALL.location = p if p else ((-0.7, -0.3, 1.6) if t < 1.6 else (18.0, 0.2, 1.6))
    pose_stand(PIT, t=t); pose_stand(UMP, t=t); UMP["root"].location = (-2.2, 0.6, 0)
    k = ease(t / D); ang = lerp(-1.9, -1.2, k)
    look(cam, (-0.9 + 5.2 * math.cos(ang), 5.2 * math.sin(ang), lerp(1.3, 1.8, k)), (-0.2, 0.0, 1.25), lens=30)


def shot3(t, D):
    # 7 alphabets orbit his head; at the punch the pitch flies past - big swing and a miss (he spins around)
    pose_stand(MOE, t=t); MOE["root"].location = (0, 0.75, 0); MOE["root"].rotation_euler = (0, 0, -math.pi / 2)
    shR, elR, _ = MOE["arms"]["R"]; shL, elL, _ = MOE["arms"]["L"]
    a = t - PUNCH3
    if a < 0:
        sw = 0.15 * math.sin(t * 2)
        shR.rotation_euler = (-0.6, -1.5, 0); elR.rotation_euler = (0, -1.2, 0)
        shL.rotation_euler = (-0.3, -1.4, 0); elL.rotation_euler = (0, -1.0, 0)
        MOE["body"].rotation_euler = (0, 0, sw)
        MOE["head"].rotation_euler = (0, 0, math.pi / 2 * 0.9)
    else:
        s = ease(a / 0.35)
        MOE["body"].rotation_euler = (0, 0.1 * s, lerp(0, math.pi * 1.5, s))
        shR.rotation_euler = (-0.6, -1.5 + 0.5 * s, 0); elR.rotation_euler = (0, -1.2 + 0.8 * s, 0)
        shL.rotation_euler = (-0.3, -1.4 + 0.4 * s, 0); elL.rotation_euler = (0, -1.0, 0)
        MOE["head"].rotation_euler = (0, -0.2, math.pi / 2 * 0.9 - s * 0.8)
        mouth_open(MOE, 0.9)
    for i, L in enumerate(LET):
        ang = i / len(LET) * math.tau + t * 1.3; r = 0.75 + 0.05 * math.sin(t * 3 + i)
        L.location = (r * math.cos(ang), 0.75 + r * math.sin(ang), 2.05 + 0.12 * math.sin(t * 2.4 + i))
        L.rotation_euler = (math.pi / 2, 0, 2.4)
        sc = pop((t - 0.2 - i * 0.12) / 0.4); L.scale = (max(sc, 0.001),) * 3
    p = ball_path(t, PUNCH3 - 0.35, PUNCH3 + 0.15, (17.6, -0.2, 1.9), (-1.0, 0.1, 0.8), 0.4)
    BALL.location = p if p else ((17.8, -0.3, 2.0) if a < 0 else (-1.0, 0.1, 0.8))
    crouch(CAT, t); CAT["root"].location = (-1.2, 0, 0)
    pose_stand(PIT, t=t); crouch(UMP, t); UMP["root"].location = (-2.0, 0.15, 0)
    k = ease(t / D)
    look(cam, vlerp((2.6, 3.6, 1.6), (2.2, 3.0, 1.55), k), (0.0, 0.7, 1.7), lens=26)
    if 0 < a < 0.45:
        cam.location.z += 0.04 * math.sin(t * 60); cam.location.y += 0.03 * math.cos(t * 47)


def shot4(t, D):
    # 1934 Tokyo at dusk: the liner with the American team glides into the harbor; then Moe (in a kimono) pops up on the roof and films
    SHIP.location = (lerp(420, 330, t / D), 40, -19.5)
    a = t - ROOF4 + 0.6
    pose_stand(MOE, t=t)
    if a < 0:
        MOE["root"].location = (-3, 2, -2.5)
    else:
        z = lerp(-1.6, 0, ease(a / 0.6)); MOE["root"].location = (lerp(-3.0, 4.6, ease((a - 0.6) / 1.2)), lerp(2.0, -1.0, ease((a - 0.6) / 1.2)), z)
        if a > 1.8:
            sh, el, _ = MOE["arms"]["R"]; sh.rotation_euler = (-0.2, -1.2, 0); el.rotation_euler = (0, -0.6 + 0.4 * math.sin(t * 9), 0)
            sh, el, _ = MOE["arms"]["L"]; sh.rotation_euler = (0.2, -1.4, 0); el.rotation_euler = (0, -0.4, 0)
        if 0.6 < a < 1.8: pose_run(MOE, t * 7, amp=0.5, speed_lean=0.05, bob=0.02)
        MOE["root"].rotation_euler = (0, 0, -0.35 if a < 1.8 else 0.0)
    for i, o in enumerate(bpy.data.objects):
        if o.name.startswith("reel"): o.rotation_euler = (math.pi / 2, t * 6 * (1 if a > 1.8 else 0), 0)
    for i, f in enumerate(FILM):
        q = ((t * 1.5 + i / len(FILM)) % 1.0)
        f.location = (5.9 + 30 * q, -1.0 + 6 * q * math.sin(i), 1.32 + 2 * q) if a > 1.8 else (0, 0, -50)
        f.scale = (0.05 * (1 - q),) * 3
    k = ease(t / D)
    if t < ROOF4:
        look(cam, vlerp((-6.0, -6.5, 4.0), (-4.0, -6.0, 3.0), k), (120, 20, -10), lens=30)
    else:
        b = ease((t - ROOF4) / 1.0)
        look(cam, vlerp((-4.0, -6.0, 3.0), (2.0, -5.2, 1.9), b), vlerp((120, 20, -10), (5.0, -0.9, 1.3), b), lens=lerp(30, 28, b))


def shot5(t, D):
    # WWII: Moe the spy in coat and hat walks toward us down a lamp-lit street; TOP SECRET stamp slams in
    x = lerp(12.0, 7.0, t / D)
    MOE["root"].location = (x, 0.6, 0); MOE["root"].rotation_euler = (0, 0, math.pi)
    pose_run(MOE, t * 5, amp=0.35, speed_lean=0.02, bob=0.015)
    sh, el, _ = MOE["arms"]["R"]; sh.rotation_euler = (-0.1, 0.1 * math.sin(t * 5), 0); el.rotation_euler = (0, -0.1, 0)
    s = pop((t - 1.0) / 0.35)
    HQ[0].location = (x - 0.8, 0.6, 2.35) if s > 0 else (0, 0, -50); HQ[0].scale = (max(s * 0.8, 0.001),) * 3; HQ[0].rotation_euler = (math.pi / 2, 0.12, -math.pi / 2)
    k = ease(t / D)
    look(cam, vlerp((2.0, -1.0, 1.4), (2.6, -0.8, 1.5), k), (x, 0.4, 1.6), lens=28)


def sit(f, t, ph=0.0):
    pose_sit(f); f["head"].rotation_euler = (0, 0.05, 0.06 * math.sin(t * 1.1 + ph))


def shot6(t, D):
    # Zurich lecture hall: Heisenberg at the podium; the camera finds the man in the hat in the 3rd row
    pose_stand(HEIS, t=t); talk(HEIS, t, True)
    sh, el, _ = HEIS["arms"]["L"]; sh.rotation_euler = (0.4 + 0.3 * math.sin(t * 2), -1.0, 0); el.rotation_euler = (0, -0.8, 0)
    HEIS["root"].location = (9.3, 0.4 * math.sin(t * 0.6), 0)
    for i, f in enumerate(AUD): sit(f, t, i)
    sit(MOE, t); MOE["head"].rotation_euler = (0, -0.05, 0)
    k = ease(t / D)
    if t < 2.0:
        look(cam, vlerp((-9.0, 6.5, 5.5), (-7.0, 5.0, 4.6), ease(t / 2.0)), (9.0, -1.0, 2.0), lens=22)
    else:
        b = ease((t - 2.0) / (D - 2.0))
        look(cam, vlerp((-7.0, 5.0, 4.6), (-1.6, -1.0, 2.0), b), vlerp((9.0, -1.0, 2.0), (0.3, -3.6, 1.3), b), lens=lerp(22, 30, b))


def shot7(t, D):
    # close on Moe: the secret order appears beside him (glowing red seal), red light pulses; Bogi: "no pressure, right?"
    pose_stand(HEIS, t=t); talk(HEIS, t, True); HEIS["root"].location = (9.3, 0.3 * math.sin(t * 0.6), 0)
    for i, f in enumerate(AUD): sit(f, t, i)
    sit(MOE, t)
    mx = MOE["root"].location
    s = pop((t - ORDER7) / 0.5)
    ORDER.location = (mx.x + 0.7, mx.y - 0.4, 1.95 + 0.05 * math.sin(t * 2)) if s > 0 else (0, 0, -50)
    ORDER.scale = (max(s, 0.001),) * 3; ORDER.rotation_euler = (0, 0, 0.8)
    REDL.data.energy = 120 * (0.6 + 0.4 * math.sin(t * 6)) if t > ORDER7 else 0
    if t > BOGI7:  # gulp: look left-right
        MOE["head"].rotation_euler = (0, 0.1, 0.5 * math.sin((t - BOGI7) * 7))
        mouth_open(MOE, 0.5)
    else:
        MOE["head"].rotation_euler = (0, -0.05, 0.0)
    k = ease(t / D)
    look(cam, vlerp((mx.x + 2.6, mx.y + 2.6, 1.9), (mx.x + 1.9, mx.y + 1.9, 1.75), k), (mx.x + 0.1, mx.y - 0.7, 1.35), lens=28)


def shot8(t, D):
    # snowy Zurich night: he decided they were far from the bomb, and simply walked home (footprints in the snow)
    x = lerp(4.0, 22.0, t / D)
    MOE["root"].location = (x, -1.2, 0); MOE["root"].rotation_euler = (0, 0, 0)
    pose_run(MOE, t * 5, amp=0.35, speed_lean=0.02, bob=0.015)
    for i, st in enumerate(STEPS):
        sx = 4.0 + i * 0.75
        st.location = (sx, -1.2 + 0.12 * (1 if i % 2 else -1), 0.012) if sx < x - 0.3 else (0, 0, -50)
    for i, s in enumerate(SN):
        r = random.Random(i); px = r.uniform(-2, 40); py = r.uniform(-6, 6); h = (r.uniform(0, 6) - t * r.uniform(0.6, 1.0)) % 6
        s.location = (px, py + 0.3 * math.sin(t + i), h)
    k = ease(t / D)
    if t < PUNCH8:
        look(cam, vlerp((-2.0, -3.6, 1.8), (0.0, -3.2, 2.2), k), (x + 3, -0.8, 1.8), lens=26)
    else:
        b = ease((t - PUNCH8) / 0.8)
        look(cam, vlerp((0.0, -3.2, 2.2), (-6.0, -2.0, 6.0), b), vlerp((x + 3, -0.8, 1.8), (100, 0, 30), b), lens=lerp(26, 24, b))
        if t - PUNCH8 < 0.4:
            cam.location.z += 0.05 * math.sin(t * 60)


def shot9(t, D):
    # Truman holds out a medal; Moe raises a hand: "no"; then a giant baseball pops up (the Mets line); final question
    pose_stand(TRU, t=t); pose_stand(MOE, t=t)
    sh, el, hand = TRU["arms"]["R"]
    sh.rotation_euler = (-0.1, -1.3, 0); el.rotation_euler = (0, -0.4, 0)
    s = pop((t - 0.5) / 0.4)
    MED.location = (8.55, 0.55, 1.4) if s > 0 else (0, 0, -50); MED.scale = (max(s, 0.001),) * 3
    MED.rotation_euler = (0, 0, math.pi + 0.3 * math.sin(t * 2))
    talk(TRU, t, t < 2.0)
    if t > 2.6:  # Moe: hand up, shakes his head
        shm, elm, _ = MOE["arms"]["L"]; shm.rotation_euler = (0.2, -1.9, 0); elm.rotation_euler = (0, -1.0, 0)
        MOE["head"].rotation_euler = (0, 0, 0.35 * math.sin((t - 2.6) * 9) * max(0, 1 - (t - 2.6) / 1.5))
    for i, f in enumerate(bpy.data.objects):
        if f.name.startswith("fs"): f.rotation_euler = (0, 0, 0.15 * math.sin(t * 4 + i))
    a = t - BOGI9
    if a > 0:
        r = pop(a / 0.6); BIGB.location = (8.4, 0.0, 3.4 + 0.15 * math.sin(t * 2)); BIGB.scale = (max(r, 0.001),) * 3; BIGB.rotation_euler = (t * 1.5, t, 0)
        MED.location = (8.55, 0.55, 1.4); MED.scale = (max(0.001, 1 - ease(a / 0.4)),) * 3
        for i, sp in enumerate(SPARK):
            ang = i / len(SPARK) * math.tau; rr = 0.8 + 1.6 * ease(a / 1.2)
            sp.location = (8.4, math.cos(ang) * rr, 3.4 + math.sin(ang) * rr - 0.5 * a * a); sp.scale = (0.05 * max(0, 1 - a / 2.0),) * 3
        mouth_open(MOE, 0.0); mouth_open(TRU, 0.8)
    k = ease(t / D)
    if a < 0:
        look(cam, vlerp((7.6, -5.6, 1.7), (8.0, -4.8, 1.7), k), (8.4, 0.0, 1.55), lens=28)
    else:
        b = ease(a / 0.8)
        look(cam, vlerp((8.0, -4.8, 1.7), (7.8, -7.0, 2.2), b), vlerp((8.4, 0.0, 1.55), (8.4, 0.0, 2.6), b), lens=lerp(28, 24, b))
        if a < 0.45: cam.location.z += 0.04 * math.sin(t * 60)


FN = {1: shot1, 2: shot2, 3: shot3, 4: shot4, 5: shot5, 6: shot6, 7: shot7, 8: shot8, 9: shot9}[SHOT]
cam.data.shift_y = {1: 0.0, 2: 0.02, 3: 0.0, 4: 0.0, 5: 0.0, 6: 0.0, 7: 0.0, 8: 0.05, 9: 0.06}[SHOT]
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
