"""Render the BOG & BOGI test (respectful toy-diorama look, Cycles).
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
TL = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "timeline.json"))); DUR = TL["T"]
FONT = "/home/claude/kapsulot-zman-media/tools/fonts/LiberationSans-Bold.ttf"

bpy.ops.wm.read_factory_settings(use_empty=True)
cam, sun = setup_render(res=(540, 960), samples=5)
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


# ================================================================== BOG & BOGI
def curls(parent, s, mh):
    r = random.Random(3)
    for i in range(34):
        a = r.uniform(0, math.tau); el = r.uniform(0.15, 1.35)
        x = math.cos(a) * math.cos(el) * 0.2 * s - 0.02 * s; y = math.sin(a) * math.cos(el) * 0.2 * s; z = 0.07 * s + math.sin(el) * 0.19 * s
        if x > 0.12 * s and z < 0.16 * s: continue
        ell(f"curl{i}", (x, y, z), (0.05 * s,) * 3, mh, parent, seg=8)


def bog():
    s = 1.0
    f = figure("bog", skin="tan", shirt=(0.55, 0.46, 0.35), shorts=(0.42, 0.34, 0.22), hair=(0.05, 0.035, 0.03), height=s,
               moustache=False, long_sleeves=True, long_pants=True, socks=(0.42, 0.34, 0.22), shoes=(0.92, 0.92, 0.9), slim=1.08)
    body, head = f["body"], f["head"]
    mh = mat("bog_hair", (0.05, 0.035, 0.03), 0.6)
    hood = mat("hoodie", (0.16, 0.16, 0.17), 0.8)
    ell("bog_hoodfront", (0.17 * s, 0, 0.36 * s), (0.07 * s, 0.13 * s, 0.3 * s), hood, body)
    ell("bog_hood", (-0.12 * s, 0, 0.66 * s), (0.12 * s, 0.2 * s, 0.1 * s), hood, body)
    for sd in (-1, 1): cyl(f"bog_string{sd}", (0.22 * s, 0.04 * sd * s, 0.5 * s), 0.008 * s, 0.16 * s, mat("str", (0.9, 0.9, 0.9), 0.6), body, verts=6)
    for sd in (-1, 1): ell(f"bog_lapel{sd}", (0.19 * s, 0.13 * sd * s, 0.52 * s), (0.05 * s, 0.07 * s, 0.12 * s), mat("sherpa", (0.6, 0.51, 0.4), 0.95), body, rot=(0.3 * sd, 0, 0))
    for sd in (-1, 1): box(f"bog_pocket{sd}", (0.205 * s, 0.13 * sd * s, 0.22 * s), (0.02, 0.1 * s, 0.09 * s), mat("sherpa2", (0.66, 0.57, 0.45), 0.95), body, bevel=0.01)
    # beard and curly hair
    ell("bog_beard", (0.1 * s, 0, -0.1 * s), (0.13 * s, 0.17 * s, 0.11 * s), mh, head)
    ell("bog_beard2", (0.15 * s, 0, -0.06 * s), (0.08 * s, 0.13 * s, 0.07 * s), mh, head)
    f["mouth"].location = (0.215 * s, 0, -0.095 * s)
    curls(head, s, mh)
    return f


def bogi(loc):
    R = empty("bogi", loc)
    TEAL = mat("teal", (0.0, 0.48, 0.5), 0.55); TEAL2 = mat("teal2", (0.0, 0.36, 0.42), 0.6)
    ORG = mat("borange", (0.95, 0.38, 0.05), 0.55); YEL = mat("byellow", (1.0, 0.78, 0.1), 0.5)
    BEAK = mat("beak", (0.82, 0.7, 0.52), 0.45); DARK = mat("sung", (0.03, 0.03, 0.04), 0.15, metal=0.3)
    B = empty("bogi_body", (0, 0, 0.2), R)
    ell("bogi_torso", (0, 0, 0.12), (0.22, 0.21, 0.3), TEAL, B)
    ell("bogi_belly", (0.09, 0, 0.08), (0.16, 0.17, 0.24), ORG, B)
    ell("bogi_chest", (0.12, 0, 0.24), (0.11, 0.14, 0.1), YEL, B)
    H = empty("bogi_head", (0.02, 0, 0.5), B)
    ell("bogi_skull", (0, 0, 0), (0.19, 0.18, 0.18), TEAL, H)
    for sd in (-1, 1):
        ell(f"bogi_cheek{sd}", (0.1, 0.1 * sd, -0.02), (0.08, 0.06, 0.09), YEL, H)
        ell(f"bogi_eye{sd}", (0.14, 0.085 * sd, 0.04), (0.05, 0.045, 0.055), mat("eye_white", (0.97, 0.97, 0.97), 0.2), H)
        ell(f"bogi_iris{sd}", (0.175, 0.087 * sd, 0.04), (0.025, 0.028, 0.032), mat("biris", (0.55, 0.28, 0.08), 0.2), H)
        ell(f"bogi_pup{sd}", (0.19, 0.088 * sd, 0.04), (0.012, 0.015, 0.018), mat("eye_black", (0.02, 0.02, 0.03), 0.15), H)
        ell(f"bogi_lid{sd}", (0.15, 0.085 * sd, 0.075), (0.045, 0.05, 0.02), TEAL, H)
        ell(f"bogi_lens{sd}", (0.08, 0.075 * sd, 0.15), (0.03, 0.07, 0.045), DARK, H, rot=(0, -0.7, 0))
    box("bogi_bridge", (0.08, 0, 0.16), (0.02, 0.05, 0.015), DARK, H, bevel=0)
    for sd in (-1, 1): box(f"bogi_arm{sd}", (0.0, 0.14 * sd, 0.15), (0.16, 0.012, 0.012), DARK, H, rot=(0, 0.2, 0), bevel=0)
    ell("bogi_upbeak", (0.2, 0, -0.03), (0.09, 0.055, 0.075), BEAK, H, rot=(0, 0.5, 0))
    ell("bogi_hook", (0.26, 0, -0.09), (0.035, 0.035, 0.05), BEAK, H)
    JAW = empty("bogi_jaw", (0.15, 0, -0.07), H)
    ell("bogi_lowbeak", (0.05, 0, -0.02), (0.06, 0.045, 0.035), BEAK, JAW)
    ell("bogi_tongue", (0.03, 0, -0.005), (0.04, 0.03, 0.015), mat("btongue", (0.75, 0.25, 0.3), 0.5), JAW)
    for k, (dy, rz) in enumerate(((-0.03, -0.3), (0.0, 0.0), (0.03, 0.3))):
        bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.035, radius2=0.0, depth=0.16, location=(0, 0, 0))
        c = bpy.context.object; c.data.materials.append(TEAL); c.parent = H; c.location = (-0.06, dy, 0.2); c.rotation_euler = (rz, -0.6, 0)
    W = {}
    for sd, key in ((1, "L"), (-1, "R")):
        P = empty(f"bogi_wing{key}", (-0.02, 0.19 * sd, 0.25), B)
        ell(f"bogi_w{key}", (-0.02, 0.03 * sd, -0.15), (0.1, 0.06, 0.2), TEAL2, P)
        ell(f"bogi_wy{key}", (-0.05, 0.04 * sd, -0.3), (0.07, 0.04, 0.1), YEL, P)
        ell(f"bogi_wo{key}", (-0.07, 0.04 * sd, -0.38), (0.05, 0.035, 0.08), ORG, P)
        W[key] = P
    for k, (m, dy) in enumerate(((TEAL2, -0.04), (ORG, 0.0), (YEL, 0.04))):
        box(f"bogi_tail{k}", (-0.25, dy, -0.12), (0.4, 0.05, 0.02), m, B, rot=(0, 0.9, 0.15 * (k - 1)), bevel=0.01)
    for sd in (-1, 1):
        ell(f"bogi_foot{sd}", (0.04, 0.08 * sd, 0.02), (0.07, 0.04, 0.025), mat("bfoot", (0.55, 0.45, 0.4), 0.6), R)
        cyl(f"bogi_leg{sd}", (0.02, 0.08 * sd, 0.07), 0.03, 0.1, mat("bfoot", (0.55, 0.45, 0.4), 0.6), R, verts=8)
    return dict(root=R, body=B, head=H, jaw=JAW, wings=W)


# ================================================================== scene
landscape(seed=4)
set_sun(35, -140, energy=3.6, col=(1.0, 0.9, 0.78), sky_strength=0.14)
bpy.context.scene.view_settings.exposure = -0.4
box("stage", (0, 0, 0.05), (5, 5, 0.1), mat("stagem", (0.12, 0.14, 0.3), 0.6), bevel=0.05)
torus("stage_ring", (0, 0, 0.11), 2.0, 0.05, mat("ringo", (0.95, 0.45, 0.1), 0.5))
torus("stage_ring2", (0, 0, 0.11), 1.6, 0.04, mat("ringt", (0.0, 0.55, 0.58), 0.5))
QM = text3d("qmark", "?", (-3.5, 1.4, 3.2), 4.0, mat("qgold", (1.0, 0.75, 0.1), 0.3), rot=(math.pi / 2, 0, math.pi / 2 - 0.25), extrude=0.35)
for i, (x, y) in enumerate(((-6, -4), (-7, 4), (-4, 6), (-9, -1), (-5, -7), (3, -8), (4, 8))):
    inst("olive", olive_tpl, f"near_ol{i}", (x, y, 0), random.uniform(1.0, 1.4), random.uniform(0, 6))
for i, (x, y) in enumerate(((-12, -6), (-13, 3), (-10, 9), (-14, -10))):
    linked(f"near_cy{i}", TREE_C, (x, y, 0), 0.9, i)
F = bog(); F["root"].location = (0, 0.42, 0.1)
P = bogi((0.05, -0.62, 0.1)); P["root"].rotation_euler = (0, 0, 0.25)
area("key", (6, -3, 6), (0, 0, 1.2), 220, 4, (1, 0.95, 0.88))
area("rim", (-4, 3, 4), (0, 0, 1.2), 150, 3, (0.4, 0.8, 1.0))
for o in bpy.data.objects:
    if o.type == "LIGHT" and o.data.type != "SUN": o.visible_camera = False; o.visible_glossy = False
ENV = TL["env"]


def frame_fn(fi, t):
    eb = ENV["BOG"][min(fi, len(ENV["BOG"]) - 1)]; ep = ENV["BOGI"][min(fi, len(ENV["BOGI"]) - 1)]
    pose_stand(F)
    mouth_open(F, eb)
    F["body"].location.z = 0.92 + 0.008 * math.sin(t * 2.2)
    shR, elR, _ = F["arms"]["R"]; shL, elL, _ = F["arms"]["L"]
    if t < 2.4:      # points at the viewer
        shR.rotation_euler = (0, -1.5, 0.1); elR.rotation_euler = (0, -0.15, 0)
        shL.rotation_euler = (0.12, 0.0, 0); elL.rotation_euler = (0, -0.4, 0)
    elif 2.4 <= t < 4.6:   # turns to look at BOGI
        F["head"].rotation_euler = (0, 0.05, -0.55)
        shL.rotation_euler = (0.12, 0, 0)
    elif 4.6 <= t < 9.2:   # explains with both hands
        g = math.sin(t * 4)
        shR.rotation_euler = (-0.3, -0.7 + 0.15 * g, 0); elR.rotation_euler = (0, -1.0, 0)
        shL.rotation_euler = (0.3, -0.7 - 0.15 * g, 0); elL.rotation_euler = (0, -1.0, 0)
        F["head"].rotation_euler = (0, 0, 0.1 * math.sin(t * 1.5))
    else:                  # laughs, looks at BOGI
        F["head"].rotation_euler = (0, -0.1, -0.5); F["body"].rotation_euler = (0, -0.05 * abs(math.sin(t * 9)), 0)
    # BOGI
    P["body"].location.z = 0.2 + 0.02 * abs(math.sin(t * 3.0))
    P["jaw"].rotation_euler = (0, 0.55 * ep, 0)
    P["head"].rotation_euler = (0.12 * math.sin(t * 2.5), 0, (0.4 if (t < 2.3 or 4.6 < t < 9.2) else 0.0) + 0.1 * math.sin(t * 1.7))
    wl, wr = P["wings"]["L"], P["wings"]["R"]
    if 2.4 <= t < 4.6 or 9.3 <= t:   # thumbs up / flap when it talks
        wr.rotation_euler = (-1.9 - 0.25 * math.sin(t * 12), -0.6, 0)
        wl.rotation_euler = (0.15, 0, 0)
    else:
        wl.rotation_euler = (0.1 + 0.05 * math.sin(t * 3), 0, 0); wr.rotation_euler = (-0.1 - 0.05 * math.sin(t * 3), 0, 0)
    if t < 1.2: P["body"].location.z += 0.25 * max(0, math.sin(t / 1.2 * math.pi))   # hop in
    QM.rotation_euler = (math.pi / 2, 0, math.pi / 2 - 0.25 + 0.15 * math.sin(t * 1.2))
    # camera
    k = ease(t / DUR)
    if t < 2.4:
        look(cam, vlerp((4.6, -0.4, 1.6), (3.9, -0.3, 1.55), ease(t / 2.4)), (0, 0.05, 1.25), lens=32)
    elif t < 4.6:
        kk = ease((t - 2.4) / 1.0)
        look(cam, vlerp((3.9, -0.3, 1.55), (3.0, -1.6, 1.15), kk), vlerp((0, 0.05, 1.25), (0.05, -0.62, 0.85), kk), lens=lerp(32, 36, kk))
    elif t < 9.2:
        kk = ease((t - 4.6) / 1.2)
        look(cam, vlerp((3.0, -1.6, 1.15), (4.4, 0.6, 1.5), kk), vlerp((0.05, -0.62, 0.85), (0, 0.1, 1.15), kk), lens=lerp(36, 30, kk))
    else:
        kk = ease((t - 9.2) / 1.5)
        look(cam, vlerp((4.4, 0.6, 1.5), (5.2, -0.2, 1.7), kk), vlerp((0, 0.1, 1.15), (-0.4, -0.1, 1.4), kk), lens=lerp(30, 24, kk))


cam.data.clip_end = 5000
od = os.path.join(OUT, "s1"); os.makedirs(od, exist_ok=True)
nfr = int(DUR * FPS)
frames = range(nfr) if not PREVIEW else [10, 70, 130, 200]
T0 = time.time()
for fi in frames:
    path = os.path.join(od, f"{fi + 1:04d}.jpg")
    if os.path.exists(path) and not PREVIEW: continue
    frame_fn(fi, fi / FPS)
    bpy.context.view_layer.update()
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
print(f"SHOT done {len(frames)} frames in {time.time() - T0:.0f}s")
