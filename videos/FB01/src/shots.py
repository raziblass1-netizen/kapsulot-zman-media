"""Render one shot of the 3D "Pickles finds the World Cup 1966" Short.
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


cam.data.dof.aperture_fstop = 5.0
INST = {}
def inst(key, builder, name, loc, s=1.0, rz=0.0):
    if key not in INST:
        o = builder(); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); o.location = (0, 0, -700); INST[key] = o
    return linked(name, INST[key], loc, s, rz)

GOLD = mat("trgold", (1.0, 0.70, 0.18), 0.22, metal=0.9)
LAPIS = mat("lapis", (0.06, 0.12, 0.45), 0.3)
BRICK = mat("brickh", (0.55, 0.28, 0.2), 0.85)
HEDGE = mat("hedge", (0.12, 0.28, 0.1), 0.9)
LAWN = mat("lawn", (0.22, 0.38, 0.14), 0.95)
ROAD = mat("road", (0.2, 0.2, 0.22), 0.8)
NEWS = mat("news", (0.85, 0.83, 0.76), 0.8)


def trophy(name, loc, s=1.0, parent=None):
    """Jules Rimet style trophy: lapis base, golden winged figure holding a cup."""
    R = empty(name, loc, parent); R.scale = (s, s, s)
    cyl(name + "_b1", (0, 0, 0.06), 0.16, 0.12, LAPIS, R, verts=8)
    cyl(name + "_b2", (0, 0, 0.15), 0.12, 0.06, GOLD, R, verts=8)
    ell(name + "_body", (0, 0, 0.32), (0.07, 0.06, 0.18), GOLD, R)
    for sd in (-1, 1):
        ell(name + f"_wing{sd}", (-0.03, 0.08 * sd, 0.42), (0.03, 0.1, 0.16), GOLD, R, rot=(0.5 * sd, 0, 0))
        ell(name + f"_arm{sd}", (0, 0.05 * sd, 0.5), (0.02, 0.02, 0.08), GOLD, R, rot=(-0.3 * sd, 0, 0))
    ell(name + "_head", (0.02, 0, 0.52), (0.035, 0.035, 0.04), GOLD, R)
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.05, radius2=0.12, depth=0.1, location=(0, 0, 0)); c = bpy.context.object
    c.data.materials.append(GOLD); c.parent = R; c.location = (0, 0, 0.62)
    return R


def dog(name, loc):
    """Black-and-white collie, faces +X. Returns dict of parts."""
    R = empty(name, loc); R.scale = (1.5, 1.5, 1.5)
    BK = mat("dogblack", (0.04, 0.04, 0.045), 0.6); WH = mat("dogwhite", (0.92, 0.9, 0.86), 0.7)
    B = empty(name + "_body", (0, 0, 0.42), R)
    ell(name + "_torso", (0, 0, 0), (0.36, 0.15, 0.15), BK, B)
    ell(name + "_chest", (0.24, 0, -0.03), (0.13, 0.12, 0.14), WH, B)
    H = empty(name + "_head", (0.36, 0, 0.14), B)
    ell(name + "_skull", (0, 0, 0), (0.12, 0.1, 0.1), BK, H)
    ell(name + "_blaze", (0.06, 0, 0.03), (0.07, 0.03, 0.07), WH, H)
    ell(name + "_snout", (0.13, 0, -0.03), (0.09, 0.055, 0.05), WH, H)
    ell(name + "_nose", (0.215, 0, -0.01), (0.025, 0.025, 0.02), BK, H)
    for sd in (-1, 1):
        ell(name + f"_ear{sd}", (-0.03, 0.065 * sd, 0.1), (0.035, 0.03, 0.07), BK, H, rot=(0.3 * sd, 0.2, 0))
        ell(name + f"_eye{sd}", (0.08, 0.05 * sd, 0.03), (0.018, 0.018, 0.02), mat("eye_black", (0.02, 0.02, 0.03), 0.15), H)
    J = empty(name + "_jaw", (0.1, 0, -0.07), H)
    ell(name + "_jawm", (0.05, 0, 0), (0.06, 0.04, 0.02), WH, J)
    legs = []
    for x in (0.22, -0.22):
        for sd in (-1, 1):
            P = empty(name + f"_leg{x}{sd}", (x, 0.08 * sd, -0.06), B)
            ell(name + f"_legm{x}{sd}", (0, 0, -0.16), (0.04, 0.04, 0.16), BK, P)
            ell(name + f"_paw{x}{sd}", (0.02, 0, -0.32), (0.05, 0.04, 0.03), WH, P)
            legs.append((P, 0 if (x > 0) == (sd > 0) else math.pi))
    T = empty(name + "_tailp", (-0.34, 0, 0.05), B)
    ell(name + "_tail", (-0.12, 0, -0.04), (0.14, 0.04, 0.04), BK, T, rot=(0, 0.5, 0))
    ell(name + "_tailtip", (-0.24, 0, -0.1), (0.05, 0.035, 0.035), WH, T)
    return dict(root=R, body=B, head=H, jaw=J, legs=legs, tail=T)


def dog_walk(d, t, speed=1.0, sniff=0.0):
    for P, ph in d["legs"]: P.rotation_euler = (0, 0.5 * speed * math.sin(t * 9 + ph), 0)
    d["body"].location.z = 0.42 + 0.02 * speed * abs(math.sin(t * 9))
    d["tail"].rotation_euler = (0.5 * math.sin(t * 12), 0, 0)
    d["head"].rotation_euler = (0, sniff * 0.6, 0.15 * math.sin(t * 2))


def house_tpl(wall, roofc, w=6.0, d=5.0, h=5.0):
    Z = 0.0; ps = []
    wm = mat("hw%.2f%.2f" % wall[:2], wall, 0.85)
    ps.append(box("hb", (0, 0, h / 2), (w, d, h), wm, bevel=0))
    rm = mat("hroof%.2f" % roofc[0], roofc, 0.8)
    for sd in (-1, 1): ps.append(box("hr", (0, 0.42 * d * sd, h + 0.8), (w + 0.4, 0.62 * d, 0.15), rm, rot=(0.6 * sd, 0, 0), bevel=0))
    ps.append(box("hg", (0, 0, h + 0.4), (w - 0.05, 0.6 * d, 0.8), wm, bevel=0))
    for x in (-w * 0.28, w * 0.28):
        for z in (h * 0.3, h * 0.72):
            ps.append(box("hw", (x, -d / 2 - 0.02, z), (1.0, 0.06, 1.0), mat("hwin", (0.75, 0.85, 0.95), 0.15), bevel=0))
            ps.append(box("hwf", (x, -d / 2 - 0.01, z), (1.15, 0.04, 1.15), mat("hframe", (0.95, 0.95, 0.92), 0.6), bevel=0))
    ps.append(box("hdoor", (0, -d / 2 - 0.02, 1.0), (0.9, 0.06, 2.0), mat("hdoor", (0.1, 0.25, 0.15), 0.5), bevel=0))
    ps.append(cyl("hch", (w * 0.3, 0.5, h + 1.6), 0.25, 1.2, BRICK, verts=8))
    return joined(ps, "housetpl")


def suburb(seed=2):
    """A London suburb: street along X at y=0, houses with hedges both sides, trees, hills behind."""
    tree_templates()
    r = random.Random(seed)
    box("ground", (0, 0, -0.5), (3000, 3000, 1.0), LAWN, bevel=0)
    box("street", (0, 0, 0.01), (600, 7, 0.04), ROAD, bevel=0)
    for sd in (-1, 1): box(f"pave{sd}", (0, 4.2 * sd, 0.08), (600, 1.5, 0.16), mat("pave", (0.6, 0.6, 0.58), 0.85), bevel=0)
    walls = [(0.58, 0.3, 0.22), (0.85, 0.82, 0.74), (0.62, 0.36, 0.26), (0.9, 0.88, 0.8)]
    roofs = [(0.25, 0.25, 0.28), (0.45, 0.2, 0.15)]
    for sd in (-1, 1):
        x = -150
        while x < 150:
            k = r.randrange(4); rr = r.randrange(2)
            inst(("h", k, rr), lambda k=k, rr=rr: house_tpl(walls[k], roofs[rr]), f"h{sd}{x:.0f}", (x, 14 * sd, 0), 1.0, 0 if sd > 0 else math.pi)
            box(f"hedge{sd}{x:.0f}", (x, 5.6 * sd, 0.6), (7.6, 0.8, 1.2), HEDGE, bevel=0.15)
            if r.random() < 0.5: linked(f"st{sd}{x:.0f}", TREE_R, (x + 4, 9 * sd, 0), r.uniform(0.9, 1.3), r.uniform(0, 6))
            x += 8.5
    hm = mat("hillg", (0.24, 0.34, 0.15), 0.95)
    for i in range(10):
        a = math.radians(-80 + i * 18); D = 220
        hill(f"hill{i}", (math.sin(a) * D, math.cos(a) * D, -8), (60, 40, 30), hm, trees=60, seed=40 + i, tmin=2.0, tmax=3.2)
        hill(f"hillb{i}", (math.sin(a) * D, -math.cos(a) * D, -8), (60, 40, 30), hm, trees=60, seed=60 + i, tmin=2.0, tmax=3.2)
    for i in range(40):  # far rows of roofs between street and hills
        x = r.uniform(-200, 200); y = r.choice((-1, 1)) * r.uniform(40, 120)
        k = r.randrange(4); rr = r.randrange(2)
        inst(("h", k, rr), lambda k=k, rr=rr: house_tpl(walls[k], roofs[rr]), f"fh{i}", (x, y, 0), 1.0, 0 if y > 0 else math.pi)
    for i in range(20):
        linked(f"ft{i}", TREE_R, (r.uniform(-200, 200), r.choice((-1, 1)) * r.uniform(25, 120), 0), r.uniform(1.5, 2.5), r.uniform(0, 6))


DUR_ALL = DUR
if SHOT in (1, 4, 5):
    suburb()
    set_sun(28, -140, energy=3.0, col=(1.0, 0.93, 0.85), sky_strength=0.12)
    D = dog("pickles", (0, 3.2, 0.16))
    if SHOT in (1, 5):
        PK = empty("pkg", (6, 4.85, 0.32))
        box("pkg_paper", (0, 0, 0), (0.5, 0.35, 0.28), NEWS, PK, bevel=0.05)
        for k in range(4): box(f"pkg_line{k}", (0, -0.18, 0.08 - k * 0.05), (0.4, 0.005, 0.015), mat("ink", (0.08, 0.08, 0.12), 0.5), PK, bevel=0)
        box("pkg_string", (0, 0, 0), (0.52, 0.02, 0.3), mat("string", (0.6, 0.45, 0.3), 0.8), PK, bevel=0)
        TR = trophy("trophy", (6, 4.85, 0.2), 0.9)
    if SHOT == 4:
        MAN = figure("corbett", shirt=(0.3, 0.32, 0.36), shorts=(0.2, 0.2, 0.22), height=0.9, long_sleeves=True, long_pants=True, moustache=False, socks=(0.2, 0.2, 0.22))
if SHOT == 2:
    set_sun(30, -140, energy=2.0, col=(1.0, 0.93, 0.85), sky_strength=0.12)
    tree_templates()
    suburb(seed=5)
    HX, HY = 0.0, -40.0
    H = empty("hall", (HX, HY, 0))
    wm = mat("hallw", (0.86, 0.82, 0.72), 0.85)
    box("hfloor", (0, 0, 0.05), (16, 12, 0.1), mat("hfl", (0.45, 0.3, 0.18), 0.6), H, bevel=0)
    for sd in (-1, 1): box(f"hside{sd}", (8 * sd, 0, 3.5), (0.3, 12, 7), wm, H, bevel=0)
    box("hback", (0, -6, 3.5), (16, 0.3, 7), wm, H, bevel=0)
    box("hceil", (0, 0, 7), (16, 12, 0.2), wm, H, bevel=0)
    for k, x in enumerate((-5, 5)):   # tall windows in the front wall, open to the street and the hills
        box(f"hfront{k}", (x, 6, 3.5), (5.6, 0.3, 7), wm, H, bevel=0)
    box("hfrontc", (0, 6, 0.6), (4.4, 0.3, 1.2), wm, H, bevel=0); box("hfrontt", (0, 6, 6.2), (4.4, 0.3, 1.6), wm, H, bevel=0)
    box("hmull", (0, 6, 3.4), (0.12, 0.2, 4.0), WOOD, H, bevel=0)
    for i in range(6):   # stamp frames on the walls
        box(f"stamp{i}", (-7.8, -4 + i * 1.6, 3), (0.05, 1.2, 0.9), mat("sframe%d" % (i % 3), [(0.8, 0.2, 0.2), (0.2, 0.4, 0.8), (0.9, 0.75, 0.2)][i % 3], 0.6), H, bevel=0)
    box("case_base", (0, -1, 0.6), (1.6, 1.6, 1.2), WOOD, H, bevel=0.04)
    gm = bpy.data.materials.new("caseglass"); gm.use_nodes = True
    gb = gm.node_tree.nodes.get("Principled BSDF"); gb.inputs["Roughness"].default_value = 0.02
    for nm in ("Transmission Weight", "Transmission"):
        if nm in gb.inputs: gb.inputs[nm].default_value = 1.0
    gb.inputs["Base Color"].default_value = (0.95, 0.98, 1.0, 1)
    CASE = box("case_glass", (0, -1, 1.85), (1.4, 1.4, 1.3), gm, H, bevel=0.02)
    TR = trophy("trophy", (HX, HY - 1, 1.25), 1.4)
    area("hall_l", (HX, HY + 2, 6.5), (HX, HY - 1, 1.5), 500, 4, (1, 0.95, 0.85))
    for i in range(5):
        f = figure(f"visitor{i}", shirt=[(0.4, 0.2, 0.2), (0.2, 0.3, 0.45), (0.5, 0.45, 0.3)][i % 3], height=0.9, long_sleeves=True, long_pants=True)
        f["root"].location = (HX - 5 + i * 2.5, HY + 2.5 + (i % 2), 0.1); f["root"].rotation_euler = (0, 0, -math.pi / 2 + 0.3 * (i - 2))
if SHOT == 3:
    suburb(seed=8)
    set_sun(8, -100, energy=1.8, col=(1.0, 0.75, 0.55), sky_strength=0.1)
    CARS = []
    for i in range(3):
        c = empty(f"police{i}")
        pm = mat("polcar", (0.05, 0.07, 0.15), 0.3, spec=0.8)
        box(f"pc_body{i}", (0, 0, 0.6), (4.2, 1.7, 0.7), pm, c, bevel=0.15)
        box(f"pc_cab{i}", (-0.2, 0, 1.2), (2.2, 1.5, 0.6), pm, c, bevel=0.12)
        box(f"pc_win{i}", (-0.2, 0, 1.22), (2.25, 1.52, 0.38), mat("pcwin", (0.6, 0.7, 0.8), 0.1), c, bevel=0.05)
        box(f"pc_sign{i}", (-0.2, 0, 1.6), (0.5, 0.5, 0.18), mat("pcsign", (0.95, 0.95, 0.95), 0.5), c, bevel=0.03)
        for x in (-1.3, 1.3):
            for y in (-0.85, 0.85): cyl(f"pc_wh{i}{x}{y}", (x, y, 0.33), 0.33, 0.25, mat("tire", (0.03, 0.03, 0.03), 0.8), c, rot=(math.pi / 2, 0, 0), verts=16)
        lamp = ell(f"blue{i}", (0, 0, 1.75), (0.15, 0.15, 0.15), glow("bluel", (0.1, 0.3, 1.0), 20), c)
        CARS.append((c, lamp))
    BOBBIES = []
    for i in range(4):
        f = figure(f"bobby{i}", shirt=(0.06, 0.08, 0.16), shorts=(0.06, 0.08, 0.16), height=0.95, long_sleeves=True, long_pants=True, socks=(0.06, 0.08, 0.16))
        cyl(f"helmet{i}", (0, 0, 0.2 * 0.95), 0.17, 0.3, mat("helm", (0.04, 0.05, 0.1), 0.4), f["head"])
        f["root"].location = (-8 + i * 4, 4.5 if i % 2 else -4.5, 0.16); BOBBIES.append(f)
if SHOT == 6:
    tree_templates()
    box("pitch", (0, 0, -0.05), (3000, 3000, 0.1), mat("grass2", (0.18, 0.42, 0.14), 0.9), bevel=0)
    for k in range(12): box(f"stripe{k}", (-55 + k * 10, 0, 0.002), (5, 70, 0.01), mat("grass3", (0.22, 0.48, 0.17), 0.9), bevel=0)
    stand = mat("stand", (0.75, 0.75, 0.78), 0.7)
    cm = city_mat("crowd", (0.3, 0.3, 0.35), lit=(0.85, 0.15, 0.15), scale=6.0, bias=0.2, emit=0.4)
    for sd in (-1, 1):
        box(f"standl{sd}", (0, 48 * sd, 6), (120, 14, 12), cm, rot=(0.6 * sd, 0, 0), bevel=0)
        box(f"stande{sd}", (68 * sd, 0, 6), (14, 90, 12), cm, rot=(0, -0.6 * sd, 0), bevel=0)
        box(f"roof{sd}", (0, 56 * sd, 13.5), (124, 10, 0.6), stand, bevel=0)
    for i in range(8):
        a = math.radians(i * 45); hill(f"shill{i}", (math.sin(a) * 260, math.cos(a) * 260, -10), (90, 60, 45), mat("hillg", (0.24, 0.34, 0.15), 0.95), trees=60, seed=70 + i, tmin=2.5, tmax=4.0)
    box("podium", (0, 0, 0.5), (3, 3, 1.0), mat("podium", (0.9, 0.9, 0.92), 0.5), bevel=0.08)
    D = dog("pickles", (-0.3, 0.3, 1.0))
    TR = trophy("trophy", (0.45, -0.7, 1.0), 1.3)
    set_sun(35, -140, energy=3.4, col=(1.0, 0.93, 0.85), sky_strength=0.14)
    CONF = []
    rc = random.Random(4)
    cms = [glow("c1", (1, 0.2, 0.2), 2), glow("c2", (1, 1, 1), 2), glow("c3", (0.1, 0.2, 0.9), 2)]
    for i in range(120):
        o = inst(("conf", i % 3), lambda m=cms[i % 3]: box("ctpl", (0, 0, 0), (0.08, 0.05, 0.005), m, bevel=0), f"conf{i}", (0, 0, -500))
        CONF.append((o, rc.uniform(-4, 4), rc.uniform(-4, 4), rc.uniform(0, 6), rc.uniform(0.6, 1.4)))

for o in bpy.data.objects:
    if o.type == "LIGHT" and o.data.type != "SUN": o.visible_camera = False; o.visible_glossy = False


def shot1(t, D_):
    k = ease(t / D_)
    D["root"].location = (lerp(0.5, 4.6, k), 3.6, 0.16); dog_walk(D, t, 1.2)
    TR.scale = (0.9 * pop((t - 1.2) / 0.6),) * 3; TR.location = (6, 4.85, lerp(0.2, 0.8, ease((t - 1.2) / 1.0)))
    TR.rotation_euler = (0, 0, t * 1.5)
    PK.hide_render = t > 1.3
    look(cam, vlerp((9.5, 0.2, 1.1), (8.6, 1.2, 1.0), k), vlerp((3, 3.8, 0.9), (5.8, 4.6, 1.0), k), lens=24)


def shot2(t, D_):
    k = ease(t / D_)
    gone = t > 6.2
    TR.hide_render = gone
    look(cam, vlerp((HX + 3.0, HY - 5.2, 2.6), (HX + 1.2, HY - 3.6, 2.1), k), (HX - 0.2, HY + 1.0, 1.9), lens=lerp(22, 28, k))


def shot3(t, D_):
    for i, (c, lamp) in enumerate(CARS):
        sgn = 1 if i % 2 == 0 else -1
        c.location.x = -30 + i * 12 + sgn * t * 6
        lamp.hide_render = int(t * 4 + i) % 2 == 0
    for i, f in enumerate(BOBBIES):
        pose_stand(f); f["head"].rotation_euler = (0, 0, 0.8 * math.sin(t * 1.5 + i))
    k = ease(t / D_)
    look(cam, vlerp((-20, -2.4, 3.2), (-8, -2.4, 3.0), k), (12, 0.5, 1.4), lens=24)


def shot4(t, D_):
    k = ease(t / D_)
    x = lerp(-10, -2, k)
    MAN["root"].location = (x, 4.4, 0.16); pose_run(MAN, t * 6, amp=0.35, speed_lean=0.05, bob=0.03)
    D["root"].location = (x + 1.4, 3.4, 0.16); dog_walk(D, t, 1.0)
    look(cam, vlerp((x + 6, -3, 2.0), (x + 5, -2, 1.8), k), (x + 0.5, 4, 0.9), lens=28)


def shot5(t, D_):
    sn = ease((t - 0.5) / 1.5)
    D["root"].location = (lerp(3.2, 4.6, ease(t / 2.5)), lerp(3.4, 4.1, ease(t / 2.5)), 0.16)
    D["root"].rotation_euler = (0, 0, lerp(0, 0.9, ease(t / 2.5)))
    dog_walk(D, t, 0.3 if t < 2.5 else 0.0, sniff=sn)
    open_k = ease((t - 3.6) / 1.2)
    PK.scale = (1, 1, max(0.05, 1 - open_k)); PK.location = (6, 4.85, 0.32 - 0.1 * open_k)
    TR.scale = (0.9 * pop((t - 4.0) / 0.8),) * 3; TR.location = (6, 4.85, 0.2 + 0.4 * ease((t - 4.3) / 1.0))
    TR.rotation_euler = (0, 0, t * 0.8)
    look(cam, vlerp((9.0, 1.2, 1.3), (7.8, 2.4, 1.0), ease(t / D_)), vlerp((4.6, 4.2, 0.6), (6, 4.85, 0.7), ease(t / 4)), lens=lerp(26, 32, ease(t / D_)))


def shot6(t, D_):
    k = ease(t / D_)
    dog_walk(D, t, 0.0); D["head"].rotation_euler = (0, -0.3, 0.4 * math.sin(t * 2)); D["jaw"].rotation_euler = (0, 0.3 + 0.2 * math.sin(t * 8), 0)
    D["tail"].rotation_euler = (0.7 * math.sin(t * 14), 0, 0)
    TR.rotation_euler = (0, 0, t * 0.6)
    for o, x, y, ph, sp in CONF:
        z = 9 - ((t * sp * 2 + ph) % 9)
        o.location = (x + 0.3 * math.sin(t * 2 + ph), y, z); o.rotation_euler = (t * 3 + ph, t * 2, ph)
    look(cam, vlerp((3.6, -3.2, 2.0), (6.5, -7, 3.6), k), (0, 0, lerp(1.6, 2.2, k)), lens=lerp(30, 26, k))


FN = {1: shot1, 2: shot2, 3: shot3, 4: shot4, 5: shot5, 6: shot6}[SHOT]
cam.data.clip_end = 5000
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
