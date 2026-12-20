"""Render one shot of the 3D "10 Tevet" Short (respectful toy-diorama look, Cycles).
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
cam, sun = setup_render(res=(540, 960), samples=6)
cam.data.dof.aperture_fstop = 6.0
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


cam.data.dof.aperture_fstop = 4.0
JSTONE = mat("jstone", (0.78, 0.70, 0.56), 0.9)
JSTONE2 = mat("jstone2", (0.70, 0.62, 0.48), 0.9)
OLIVE = mat("olive", (0.38, 0.44, 0.30), 0.85)
SOIL = mat("soil", (0.52, 0.46, 0.34), 0.95)
TENT = mat("tent", (0.72, 0.62, 0.45), 0.8)
FIRE = glow("fire", (1.0, 0.45, 0.12), 14)
FLAME = glow("flame", (1.0, 0.62, 0.22), 22)
WAX = mat("wax", (0.95, 0.93, 0.88), 0.4)
GLASS = mat("glassc", (0.85, 0.75, 0.55), 0.15)
INST = {}
def inst(key, builder, name, loc, s=1.0, rz=0.0):
    if key not in INST:
        o = builder(); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); o.location = (0, 0, -700); INST[key] = o
    return linked(name, INST[key], loc, s, rz)


def olive_tpl():
    t = cyl("ot_trunk", (0, 0, 0.5), 0.14, 1.0, mat("bark", (0.3, 0.25, 0.18), 0.9), verts=8)
    ps = [t]
    for (x, y, z, r) in ((0, 0, 1.4, 0.8), (0.5, 0.2, 1.2, 0.6), (-0.45, -0.3, 1.25, 0.6)):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=(x, y, z)); o = bpy.context.object; o.data.materials.append(OLIVE); ps.append(o)
    return joined(ps, "olivetpl")


def jhill(name, c, sc, m, trees=0, seed=1, olive=0.6):
    ell(name, c, sc, m, seg=40)
    r = random.Random(seed)
    for i in range(trees):
        for _ in range(20):
            u, v = r.uniform(-0.92, 0.92), r.uniform(-0.92, 0.92); q = 1 - u * u - v * v
            if q > 0.05: break
        x, y = c[0] + u * sc[0], c[1] + v * sc[1]; z = c[2] + sc[2] * math.sqrt(max(q, 0)) - 0.2
        if z < 0.3: continue
        if r.random() < olive: inst("olive", olive_tpl, f"{name}_o{i}", (x, y, z), r.uniform(1.0, 1.8), r.uniform(0, 6))
        else: linked(f"{name}_t{i}", TREE_C, (x, y, z), r.uniform(0.7, 1.2), r.uniform(0, 6))


def landscape(seed=3, gz=0.0, dmul=1.0):
    tree_templates()
    box("ground", (0, 0, gz - 0.5), (4000, 4000, 1.0), SOIL, bevel=0)
    r = random.Random(seed)
    hm = mat("jh1", (0.50, 0.48, 0.32), 0.95); hm2 = mat("jh2", (0.45, 0.45, 0.30), 0.95)
    for i in range(16):
        a = math.radians(i * 22.5 + r.uniform(-6, 6)); d = r.uniform(150, 230) * dmul
        jhill(f"hill{i}", (math.sin(a) * d, math.cos(a) * d, gz - 10), (r.uniform(60, 90), r.uniform(50, 70), r.uniform(35, 60)), hm if i % 2 else hm2, trees=45, seed=10 + i)
    for i in range(12):
        a = math.radians(i * 30); d = 520 * dmul
        ell(f"far{i}", (math.sin(a) * d, math.cos(a) * d, gz - 30), (190, 110, r.uniform(70, 110)), mat("farh", (0.42, 0.42, 0.40), 0.95), seg=24)


def ancient_city():
    jhill("cityhill", (0, 0, -18), (60, 60, 34), mat("chill", (0.55, 0.5, 0.36), 0.95), trees=50, seed=2, olive=0.9)
    Z = 15.0; R = 30.0
    for i in range(40):
        a = i / 40 * math.tau
        box(f"wall{i}", (math.cos(a) * R, math.sin(a) * R, Z + 2.0), (5.0, 1.4, 5.0), JSTONE, rot=(0, 0, a + math.pi / 2), bevel=0.05)
        if i % 5 == 0:
            cyl(f"tow{i}", (math.cos(a) * R, math.sin(a) * R, Z + 3.0), 2.0, 7.0, JSTONE2)
    r = random.Random(4)
    for i in range(110):
        a = r.uniform(0, math.tau); d = r.uniform(4, 26)
        x, y = math.cos(a) * d, math.sin(a) * d
        if abs(x) < 7 and abs(y - 4) < 7: continue
        inst(("hs", i % 4), lambda: box("hstpl", (0, 0, 1.2), (r.choice((2.5, 3.2, 4.0)), r.choice((2.5, 3.0)), 2.4), JSTONE if i % 2 else JSTONE2, bevel=0.04),
             f"hs{i}", (x, y, Z - 0.4 + (26 - d) * 0.12), 1.0, r.uniform(0, 1.5))
    box("bigbld", (0, 4, Z + 5.5), (12, 9, 6), JSTONE, bevel=0.1)
    box("bigbld2", (0, 4, Z + 9.5), (8, 6, 2.5), JSTONE2, bevel=0.08)
    box("court", (0, 4, Z + 2.2), (16, 14, 1.2), JSTONE2, bevel=0.1)
    for i in range(10):
        pt = (i * 0.37) % 1
        lit = point(f"cityfire{i}", (r.uniform(-20, 20), r.uniform(-20, 20), Z + 4), 30, (1, 0.55, 0.25), 0.5)


FIRES = []
def camp():
    r = random.Random(8)
    def tent_tpl():
        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=2.0, radius2=0.05, depth=2.6, location=(0, 0, 1.3)); o = bpy.context.object; o.data.materials.append(TENT); return o
    for ring in range(3):
        for i in range(36):
            a = i / 36 * math.tau + ring * 0.08; d = 75 + ring * 14 + r.uniform(-4, 4)
            x, y = math.cos(a) * d, math.sin(a) * d
            inst("tent", tent_tpl, f"tent{ring}_{i}", (x, y, 0), r.uniform(0.9, 1.3), r.uniform(0, 1.5))
            if i % 3 == 0:
                f = ell(f"cf{ring}_{i}", (x + 3, y, 0.3), (0.45, 0.45, 0.6), FIRE, seg=10); FIRES.append(f)
            if i % 6 == 0:
                cyl(f"banp{ring}{i}", (x - 2, y, 2.5), 0.06, 5, mat("pole", (0.3, 0.2, 0.1), 0.8), verts=6)
                box(f"ban{ring}{i}", (x - 2, y + 0.7, 4.4), (0.05, 1.4, 0.9), mat("banner", (0.15, 0.25, 0.6), 0.7), bevel=0)


def stars(n=220, seed=5):
    r = random.Random(seed); m = glow("star", (1, 1, 1), 6)
    for i in range(n):
        az = r.uniform(-180, 180); el = r.uniform(8, 60); D = 1500
        x = D * math.cos(math.radians(el)) * math.sin(math.radians(az)); y = D * math.cos(math.radians(el)) * math.cos(math.radians(az))
        inst("star", lambda: ell("startpl", (0, 0, 0), (1, 1, 1), m, seg=6), f"star{i}", (x, y, D * math.sin(math.radians(el))), r.uniform(0.8, 1.8))


def moonlight(strength=0.9):
    bpy.ops.object.light_add(type="SUN"); m = bpy.context.object; m.name = "moonlight"
    m.data.energy = strength; m.data.color = (0.55, 0.65, 1.0); m.rotation_euler = Euler((math.radians(55), 0, math.radians(160)))


CANDLES = []
def candle(name, loc, s=1.0):
    C = empty(name, loc)
    cyl(name + "_g", (0, 0, 0.32 * s), 0.18 * s, 0.64 * s, mat("glassc2", (0.9, 0.8, 0.6), 0.05), C, verts=20)
    cyl(name + "_w", (0, 0, 0.25 * s), 0.16 * s, 0.5 * s, WAX, C, verts=20)
    F = ell(name + "_f", (0, 0, 0.62 * s), (0.05 * s, 0.05 * s, 0.12 * s), FLAME, C, seg=10)
    L = point(name + "_l", (loc[0], loc[1], loc[2] + 0.9 * s), 6 * s, (1, 0.6, 0.25), 0.1)
    CANDLES.append((C, F, L, random.random() * 6))
    return C


def modern_city(seed=6, gz=-30.0):
    r = random.Random(seed)
    cm = city_mat("jcity", (0.40, 0.36, 0.30), lit=(1.0, 0.78, 0.45), scale=0.35, bias=0.35, emit=3.0)
    for i in range(320):
        a = r.uniform(-1.0, 1.0); d = r.uniform(120, 460)
        x, y = math.sin(a) * d, math.cos(a) * d
        h = r.uniform(5, 12) + (r.uniform(6, 18) if r.random() < 0.12 else 0)
        z = gz + 10 * (1 + math.sin(x / 60)) + 0.04 * d
        box(f"bld{i}", (x, y, z + h / 2), (r.uniform(6, 12), r.uniform(6, 10), h), cm, bevel=0)
    for i in range(90):
        a = r.uniform(-1.0, 1.0); d = r.uniform(100, 400)
        ell(f"slg{i}", (math.sin(a) * d, math.cos(a) * d, gz + 10 * (1 + math.sin(math.sin(a) * d / 60)) + 0.04 * d + 4), (0.6,) * 3, LITWIN, seg=8)


# ================================================================== build per shot
if SHOT in (2, 3):
    landscape(); ancient_city(); camp()
    if SHOT == 2: set_sun(4, -40, energy=2.0, col=(1.0, 0.6, 0.35), sky_strength=0.14)
    else: set_sun(1, -40, energy=0.8, col=(1.0, 0.5, 0.3), sky_strength=0.06); moonlight(0.6); stars()
if SHOT in (1, 4, 5, 6):
    landscape(seed=9, gz=-30.0, dmul=2.6); modern_city()
    box("terrace", (0, -10, -15), (60, 24, 30), JSTONE2, bevel=0.2)
    bpy.context.scene.view_settings.exposure = 0.1 if SHOT != 4 else -0.3
    # stone ledge of Jerusalem stone, the candles stand on it
    LZ = 1.2
    box("ledge", (0, 0, LZ / 2), (14, 2.2, LZ), JSTONE, bevel=0.06)
    for i in range(7): box(f"lstone{i}", (-6 + i * 2.0, -1.11, LZ / 2), (1.9, 0.05, LZ - 0.1), JSTONE2, bevel=0.02)
    box("wallback", (0, 1.4, 2.2), (14, 0.6, 4.4), JSTONE2, bevel=0.06)
    for k in range(5): box(f"wb{k}", (0, 1.09, 0.6 + k * 0.85), (14, 0.02, 0.04), mat("mortar", (0.6, 0.55, 0.45), 0.9), bevel=0)
    if SHOT == 4:
        set_sun(5, -60, energy=2.0, col=(1.0, 0.62, 0.38), sky_strength=0.12)
    else:
        set_sun(1, -40, energy=0.25, col=(0.55, 0.65, 1.0), sky_strength=0.04); moonlight(0.35); stars()
        ell("moon", (-300, 1200, 380), (28, 28, 28), glow("moonm", (0.95, 0.95, 1.0), 3), seg=24)
    rr = random.Random(12)
    if SHOT == 1:
        candle("c0", (0.0, -0.3, LZ), 1.0)
    else:
        n = 1 if SHOT == 4 else 31
        pos = [(0.0, -0.3)] + [(-6.3 + (i % 15) * 0.9 + rr.uniform(-0.1, 0.1), -0.65 + (i // 15) * 0.75) for i in range(30)]
        for i in range(n): candle(f"c{i}", (pos[i][0], pos[i][1], LZ), 0.8 if i else 1.0)
    # the camera looks over the ledge towards the city: put the ledge in front of the city (city is at +Y)
    for o in [bpy.data.objects[n] for n in ("ledge", "wallback")]: pass
    bpy.data.objects["wallback"].hide_render = True
    for k in range(5): bpy.data.objects[f"wb{k}"].hide_render = True


def flicker(t):
    for C, F, L, ph in CANDLES:
        k = 1 + 0.12 * math.sin(t * 13 + ph) + 0.06 * math.sin(t * 29 + ph * 2)
        F.scale = (F.scale[0], F.scale[1], abs(F.scale[2]) * 0 + 0.12 * k * (C.scale[0] if C.scale[0] else 1))
        L.data.energy = (6 if C.scale[0] > 0.9 else 4.5) * k


def shot1(t, D):
    flicker(t)
    C, F, L, _ = CANDLES[0]
    lit = t > 0.8
    F.hide_render = not lit; L.data.energy = L.data.energy if lit else 0
    k = ease(t / D)
    look(cam, vlerp((0.9, -2.6, 2.3), (0.45, -1.6, 2.0), k), (0, -0.2, 1.75), lens=lerp(40, 48, k), focus=None)


def shot2(t, D):
    for f in FIRES: f.scale = (0.45, 0.45, 0.6 * (1 + 0.15 * math.sin(t * 9 + f.location.x)))
    k = ease(t / D)
    look(cam, vlerp((40, -170, 60), (25, -105, 38), k), (0, 0, 16), lens=lerp(26, 30, k))


def shot3(t, D):
    for f in FIRES: f.scale = (0.45, 0.45, 0.6 * (1 + 0.15 * math.sin(t * 9 + f.location.x)))
    a = math.radians(lerp(-70, -20, ease(t / D))); R = 95
    look(cam, (math.cos(a) * R, math.sin(a) * R, 34), (0, 0, 15), lens=28)


def shot4(t, D):
    flicker(t)
    k = ease(t / D)
    look(cam, vlerp((3, -9, 4.5), (1.2, -4.0, 2.6), k), vlerp((0, 40, 6), (0, -0.2, 1.6), ease((t - 2) / 6)), lens=lerp(26, 34, k))


def shot5(t, D):
    for i, (C, F, L, ph) in enumerate(CANDLES):
        on = t > 0.3 + i * 0.22 or i == 0
        F.hide_render = not on
    flicker(t)
    for i, (C, F, L, ph) in enumerate(CANDLES):
        if F.hide_render: L.data.energy = 0
    k = ease(t / D)
    look(cam, vlerp((-7.5, -4.2, 2.6), (5.5, -4.5, 2.8), k), vlerp((-4.5, -0.2, 1.4), (3, -0.2, 1.5), k), lens=30)


def shot6(t, D):
    flicker(t)
    k = ease(t / D)
    look(cam, vlerp((0.5, -4.5, 2.3), (0.0, -12, 16), k), vlerp((0, -0.2, 1.5), (0, 120, 12), ease((t - 1) / 7)), lens=lerp(30, 24, k))


for o in bpy.data.objects:
    if o.type == "LIGHT" and o.data.type != "SUN":
        o.visible_camera = False; o.visible_glossy = False
FN = {1: shot1, 2: shot2, 3: shot3, 4: shot4, 5: shot5, 6: shot6}[SHOT]
cam.data.clip_end = 5000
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
