"""Render one shot of the 3D 'Escape from Alcatraz 1962' Short (toy-diorama look, Cycles).
usage: python -I shots.py -- SHOT OUTDIR [fps] [preview]"""
import sys, os, time, math, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector, Euler
from world import *
from world import _io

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
    return L


def point(name, loc, energy, col=(1, 0.8, 0.55), r=0.2):
    bpy.ops.object.light_add(type="POINT", location=loc); L = bpy.context.object; L.name = name
    L.data.energy = energy; L.data.color = col; L.data.shadow_soft_size = r
    return L


def glow(name, col, strength=4.0):
    m = mat(name, col, 0.4, emit=col)
    m.node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"].default_value = strength
    return m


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


def linked(name, src, loc, s=1.0, rz=0.0):
    o = bpy.data.objects.new(name, src.data); bpy.context.collection.objects.link(o)
    o.location = loc; o.scale = (s, s, s); o.rotation_euler = (0, 0, rz)
    return o


def joined(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join(); o = bpy.context.object; o.name = name
    return o


# ------------------------------------------------------------------ materials

GRASS = mat("isgrass", (0.25, 0.36, 0.14), 0.9)
CONC = mat("conc", (0.80, 0.77, 0.70), 0.85)
CONC2 = mat("conc2", (0.70, 0.67, 0.6), 0.85)
DARKWIN = mat("darkwin", (0.05, 0.06, 0.08), 0.3)
LITWIN = glow("litwin", (1.0, 0.72, 0.35), 2.5)
REDLAMP = glow("redlamp", (1.0, 0.08, 0.04), 8)
IRON = mat("iron", (0.16, 0.16, 0.18), 0.4, metal=0.8)
WOOD = mat("wood", (0.4, 0.25, 0.12), 0.7)
CELLWALL = mat("cellwall", (0.62, 0.66, 0.58), 0.85)
PAPER = mat("paper", (0.93, 0.91, 0.86), 0.6)
INK = mat("ink", (0.08, 0.08, 0.12), 0.5)
GOLDM = mat("gold", (1.0, 0.72, 0.15), 0.25, metal=0.6)
COAT = mat("raincoat", (0.78, 0.62, 0.18), 0.55)
COAT2 = mat("raincoat2", (0.62, 0.5, 0.15), 0.55)
SHIRT = (0.42, 0.58, 0.8); PANTS = (0.12, 0.16, 0.28)


def rock_mat(name, c1, c2):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = N.get("Principled BSDF"); b.inputs["Roughness"].default_value = 0.92
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.9; nz.inputs["Detail"].default_value = 8
    cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*c1, 1); cr.color_ramp.elements[1].color = (*c2, 1)
    cr.color_ramp.elements[0].position = 0.35; cr.color_ramp.elements[1].position = 0.65
    L.new(nz.outputs["Fac"], cr.inputs["Fac"]); L.new(cr.outputs["Color"], b.inputs["Base Color"])
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.6
    L.new(nz.outputs["Fac"], bump.inputs["Height"]); L.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def water_mat():
    m = bpy.data.materials.new("water"); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = N.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (0.015, 0.06, 0.09, 1); b.inputs["Roughness"].default_value = 0.06
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.name = "wmap"
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.35; nz.inputs["Detail"].default_value = 6
    L.new(tc.outputs["Object"], mp.inputs["Vector"]); L.new(mp.outputs["Vector"], nz.inputs["Vector"])
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.35
    L.new(nz.outputs["Fac"], bump.inputs["Height"]); L.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def city_mat(name, wall, lit=(1.0, 0.75, 0.4), scale=1.6, bias=0.45, emit=2.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = N.get("Principled BSDF"); b.inputs["Roughness"].default_value = 0.8
    tc = N.new("ShaderNodeTexCoord")
    br = N.new("ShaderNodeTexBrick")
    br.offset = 0.0; br.squash = 1.0
    br.inputs["Color1"].default_value = (*lit, 1); br.inputs["Color2"].default_value = (0.03, 0.035, 0.05, 1)
    br.inputs["Mortar"].default_value = (*wall, 1); br.inputs["Scale"].default_value = scale
    br.inputs["Mortar Size"].default_value = 0.08; br.inputs["Bias"].default_value = bias
    br.inputs["Brick Width"].default_value = 0.55; br.inputs["Row Height"].default_value = 0.5
    L.new(tc.outputs["Object"], br.inputs["Vector"])
    L.new(br.outputs["Color"], b.inputs["Base Color"])
    inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    L.new(br.outputs["Fac"], inv.inputs[1])
    mul = N.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs["Factor"].default_value = 1.0
    L.new(br.outputs["Color"], _io(mul.inputs, "A"))
    msk = N.new("ShaderNodeCombineColor")
    for c in ("Red", "Green", "Blue"): L.new(inv.outputs[0], msk.inputs[c])
    L.new(msk.outputs[0], _io(mul.inputs, "B"))
    L.new(_io(mul.outputs, "Result"), b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    return m


def beam_mat(col=(1.0, 0.92, 0.7), strength=0.025):
    m = bpy.data.materials.new("beam"); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N): N.remove(n)
    out = N.new("ShaderNodeOutputMaterial"); em = N.new("ShaderNodeEmission"); tr = N.new("ShaderNodeBsdfTransparent")
    add = N.new("ShaderNodeAddShader")
    em.inputs["Color"].default_value = (*col, 1); em.inputs["Strength"].default_value = strength
    L.new(em.outputs[0], add.inputs[0]); L.new(tr.outputs[0], add.inputs[1]); L.new(add.outputs[0], out.inputs[0])
    try: m.blend_method = "BLEND"
    except Exception: pass
    return m


# ------------------------------------------------------------------ the bay world
WMAT = None; BEAM = None; SIREN = []; GULLS = []; BOATS = []
TREE_C = None; TREE_R = None


def tree_templates():
    global TREE_C, TREE_R
    trunk = cyl("tpl_trunk", (0, 0, 0.6), 0.15, 1.2, mat("bark", (0.3, 0.2, 0.11), 0.9), verts=8)
    bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=1.0, radius2=0.0, depth=3.2, location=(0, 0, 2.6))
    c = bpy.context.object; c.data.materials.append(mat("pine", (0.10, 0.22, 0.10), 0.85)); bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=0.75, radius2=0.0, depth=2.2, location=(0, 0, 3.6))
    c2 = bpy.context.object; c2.data.materials.append(mat("pine", (0.10, 0.22, 0.10), 0.85)); bpy.ops.object.shade_smooth()
    TREE_C = joined([trunk, c, c2], "tpl_conifer"); TREE_C.location = (0, 0, -500)
    t2 = cyl("tpl_trunk2", (0, 0, 0.7), 0.16, 1.4, mat("bark", (0.3, 0.2, 0.11), 0.9), verts=8)
    blobs = [t2]
    for k, (x, y, z, r) in enumerate(((0, 0, 2.0, 1.1), (0.6, 0.3, 1.7, 0.8), (-0.5, -0.4, 1.8, 0.85), (0.1, -0.2, 2.6, 0.75))):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=(x, y, z))
        o = bpy.context.object; o.data.materials.append(mat("oak", (0.2, 0.32, 0.12), 0.85)); blobs.append(o)
    TREE_R = joined(blobs, "tpl_round"); TREE_R.location = (0, 0, -500)


def hill(name, c, sc, m, trees=0, seed=1, kinds=(0, 1), tmin=0.8, tmax=1.4, front_y=None):
    ell(name, c, sc, m, seg=40)
    r = random.Random(seed)
    for i in range(trees):
        for _ in range(20):
            u, v = r.uniform(-0.92, 0.92), r.uniform(-0.92, 0.92)
            q = 1 - u * u - v * v
            if q > 0.05: break
        x, y = c[0] + u * sc[0], c[1] + v * sc[1]
        z = c[2] + sc[2] * math.sqrt(max(q, 0)) - 0.3
        if z < 0.8: continue
        src = TREE_C if r.choice(kinds) == 0 else TREE_R
        linked(f"{name}_t{i}", src, (x, y, z), r.uniform(tmin, tmax), r.uniform(0, 6.28))


def cellhouse(R):
    """Main cell block on the island top; long axis along X. Roof top at z=8.6 (world)."""
    box("ch_main", (0, 1.5, 6.6), (14, 5.0, 4.0), CONC, R, bevel=0.08)
    box("ch_roof", (0, 1.5, 8.7), (14.3, 5.3, 0.25), CONC2, R, bevel=0.05)
    box("ch_wing", (-8.2, 1.5, 6.1), (3.0, 7.0, 3.0), CONC2, R, bevel=0.06)
    box("ch_wing2", (8.0, 1.5, 6.0), (2.6, 6.0, 2.8), CONC2, R, bevel=0.06)
    for i in range(13):
        x = -6.0 + i * 1.0
        for side in (-1, 1):
            lit = (i * 7 + side) % 5 == 0
            box(f"ch_w{i}_{side}", (x, 1.5 + side * 2.52, 6.8), (0.42, 0.06, 2.2), LITWIN if lit else DARKWIN, R, bevel=0)
    for j, x in enumerate((-4.5, -1.5, 1.5, 4.5)):
        box(f"ch_vent{j}", (x, 1.5, 9.05), (0.6, 0.6, 0.5), CONC2, R, bevel=0.04)
        box(f"ch_ventcap{j}", (x, 1.5, 9.35), (0.8, 0.8, 0.1), IRON, R, bevel=0.02)
    # bakery smokestack at the back
    cyl("ch_stack", (-6.4, 4.3, 7.8), 0.3, 6.0, mat("brick", (0.55, 0.3, 0.22), 0.85), R)


def island():
    R = empty("island")
    ROCK = rock_mat("rock", (0.16, 0.15, 0.13), (0.38, 0.33, 0.26)); ROCK2 = rock_mat("rock2", (0.2, 0.18, 0.15), (0.3, 0.33, 0.2))
    for i, (x, y, z, a, b, c) in enumerate(((0, 0, -1.2, 15, 9.5, 5.8), (-6, 2, -1.0, 9, 7, 5.5), (7, -1, -1.2, 9, 7, 4.8),
                                            (2, 4, -0.8, 10, 6, 5.6), (-2, -5, -1.4, 8, 5, 4.0))):
        ell(f"rock{i}", (x, y, z), (a, b, c), ROCK if i % 2 else ROCK2, R, seg=28)
    box("plateau", (0, 1.5, 4.4), (19, 8.5, 0.6), GRASS, R, bevel=0.3)
    cellhouse(R)
    # lighthouse
    cyl("lh_tower", (-10.5, 0.5, 7.5), 0.45, 6.0, CONC, R)
    cyl("lh_gallery", (-10.5, 0.5, 10.55), 0.75, 0.12, IRON, R)
    cyl("lh_lamp", (-10.5, 0.5, 11.0), 0.42, 0.8, glow("lhlamp", (1.0, 0.9, 0.6), 12), R)
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.6, radius2=0.05, depth=0.6, location=(-10.5, 0.5, 11.7))
    o = bpy.context.object; o.data.materials.append(IRON); o.parent = R
    # water tower
    for dx in (-0.6, 0.6):
        for dy in (-0.6, 0.6): cyl(f"wt_leg{dx}{dy}", (9.5 + dx, -4.5 + dy, 6.6), 0.07, 4.4, IRON, R, verts=8)
    cyl("wt_tank", (9.5, -4.5, 9.4), 1.1, 1.6, mat("tank", (0.7, 0.68, 0.62), 0.6), R)
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=1.2, radius2=0.1, depth=0.6, location=(9.5, -4.5, 10.5))
    o = bpy.context.object; o.data.materials.append(IRON); o.parent = R
    # guard tower with red siren
    cyl("gt_post", (6.5, -5.2, 6.5), 0.25, 4.0, CONC2, R)
    box("gt_hut", (6.5, -5.2, 8.8), (1.2, 1.2, 0.9), CONC, R)
    SIREN.append(ell("siren1", (6.5, -5.2, 9.45), (0.18,) * 3, REDLAMP, R))
    SIREN.append(ell("siren2", (-10.5, 0.5, 12.1), (0.14,) * 3, REDLAMP, R))
    # lower buildings near the dock
    box("barracks", (4.5, -8.0, 1.8), (6.0, 2.2, 2.4), city_mat("barmat", (0.8, 0.75, 0.66), scale=1.8, bias=0.5), R, bevel=0.06)
    box("barr_roof", (4.5, -8.0, 3.1), (6.3, 2.5, 0.2), mat("redroof", (0.5, 0.18, 0.12), 0.8), R, bevel=0.04)
    box("dock", (6.5, -11.2, 0.35), (5.0, 2.0, 0.3), WOOD, R, bevel=0.03)
    for i in range(5): cyl(f"pile{i}", (4.2 + i * 1.15, -12.1, 0.2), 0.12, 1.2, WOOD, R, verts=8)
    box("house_w", (-5.5, -4.5, 5.2), (2.5, 2.0, 1.6), mat("whouse", (0.9, 0.86, 0.76), 0.8), R, bevel=0.05)
    box("house_wr", (-5.5, -4.5, 6.1), (2.7, 2.2, 0.2), mat("redroof", (0.5, 0.18, 0.12), 0.8), R, bevel=0.04)
    # cypress trees and bushes on the island
    r = random.Random(4)
    for i, (x, y) in enumerate(((-9, -3), (-7.6, -4.6), (-3, -4.2), (1, -4.4), (3.5, -4.4), (-12.5, 3), (11.5, 2), (12, -1.5), (-2, 5.8), (2.5, 5.9))):
        linked(f"is_tree{i}", TREE_C if i % 3 else TREE_R, (x, y, 4.4), r.uniform(0.45, 0.65), r.uniform(0, 6))
    for i in range(18):
        a = r.uniform(0, 6.28)
        ell(f"bush{i}", (math.cos(a) * r.uniform(9, 13), math.sin(a) * r.uniform(5, 7), r.uniform(1.5, 3.5)), (0.9, 0.9, 0.6), GRASS, R, seg=12)
    # fence on the top
    for i in range(18):
        cyl(f"fpost{i}", (-9 + i * 1.05, -3.9, 5.2), 0.04, 1.2, IRON, R, verts=6)
    box("fwire", (-0.1, -3.9, 5.6), (18, 0.03, 0.03), IRON, R, bevel=0)
    return R


def bay(night=False):
    global WMAT, BEAM
    tree_templates()
    WMAT = water_mat()
    bpy.ops.mesh.primitive_plane_add(size=5000, location=(0, 0, 0)); w = bpy.context.object; w.name = "water"
    w.data.materials.append(WMAT)
    island()
    # far shore with the city (to +Y)
    land = mat("land", (0.3, 0.33, 0.2), 0.95)
    box("shore_n", (0, 190, 0.6), (700, 200, 1.6), land, bevel=0)
    box("seawall", (0, 90.5, 0.5), (700, 1.2, 1.4), CONC2, bevel=0)
    r = random.Random(9)
    walls = [(0.42, 0.38, 0.34), (0.32, 0.33, 0.36), (0.5, 0.42, 0.33), (0.38, 0.3, 0.27)]
    cms = [city_mat(f"city{i}", walls[i]) for i in range(4)]
    for i in range(230):
        x = r.uniform(-170, 170); y = r.uniform(96, 140)
        h = r.uniform(2.5, 7) + (r.uniform(4, 14) if abs(x) < 45 and r.random() < 0.35 else 0)
        wdt = r.uniform(2.5, 6)
        box(f"bld{i}", (x, y, 1.4 + h / 2), (wdt, r.uniform(2.5, 6), h), cms[i % 4], bevel=0.05)
    for i in range(60):
        x = -160 + i * 5.4
        cyl(f"lamp{i}", (x, 91.4, 2.2), 0.05, 2.0, IRON, verts=6)
        ell(f"lampg{i}", (x, 91.4, 3.25), (0.16,) * 3, LITWIN, seg=8)
    for i in range(6):
        box(f"pier{i}", (-120 + i * 45, 84, 0.5), (3.0, 12, 0.6), WOOD, bevel=0.03)
        box(f"pshed{i}", (-120 + i * 45, 82, 1.9), (2.6, 7, 2.2), cms[(i + 1) % 4], bevel=0.04)
    # hills with trees behind the city, and on the left shore
    hm = mat("hillg", (0.24, 0.32, 0.14), 0.95); hm2 = mat("hillg2", (0.3, 0.33, 0.17), 0.95)
    for i in range(9):
        x = -200 + i * 50 + r.uniform(-10, 10)
        hill(f"nhill{i}", (x, r.uniform(150, 190), -2), (r.uniform(34, 50), r.uniform(25, 35), r.uniform(22, 38)), hm if i % 2 else hm2,
             trees=70, seed=20 + i, tmin=1.6, tmax=2.6)
    box("shore_w", (-260, 0, 0.6), (300, 400, 1.6), land, bevel=0)
    for i in range(6):
        y = -150 + i * 55
        hill(f"whill{i}", (r.uniform(-170, -130), y, -3), (r.uniform(30, 45), r.uniform(28, 40), r.uniform(25, 42)), hm2 if i % 2 else hm,
             trees=80, seed=50 + i, tmin=1.6, tmax=2.8)
    for i in range(14):
        linked(f"wtree{i}", TREE_C, (r.uniform(-118, -105), r.uniform(-120, 140), 1.4), r.uniform(1.2, 2), r.uniform(0, 6))
    # distant ridge all round
    for i in range(10):
        a = math.radians(-60 + i * 22)
        ell(f"ridge{i}", (math.sin(a) * 420, math.cos(a) * 420, -20), (110, 60, r.uniform(45, 80)), mat("ridge", (0.28, 0.3, 0.32), 0.95), seg=24)
    # boats
    for i, (x, y) in enumerate(((-40, 40), (30, 55), (55, 20), (-65, -10), (25, -45), (-25, 70))):
        B = empty(f"boat{i}", (x, y, 0))
        ell(f"hull{i}", (0, 0, 0.25), (1.6, 0.55, 0.35), mat("hull", (0.9, 0.9, 0.88), 0.4), B, seg=16)
        cyl(f"mast{i}", (0, 0, 2.0), 0.04, 3.4, WOOD, B, verts=6)
        bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=1.0, radius2=0, depth=3.0, location=(0, 0, 0))
        s = bpy.context.object; s.name = f"sail{i}"; s.data.materials.append(mat("sail", (0.96, 0.94, 0.88), 0.6))
        s.parent = B; s.location = (-0.5, 0, 2.0); s.scale = (0.9, 0.03, 1.0)
        ell(f"blight{i}", (0, 0, 3.75), (0.07,) * 3, LITWIN, B, seg=8)
        BOATS.append((B, x, y, r.uniform(0, 6)))
    # ferry
    F = empty("ferry", (60, 50, 0))
    box("ferryh", (0, 0, 0.6), (8, 2.6, 1.2), mat("fwhite", (0.92, 0.9, 0.86), 0.4), F, bevel=0.2)
    box("ferryc", (0, 0, 1.7), (5, 2.0, 1.0), city_mat("fcab", (0.9, 0.88, 0.84), scale=2.6, bias=0.2), F, bevel=0.1)
    cyl("ferrys", (1.5, 0, 2.6), 0.3, 1.0, mat("fstack", (0.7, 0.15, 0.1), 0.5), F)
    BOATS.append((F, 60, 50, 0.0))
    # gulls
    gm = mat("gull", (0.95, 0.95, 0.95), 0.5)
    for i in range(12):
        G = empty(f"gull{i}")
        ell(f"gb{i}", (0, 0, 0), (0.25, 0.08, 0.08), gm, G, seg=8)
        wl = empty(f"gwl{i}", (0, 0.04, 0), G); box(f"gwlm{i}", (0, 0.3, 0), (0.18, 0.6, 0.02), gm, wl, bevel=0)
        wr = empty(f"gwr{i}", (0, -0.04, 0), G); box(f"gwrm{i}", (0, -0.3, 0), (0.18, 0.6, 0.02), gm, wr, bevel=0)
        GULLS.append((G, wl, wr, r.uniform(0, 6.28), r.uniform(8, 16), r.uniform(9, 15)))
    # moon
    ell("moon", (-140, 380, 120), (9, 9, 9), glow("moonm", (0.95, 0.95, 1.0), 3), seg=24)
    # lighthouse beam (cone) on a pivot
    BEAM = empty("beampiv", (-10.5, 0.5, 11.0))
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=2.2, radius2=0.15, depth=60, location=(0, 0, 0))
    c = bpy.context.object; c.name = "beam"; c.data.materials.append(beam_mat()); c.parent = BEAM
    c.rotation_euler = (math.pi / 2 + 0.08, 0, 0); c.location = (0, -30, -2.4)
    c.visible_shadow = False
    if night:
        set_sun(2, -20, energy=0.6, col=(0.55, 0.65, 1.0), sky_strength=0.035)
    else:
        set_sun(3, -25, energy=2.2, col=(1.0, 0.62, 0.38), sky_strength=0.11)
    # soft moon fill
    bpy.ops.object.light_add(type="SUN"); m = bpy.context.object; m.name = "moonlight"
    m.data.energy = 0.5 if not night else 0.9; m.data.color = (0.55, 0.65, 1.0); m.rotation_euler = Euler((math.radians(50), 0, math.radians(160)))


def bay_update(t):
    if WMAT is not None:
        mp = WMAT.node_tree.nodes.get("wmap"); mp.inputs["Location"].default_value = (t * 0.35, t * 0.2, t * 0.12)
    if BEAM is not None: BEAM.rotation_euler = (0, 0, t * 0.9)
    for i, o in enumerate(SIREN):
        o.hide_render = (int(t * 2.5 + i) % 2) == 0
    for B, x, y, ph in BOATS:
        B.location = (x + t * 0.6, y, 0.1 * math.sin(t * 1.4 + ph)); B.rotation_euler = (0.04 * math.sin(t * 1.1 + ph), 0.03 * math.sin(t * 1.3 + ph), 0)
    for G, wl, wr, ph, rad, h in GULLS:
        a = ph + t * 0.35
        G.location = (math.cos(a) * rad, math.sin(a) * rad * 0.7 - 2, h + 0.6 * math.sin(t * 0.8 + ph))
        G.rotation_euler = (0, 0, a + math.pi / 2)
        f = 0.5 * math.sin(t * 9 + ph * 3)
        wl.rotation_euler = (f, 0, 0); wr.rotation_euler = (-f, 0, 0)


# ------------------------------------------------------------------ the cell (built far below)
CZ = -300.0
DUST = []


def cell():
    """Cell interior at (0,0,CZ). Back wall at x=-2.3 (vent), bars at x=+2.3, corridor beyond (+x)."""
    R = empty("cell", (0, 0, CZ))
    wall2 = mat("corr", (0.72, 0.7, 0.62), 0.85)
    box("c_floor", (2, 0, -0.1), (12, 12, 0.2), mat("cfloor", (0.45, 0.45, 0.42), 0.6), R, bevel=0)
    box("c_ceil", (2, 0, 3.4), (12, 12, 0.2), CELLWALL, R, bevel=0)
    box("c_back", (-2.45, 0, 1.6), (0.3, 4.4, 3.4), CELLWALL, R, bevel=0)
    box("c_left", (0, -1.75, 1.6), (4.6, 0.3, 3.4), CELLWALL, R, bevel=0)
    box("c_right", (0, 1.75, 1.6), (4.6, 0.3, 3.4), CELLWALL, R, bevel=0)
    box("c_corrwall", (6.0, 0, 1.6), (0.3, 12, 3.4), wall2, R, bevel=0)
    box("c_corrL", (3.5, -5.6, 1.6), (5, 0.3, 3.4), wall2, R, bevel=0)
    box("c_corrR", (3.5, 5.6, 1.6), (5, 0.3, 3.4), wall2, R, bevel=0)
    # neighbour cell fronts in the corridor
    for side in (-1, 1):
        box(f"c_nb{side}", (2.4, side * 3.6, 1.6), (0.3, 3.6, 3.4), CELLWALL, R, bevel=0)
        for k in range(8): cyl(f"c_nbbar{side}{k}", (2.6, side * (2.1 + k * 0.4), 1.5), 0.035, 3.0, IRON, R, verts=8)
    # bars
    for k in range(9): cyl(f"c_bar{k}", (2.3, -1.6 + k * 0.4, 1.5), 0.04, 3.0, IRON, R, verts=8)
    for z in (0.08, 1.4, 2.95): box(f"c_rail{z}", (2.3, 0, z), (0.1, 3.4, 0.1), IRON, R, bevel=0.01)
    # vent grille in the back wall (low, on the left of the sink)
    box("c_ventfr", (-2.28, -0.5, 0.45), (0.06, 0.75, 0.55), mat("ventfr", (0.4, 0.42, 0.4), 0.5, metal=0.5), R, bevel=0.01)
    for k in range(7): box(f"c_slot{k}", (-2.24, -0.5, 0.25 + k * 0.065), (0.04, 0.62, 0.025), IRON, R, bevel=0)
    box("c_hole", (-2.29, -0.5, 0.45), (0.04, 0.8, 0.6), mat("hole", (0.02, 0.02, 0.02), 0.9), R, bevel=0)
    # bunk with blanket and pillow along the right wall
    box("c_bunk", (0, 1.15, 0.55), (3.6, 1.0, 0.12), IRON, R, bevel=0.02)
    for dx in (-1.7, 1.7): box(f"c_bleg{dx}", (dx, 1.15, 0.28), (0.08, 0.9, 0.55), IRON, R, bevel=0)
    box("c_mattress", (0, 1.15, 0.7), (3.5, 0.95, 0.2), mat("matt", (0.85, 0.82, 0.74), 0.8), R, bevel=0.06)
    box("c_blanket", (0.4, 1.15, 0.85), (2.6, 1.0, 0.18), mat("blanket", (0.35, 0.33, 0.3), 0.9), R, bevel=0.08)
    ell("c_lump", (0.5, 1.15, 0.95), (1.1, 0.4, 0.18), mat("blanket", (0.35, 0.33, 0.3), 0.9), R, seg=16)
    ell("c_pillow", (-1.35, 1.15, 0.92), (0.35, 0.42, 0.12), mat("pillow", (0.93, 0.92, 0.88), 0.7), R, seg=16)
    # sink, toilet, shelf
    box("c_sink", (-2.05, -1.2, 0.95), (0.4, 0.55, 0.25), mat("porc", (0.95, 0.95, 0.93), 0.25), R, bevel=0.06)
    ell("c_toilet", (-1.95, 0.35, 0.35), (0.3, 0.25, 0.32), mat("porc", (0.95, 0.95, 0.93), 0.25), R, seg=16)
    box("c_shelf", (-2.15, 0.3, 2.1), (0.35, 2.4, 0.06), WOOD, R, bevel=0.01)
    for k, c in enumerate(((0.6, 0.15, 0.1), (0.15, 0.3, 0.5), (0.2, 0.45, 0.2), (0.7, 0.6, 0.2))):
        box(f"c_book{k}", (-2.15, -0.6 + k * 0.17, 2.3), (0.25, 0.14, 0.36), mat(f"book{k}", c, 0.7), R, bevel=0.01)
    cyl("c_cup", (-2.15, 1.0, 2.2), 0.07, 0.16, mat("tin", (0.7, 0.7, 0.72), 0.3, metal=1), R)
    box("c_picture", (-2.29, 1.0, 1.6), (0.02, 0.5, 0.4), mat("photo", (0.6, 0.5, 0.35), 0.6), R, bevel=0)
    box("c_table", (-1.95, -1.3, 0.55), (0.5, 0.35, 0.05), WOOD, R, bevel=0.01)
    # lighting: bulb in the cell + corridor lamps
    cyl("c_bulbcord", (0, 0, 3.15), 0.01, 0.3, IRON, R, verts=6)
    ell("c_bulb", (0, 0, 2.95), (0.07,) * 3, glow("bulb", (1.0, 0.85, 0.6), 6), R, seg=10)
    L1 = point("c_light", (0, 0, CZ + 2.8), 90, (1.0, 0.8, 0.55), 0.15)
    for y in (-3.5, 0, 3.5): point(f"c_corrl{y}", (4.2, y, CZ + 3.0), 70, (1.0, 0.85, 0.65), 0.3)
    dm = mat("dust", (0.75, 0.72, 0.65), 0.9)
    for i in range(16): DUST.append(ell(f"dust{i}", (0, 0, -900), (0.012,) * 3, dm, seg=6))
    return R, L1


def prisoner(name, hair=(0.12, 0.08, 0.05), s=1.0):
    f = figure(name, skin="light", shirt=SHIRT, shorts=PANTS, hair=hair, height=s, moustache=False,
               long_sleeves=True, long_pants=True, socks=PANTS, shoes=(0.08, 0.06, 0.05))
    pose_stand(f)
    return f


def pose_kneel(f, t=0.0):
    s = f["s"]
    f["body"].location.z = 0.5 * s; f["body"].rotation_euler = (0, 0.25, 0)
    for key in ("L", "R"):
        hp, kn = f["legs"][key]; hp.rotation_euler = (0, -0.3, 0); kn.rotation_euler = (0, 1.9, 0)
    f["head"].rotation_euler = (0, 0.25, 0)


def guard(name):
    f = figure(name, skin="light", shirt=(0.14, 0.16, 0.22), shorts=(0.14, 0.16, 0.22), hair=(0.2, 0.14, 0.08), height=1.05,
               moustache=True, long_sleeves=True, long_pants=True, socks=(0.1, 0.1, 0.1), shoes=(0.03, 0.03, 0.03))
    hm = mat("gcap", (0.1, 0.12, 0.18), 0.6)
    cyl(name + "_cap", (0, 0, 0.2 * 1.05), 0.22 * 1.05, 0.12, hm, f["head"])
    ell(name + "_brim", (0.17, 0, 0.15), (0.12, 0.18, 0.025), mat("gbrim", (0.05, 0.05, 0.05), 0.4), f["head"])
    _, el, hand = f["arms"]["L"]
    fl = cyl(name + "_torch", (0.08, 0, -0.33), 0.05, 0.28, IRON, el, rot=(0, math.pi / 2, 0))
    bpy.ops.object.light_add(type="SPOT"); sp = bpy.context.object; sp.name = name + "_spot"
    sp.data.energy = 120; sp.data.spot_size = math.radians(28); sp.data.spot_blend = 0.4; sp.data.color = (1, 0.93, 0.75)
    sp.data.shadow_soft_size = 0.05
    sp.parent = el; sp.location = (0.25, 0, -0.33); sp.rotation_euler = (0, -math.pi / 2, 0)
    pose_stand(f)
    return f


def dummy_head(name, loc):
    H = empty(name, loc)
    ell(name + "_face", (0, 0, 0), (0.2, 0.19, 0.22), mat("plasterskin", (0.9, 0.72, 0.6), 0.6), H)
    hair = ell(name + "_hair", (-0.03, 0, 0.06), (0.2, 0.2, 0.18), mat("dhair", (0.18, 0.12, 0.07), 0.8), H)
    ell(name + "_nose", (0.19, 0, 0), (0.04, 0.035, 0.04), mat("plasterskin", (0.9, 0.72, 0.6), 0.6), H)
    for side in (-1, 1):
        ell(name + f"_eye{side}", (0.17, 0.07 * side, 0.04), (0.02, 0.04, 0.012), mat("closed", (0.25, 0.15, 0.1), 0.6), H)
    H.rotation_euler = (0, -1.25, 0)
    return H, hair


# ------------------------------------------------------------------ raft + concertina
def raft(name, loc):
    R = empty(name, loc)
    tube = empty(name + "_tube", (0, 0, 0), R)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.22, major_segments=40, minor_segments=14)
    t = bpy.context.object; t.name = name + "_tor"; bpy.ops.object.shade_smooth(); t.data.materials.append(COAT)
    t.parent = tube; t.scale = (2.0, 0.95, 1.0)
    box(name + "_floor", (0, 0, -0.12), (3.6, 1.5, 0.06), COAT2, R, bevel=0.03)
    for k in range(8):
        a = k / 8 * math.tau
        box(name + f"_seam{k}", (math.cos(a) * 2.0, math.sin(a) * 0.95, 0.0), (0.05, 0.47, 0.47), COAT2, tube, rot=(0, 0, a), bevel=0.02)
    return R, tube


def concertina(name, loc, parent=None):
    R = empty(name, loc, parent)
    em = mat("conc_end", (0.45, 0.12, 0.08), 0.5)
    a = cyl(name + "_a", (0, 0, 0), 0.14, 0.1, em, R, rot=(0, math.pi / 2, 0), verts=6)
    b = cyl(name + "_b", (0.4, 0, 0), 0.14, 0.1, em, R, rot=(0, math.pi / 2, 0), verts=6)
    folds = [cyl(name + f"_f{k}", (0.07 + k * 0.045, 0, 0), 0.135, 0.03, mat("bellows", (0.92, 0.88, 0.75), 0.6), R, rot=(0, math.pi / 2, 0), verts=6) for k in range(7)]
    return R, a, b, folds


def concertina_set(c, k):
    R, a, b, folds = c
    L = 0.25 + 0.3 * k
    b.location.x = L
    for i, f in enumerate(folds): f.location.x = 0.05 + (i + 1) * (L - 0.05) / 8


# ------------------------------------------------------------------ office (shot 7)
def office():
    """Police office on the north shore, window wall at y=80 facing the island (-Y)."""
    O = (0, 86, 1.4)
    wm = mat("offwall", (0.62, 0.55, 0.45), 0.85)
    box("o_floor", (0, 86, 1.35), (12, 12, 0.1), mat("offfloor", (0.35, 0.22, 0.12), 0.45), bevel=0)
    box("o_ceil", (0, 86, 5.6), (12, 12, 0.2), wm, bevel=0)
    box("o_back", (0, 92, 3.5), (12, 0.3, 4.4), wm, bevel=0)
    box("o_l", (-6, 86, 3.5), (0.3, 12, 4.4), wm, bevel=0)
    box("o_r", (6, 86, 3.5), (0.3, 12, 4.4), wm, bevel=0)
    # front wall with a big window hole (x -2..2, z 2.4..4.8)
    box("o_fL", (-4.0, 80, 3.5), (4.0, 0.3, 4.4), wm, bevel=0)
    box("o_fR", (4.0, 80, 3.5), (4.0, 0.3, 4.4), wm, bevel=0)
    box("o_fB", (0, 80, 1.9), (4.0, 0.3, 1.0), wm, bevel=0)
    box("o_fT", (0, 80, 5.2), (4.0, 0.3, 0.8), wm, bevel=0)
    fr = mat("oframe", (0.85, 0.82, 0.75), 0.5)
    for x in (-2, 0, 2): box(f"o_mull{x}", (x, 80, 3.6), (0.08, 0.32, 2.4), fr, bevel=0)
    box("o_sill", (0, 80, 2.42), (4.2, 0.5, 0.08), fr, bevel=0.01)
    # desk, lamp, phone, files
    D = empty("o_desk", (0, 83.4, 1.4))
    wood = mat("odesk", (0.3, 0.17, 0.08), 0.4)
    box("o_top", (0, 0, 1.0), (3.0, 1.6, 0.1), wood, D, bevel=0.02)
    for dx in (-1.35, 1.35): box(f"o_side{dx}", (dx, 0, 0.5), (0.12, 1.5, 1.0), wood, D, bevel=0.01)
    box("o_blotter", (0, 0, 1.06), (1.6, 1.0, 0.02), mat("blot", (0.15, 0.3, 0.2), 0.8), D, bevel=0)
    cyl("o_lampbase", (1.1, 0.4, 1.1), 0.15, 0.06, mat("brass", (0.85, 0.65, 0.3), 0.3, metal=1), D)
    cyl("o_lampstem", (1.1, 0.4, 1.4), 0.025, 0.6, mat("brass", (0.85, 0.65, 0.3), 0.3, metal=1), D)
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.25, radius2=0.1, depth=0.25, location=(1.1, 0.4, 1.75))
    o = bpy.context.object; o.data.materials.append(mat("shade", (0.1, 0.35, 0.2), 0.4)); o.parent = D
    point("o_lamp", (1.1, 83.8, 3.0), 45, (1.0, 0.8, 0.5), 0.1)
    box("o_phone", (-1.05, 0.35, 1.12), (0.35, 0.25, 0.12), mat("bake", (0.05, 0.05, 0.05), 0.3), D, bevel=0.03)
    for k in range(3): box(f"o_file{k}", (-0.9, -0.3, 1.08 + k * 0.03), (0.5, 0.7, 0.025), mat("manila", (0.85, 0.72, 0.45), 0.7), D, rot=(0, 0, 0.05 * k), bevel=0)
    box("o_cab", (-4.6, 90.5, 2.4), (1.2, 1.0, 2.0), mat("cab", (0.4, 0.42, 0.4), 0.5, metal=0.4), bevel=0.03)
    box("o_board", (0, 91.8, 3.6), (3.0, 0.05, 1.6), mat("cork", (0.6, 0.45, 0.28), 0.9), bevel=0)
    for k in range(5): box(f"o_pin{k}", (-1.1 + k * 0.55, 91.75, 3.5 + 0.3 * math.sin(k)), (0.4, 0.02, 0.5), PAPER, bevel=0)
    area("o_fill", (0, 88, 5.3), (0, 83, 1.5), 300, 4, (1.0, 0.85, 0.7))
    # envelope + letter
    E = empty("env", (0, 83.4, 2.48))
    box("env_b", (0, 0, 0), (0.9, 0.6, 0.02), mat("envm", (0.88, 0.82, 0.68), 0.7), E, bevel=0)
    box("env_stamp", (0.33, 0.2, 0.015), (0.14, 0.12, 0.005), mat("stamp", (0.7, 0.1, 0.1), 0.6), E, bevel=0)
    LT = empty("letter", (0, 83.4, 2.5))
    box("let_p", (0, 0, 0), (0.75, 1.0, 0.01), PAPER, LT, bevel=0)
    for k in range(9):
        w = 0.6 if k < 8 else 0.3
        box(f"let_l{k}", (0.3 - w / 2 if k == 8 else 0, 0.38 - k * 0.08, 0.008), (w, 0.015, 0.003), INK, LT, bevel=0)
    return E, LT


# ------------------------------------------------------------------ build per shot
if SHOT in (1, 2, 5, 6, 7):
    bay(night=(SHOT in (6, 7)))
if SHOT in (3, 4, 6):
    CELLR, CL = cell()
if SHOT == 3:
    P = prisoner("p1"); P["root"].location = (-1.45, 0.15, CZ); P["root"].rotation_euler = (0, 0, math.pi + 0.45)
    pose_kneel(P)
    _, elR, handR = P["arms"]["R"]
    SPOON = empty("spoon", (0, 0, -0.32), elR)
    cyl("spoon_h", (0, 0, -0.12), 0.012, 0.25, mat("steel", (0.8, 0.8, 0.82), 0.2, metal=1), SPOON, verts=6)
    ell("spoon_b", (0, 0, -0.26), (0.04, 0.025, 0.06), mat("steel", (0.8, 0.8, 0.82), 0.2, metal=1), SPOON, seg=10)
    DR = empty("drill", (-1.95, -0.05, CZ + 0.45))
    box("drill_body", (0, 0, 0), (0.28, 0.2, 0.2), mat("drillm", (0.55, 0.12, 0.1), 0.4), DR, bevel=0.04)
    cyl("drill_motor", (0.1, 0, 0.12), 0.09, 0.15, IRON, DR)
    BIT = cyl("drill_bit", (-0.22, 0, 0), 0.015, 0.2, mat("steel", (0.8, 0.8, 0.82), 0.2, metal=1), DR, rot=(0, math.pi / 2, 0), verts=6)
if SHOT in (4, 6):
    DH, DHAIR = dummy_head("dhead", (-1.3, 1.15, CZ + 1.12))
    G = guard("g1")
if SHOT == 5:
    RF = empty("roofset", (0, 0, 0))
    RFT, TUBE = raft("raft", (1.2, 1.0, 8.95))
    COATS = []
    r5 = random.Random(3)
    for i in range(14):
        a = i / 14 * math.tau
        o = box(f"coat{i}", (0, 0, 0), (0.9, 0.55, 0.05), COAT if i % 2 else COAT2, bevel=0.03)
        COATS.append((o, (-3.6 + r5.uniform(-0.3, 0.3), -0.2 + r5.uniform(-0.3, 0.3), 8.9 + i * 0.05),
                       (1.2 + math.cos(a) * 1.8, 1.0 + math.sin(a) * 0.8, 9.1), a))
    P5 = [prisoner(f"r{i}", s=0.55, hair=[(0.12, 0.08, 0.05), (0.5, 0.35, 0.18), (0.3, 0.2, 0.1)][i]) for i in range(3)]
    CON = concertina("conc", (0, 0, 0))
    point("roofkey", (2.0, -2.5, 11.5), 160, (1.0, 0.75, 0.45), 0.6)
if SHOT == 6:
    RFT6, TUBE6 = raft("raft6", (0, -20, 0.15))
    P6 = [prisoner(f"q{i}", s=0.55, hair=[(0.12, 0.08, 0.05), (0.5, 0.35, 0.18), (0.3, 0.2, 0.1)][i]) for i in range(3)]
    PAD = []
    for i, f in enumerate(P6):
        _, el, _ = f["arms"]["R"]
        pd = cyl(f"paddle{i}", (0.0, 0, -0.5), 0.02, 0.9, WOOD, el, verts=6)
        PAD.append(pd)
    point("raftglow", (0, -20, 2.5), 30, (0.6, 0.7, 1.0), 1.0)
if SHOT == 7:
    ENV, LET = office()
    QM = text3d("qmark", "?", (-2, 0, 30), 9, GOLDM, rot=(math.pi / 2, 0, 0), extrude=0.6)


# ------------------------------------------------------------------ shots
def shot1(t, D):
    bay_update(t)
    k = ease(t / D)
    pos = vlerp((-6, -95, 30), (-5, -36, 12.5), ease(min(1, t / (D * 0.8))))
    look(cam, pos, (0, 1.5, lerp(5, 7, k)), lens=lerp(32, 40, k))
    if 5.0 < t < 5.6:
        cam.location.z += 0.08 * math.sin(t * 55)


def shot2(t, D):
    bay_update(t)
    a = math.radians(lerp(-125, -60, ease(t / D)))
    R = 46
    look(cam, (math.cos(a) * R, math.sin(a) * R, 9), (0, 6, 5.5), lens=30)


def shot3(t, D):
    # prisoner scraping at the vent; drill from t>5
    for i, o in enumerate(DUST):
        age = (t * 1.3 + i * 0.19) % 1.6
        if t > 5.0 and i % 2: age = (t * 2.2 + i * 0.11) % 1.2
        o.location = (-2.1 + 0.05 * age + 0.06 * math.sin(i), -0.5 + 0.5 * math.sin(i * 2.3) * 0.5, CZ + 0.5 - 0.35 * age * age)
    shR, elR, _ = P["arms"]["R"]; shL, elL, _ = P["arms"]["L"]
    if t < 5.0:
        sc = math.sin(t * 10)
        shR.rotation_euler = (-0.15 + 0.12 * sc, -1.25 + 0.12 * sc, 0); elR.rotation_euler = (0, -0.55, 0)
        shL.rotation_euler = (0.35, -0.6, 0); elL.rotation_euler = (0, -0.9, 0)
        SPOON.hide_render = False; DR.location = (-1.6, 0.6, CZ + 0.12)
    else:
        SPOON.hide_render = True
        shR.rotation_euler = (-0.05, -1.25, 0); elR.rotation_euler = (0, -0.4, 0)
        shL.rotation_euler = (0.05, -1.25, 0); elL.rotation_euler = (0, -0.4, 0)
        DR.location = (-1.98 + 0.01 * math.sin(t * 60), -0.45, CZ + 0.42 + 0.005 * math.sin(t * 73))
        BIT.rotation_euler = (t * 50, math.pi / 2, 0)
    P["head"].rotation_euler = (0, 0.25, 0.25 * math.sin(t * 0.7) if t < 3 else 0.6 * ease((t - 3) / 0.4) * (1 - ease((t - 4.2) / 0.4)))
    if t < 4.5:
        look(cam, vlerp((4.6, -0.6, CZ + 1.9), (2.5, -0.6, CZ + 1.5), ease(t / 4.5)), (-1.8, -0.2, CZ + 0.7), lens=26)
    else:
        kk = ease((t - 4.5) / 2.5)
        look(cam, vlerp((-0.2, -1.4, CZ + 1.15), (-0.8, -1.45, CZ + 0.9), kk), (-2.25, -0.45, CZ + 0.45), lens=lerp(28, 32, kk))


def shot4(t, D):
    # dummy head pops onto the pillow, hair added, guard passes with torch
    hk = pop((t - 0.6) / 0.6); DH.scale = (max(hk, 0.001),) * 3
    DHAIR.scale = (0.2, 0.2, 0.18) if t > 2.4 else (0.001, 0.001, 0.001)
    if 2.4 < t < 3.0:
        g = pop((t - 2.4) / 0.6); DHAIR.scale = (0.2 * g + 0.001, 0.2 * g + 0.001, 0.18 * g + 0.001)
    te = max(0.0, t - 3.8) - min(max(t - 5.6, 0.0), 1.0)
    gy = lerp(-5.0, 5.0, ease(min(1.0, te / 4.0)))
    G["root"].location = (3.7, gy, CZ); G["root"].rotation_euler = (0, 0, math.pi / 2)
    walking = 3.8 < t < 5.6 or t > 6.6
    if walking: pose_run(G, t * 7, amp=0.35, speed_lean=0.05, bob=0.02)
    else: pose_stand(G)
    sh, el, _ = G["arms"]["L"]
    sh.rotation_euler = (0, -1.2, 0.9 if 5.4 < t < 6.8 else 1.2); el.rotation_euler = (0, -0.2, 0)
    G["head"].rotation_euler = (0, 0, 1.0 if 5.4 < t < 6.8 else 0.3)
    if t < 3.8:
        look(cam, vlerp((1.2, -1.2, CZ + 1.7), (0.6, -0.6, CZ + 1.45), ease(t / 3.8)), (-1.3, 1.15, CZ + 1.0), lens=30)
    else:
        kk = ease((t - 3.8) / 2.0)
        look(cam, vlerp((-1.0, 0.2, CZ + 1.7), (-1.3, 0.4, CZ + 1.8), kk), (3.7, max(-1.6, min(1.2, gy)) * 0.8, CZ + 1.3), lens=lerp(24, 26, kk))


def shot5(t, D):
    bay_update(t)
    for i, (o, a, b, ang) in enumerate(COATS):
        kk = ease((t - 0.2 - i * 0.17) / 0.7)
        p = vlerp(a, b, kk); o.location = (p[0], p[1], p[2] + 0.8 * math.sin(kk * math.pi))
        o.rotation_euler = (0, 0, lerp(0, ang + math.pi / 2, kk))
        o.hide_render = t > 3.6
    infl = ease((t - 3.4) / 3.0)
    RFT.hide_render = False
    TUBE.scale = (1, 1, max(0.15, infl)); RFT.scale = (1, 1, 1) if t > 3.4 else (0.001,) * 3
    for ch in RFT.children_recursive: ch.hide_render = t <= 3.4
    # three men on the roof
    for i, f in enumerate(P5):
        pose_stand(f)
        f["root"].location = [(-2.6, -1.8, 8.82), (3.6, -0.9, 8.82), (-0.9, 2.9, 8.82)][i]
        f["root"].rotation_euler = (0, 0, [0.6, 2.6, -1.4][i])
    f = P5[0]
    sh, el, _ = f["arms"]["L"]; sh.rotation_euler = (0.3, -1.3, 0); el.rotation_euler = (0, -0.6, 0)
    sh, el, _ = f["arms"]["R"]; sh.rotation_euler = (-0.3, -1.3, 0); el.rotation_euler = (0, -0.6, 0)
    pk = 0.5 + 0.5 * math.sin(t * 7) if t > 3.2 else 0.5
    CON[0].location = (-2.6 + math.cos(0.6) * 0.45 - 0.2, -1.8 + math.sin(0.6) * 0.45 - 0.15 * pk, 8.82 + 0.62)
    CON[0].rotation_euler = (0, 0, 0.6 + math.pi / 2)
    concertina_set(CON, pk)
    for j in (1, 2):
        g = P5[j]; sh, el, _ = g["arms"]["R"]
        sh.rotation_euler = (0, -0.9 + 0.3 * math.sin(t * 4 + j), 0); el.rotation_euler = (0, -0.8, 0)
    k = ease(t / D)
    look(cam, vlerp((6.5, -7.5, 11.8), (5.0, -6.2, 11.0), k), (0.2, 0.6, 9.0), lens=lerp(26, 28, k))


def shot6(t, D):
    bay_update(t)
    if t < 6.6:
        # raft paddling away from the island toward the city lights
        y = lerp(-17, -30, t / 6.6)
        RFT6.location = (lerp(-4, 6, t / 6.6), y, 0.15 + 0.06 * math.sin(t * 2))
        RFT6.rotation_euler = (0.04 * math.sin(t * 1.7), 0.05 * math.sin(t * 1.3), math.radians(-20))
        for i, f in enumerate(P6):
            pose_sit(f)
            f["root"].parent = RFT6
            f["root"].location = (-1.1 + i * 1.1, 0.2 * (1 if i % 2 else -1), -0.15)
            f["root"].rotation_euler = (0, 0, 0)
            sh, el, _ = f["arms"]["R"]
            ph = t * 4 + i * 0.6
            sh.rotation_euler = (-0.6, -0.4 + 0.9 * math.sin(ph), 0); el.rotation_euler = (0, -0.4, 0)
        rp = RFT6.location
        look(cam, (rp.x + 6, rp.y - 7, 2.6), (rp.x - 1, rp.y + 6, 2.0), lens=26)
    else:
        # morning: the guard finds only the dummy head
        tt = t - 6.6
        DH.scale = (1, 1, 1); DHAIR.scale = (0.2, 0.2, 0.18)
        G["root"].location = (2.9, 0.4, CZ); G["root"].rotation_euler = (0, 0, math.pi * 0.92)
        pose_stand(G); sh, el, _ = G["arms"]["L"]; sh.rotation_euler = (0, -1.3, 0.2); el.rotation_euler = (0, -0.1, 0)
        mouth_open(G, ease(tt / 0.6))
        G["head"].rotation_euler = (0, 0.25, 0)
        look(cam, vlerp((0.4, -1.3, CZ + 1.7), (-0.2, -0.9, CZ + 1.5), ease(tt / 3)), (-1.3, 1.15, CZ + 1.0), lens=30)


def shot7(t, D):
    bay_update(t)
    # envelope slides in, letter rises and turns to camera
    ek = ease(t / 1.2)
    ENV.location = (lerp(-2.5, 0, ek), 83.4, 2.48)
    ENV.rotation_euler = (0, 0, lerp(0.8, 0.05, ek))
    lk = ease((t - 1.4) / 1.4)
    LET.location = (0, lerp(83.4, 83.2, lk), lerp(2.5, 3.2, lk))
    LET.rotation_euler = (lerp(0, math.radians(62), lk), 0, lerp(0, math.pi, lk))
    LET.hide_render = t < 1.3
    QM.location = (-2, 0, lerp(-6, 19, ease((t - 8.2) / 1.6)))
    QM.rotation_euler = (math.pi / 2, 0, math.pi + 0.25 * math.sin(t * 1.5))
    if t < 4.2:
        look(cam, vlerp((0.3, 85.6, 4.2), (0.1, 85.4, 3.9), ease(t / 4.2)), (0, 83.3, 2.75), lens=30)
    else:
        kk = ease((t - 4.2) / 4.8)
        p = vlerp((0.1, 85.4, 3.9), (0.0, 60.0, 9.5), kk)
        look(cam, p, vlerp((0, 83.3, 2.75), (0, 0, 9), ease((t - 4.2) / 2.4)), lens=lerp(30, 34, kk))


FN = {1: shot1, 2: shot2, 3: shot3, 4: shot4, 5: shot5, 6: shot6, 7: shot7}[SHOT]
cam.data.clip_end = 3000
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
