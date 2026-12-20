"""Render one shot of the 3D "Boats of Cherbourg 1969" Short (toy-diorama look, Cycles).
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



# ================================================================== Cherbourg 1969 world
HULLM = mat("hullgrey", (0.50, 0.54, 0.57), 0.45)
HULL2 = mat("hullgrey2", (0.62, 0.65, 0.68), 0.5)
DECKM = mat("deck", (0.32, 0.33, 0.33), 0.7)
REDHULL = mat("redhull", (0.42, 0.08, 0.06), 0.6)
STONE = mat("stone", (0.52, 0.50, 0.46), 0.9)
SLATE = mat("slate", (0.17, 0.19, 0.23), 0.6)
NAVR = glow("navr", (1.0, 0.1, 0.05), 10); NAVG = glow("navg", (0.1, 1.0, 0.3), 10); NAVW = glow("navw", (1.0, 0.95, 0.85), 14)
XMAS = [glow("xr", (1, 0.1, 0.05), 9), glow("xg", (0.1, 1, 0.2), 9), glow("xy", (1, 0.75, 0.1), 9), glow("xb", (0.2, 0.4, 1), 9)]
WAKEM = mat("wake", (0.92, 0.95, 0.97), 0.6)
FLAGB = mat("frblue", (0.0, 0.14, 0.58), 0.6); FLAGW = mat("frwhite", (0.95, 0.95, 0.95), 0.6); FLAGR = mat("frred", (0.85, 0.08, 0.12), 0.6)


def img_mat(name, path):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = N.get("Principled BSDF"); b.inputs["Roughness"].default_value = 0.6
    tx = N.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(path)
    L.new(tx.outputs["Color"], b.inputs["Base Color"])
    return m


ILFLAG = None
def flag(name, loc, parent, kind="il", s=1.0):
    """Flag hanging from a pole top at loc, flying toward -Y. Returns the flag pivot."""
    global ILFLAG
    P = empty(name, loc, parent)
    if kind == "il":
        if ILFLAG is None: ILFLAG = img_mat("ilflag", "/home/claude/isr01/flag_il.png")
        bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); o = bpy.context.object; o.name = name + "_cloth"
        o.data.materials.append(ILFLAG); o.parent = P
        o.scale = (0.9 * s, 0.62 * s, 1); o.rotation_euler = (math.pi / 2, 0, math.pi / 2); o.location = (0, -0.45 * s, -0.31 * s)
    else:
        for k, m in enumerate((FLAGB, FLAGW, FLAGR)):
            box(f"{name}_{k}", (0, -0.15 * s - k * 0.3 * s, -0.3 * s), (0.02, 0.3 * s, 0.6 * s), m, P, bevel=0)
    return P


RADARS = []; FLAGS = []; NIGHTB = False
def boat(name, loc, rz=0.0, il=False):
    R = empty(name, loc); R.rotation_euler = (0, 0, rz)
    box(name + "_hull", (0, -0.5, 0.3), (1.6, 7.0, 1.0), HULLM, R, bevel=0.18)
    ell(name + "_bow", (0, 3.0, 0.38), (0.8, 2.3, 0.52), HULLM, R, seg=20)
    box(name + "_wl", (0, -0.2, -0.12), (1.66, 7.6, 0.14), REDHULL, R, bevel=0.05)
    box(name + "_deck", (0, 0.0, 0.83), (1.45, 7.4, 0.07), DECKM, R, bevel=0.02)
    box(name + "_sup", (0, 0.2, 1.25), (1.05, 2.6, 0.8), HULL2, R, bevel=0.1)
    box(name + "_bridge", (0, 1.0, 1.85), (0.9, 1.0, 0.45), HULL2, R, bevel=0.06)
    box(name + "_bwin", (0, 1.51, 1.9), (0.8, 0.05, 0.16), DARKWIN, R, bevel=0)
    for sd in (-1, 1):
        box(name + f"_swin{sd}", (0.53 * sd, 0.3, 1.3), (0.03, 1.6, 0.12), DARKWIN, R, bevel=0)
    cyl(name + "_mast", (0, 0.4, 2.7), 0.05, 1.8, IRON, R, verts=8)
    box(name + "_yard", (0, 0.4, 3.2), (0.9, 0.06, 0.06), IRON, R, bevel=0)
    rad = empty(name + "_radp", (0, 0.4, 3.65), R)
    box(name + "_rad", (0, 0, 0), (0.7, 0.12, 0.1), mat("radar", (0.85, 0.85, 0.82), 0.5), rad, bevel=0.02)
    RADARS.append(rad)
    ell(name + "_top", (0, 0.4, 3.85), (0.07,) * 3, NAVW, R, seg=8)
    for k, y in ((0, 2.55), (1, -3.0)):
        cyl(name + f"_gun{k}", (0, y, 1.0), 0.32, 0.28, HULL2, R)
        cyl(name + f"_bar{k}", (0, y + (0.45 if k == 0 else -0.45), 1.05), 0.05, 0.8, IRON, R, rot=(math.pi / 2, 0, 0), verts=8)
    ell(name + "_navr", (-0.56, 1.4, 1.55), (0.06,) * 3, NAVR, R, seg=8)
    ell(name + "_navg", (0.56, 1.4, 1.55), (0.06,) * 3, NAVG, R, seg=8)
    for sd in (-1, 1):
        for y in (-2.2, -1.5):
            cyl(name + f"_rail{sd}{y}", (0.7 * sd, y, 1.05), 0.02, 0.4, IRON, R, verts=6)
    cyl(name + "_pole", (0, -3.85, 1.45), 0.025, 1.2, IRON, R, verts=6)
    if il: FLAGS.append(flag(name + "_flag", (0, -3.85, 2.05), R, "il", 0.9))
    if NIGHTB:
        L = point(name + "_glow", (0, 0, 4.5), 25, (0.8, 0.85, 1.0), 1.0); L.parent = R; L.location = (1.5, 1.0, 4.0)
    wake = ell(name + "_wake", (0, -6.0, 0.02), (0.7, 4.0, 0.02), WAKEM, R, seg=16)
    wake.hide_render = True
    return R, wake


HTPL = {}
def house2(name, loc, rot=0.0, wall=(0.6, 0.57, 0.52), night=False, r=None, w=4.0, d=3.0, h=3.0):
    """Linked copy of a cached house template (fast). Size is bucketed."""
    wb = round(w * 2) / 2; db = round(d * 2) / 2; hb = round(h * 2) / 2
    var = (r.randrange(3) if (night and r is not None) else 0)
    key = (wb, db, hb, wall, night, var)
    if key not in HTPL:
        rr = random.Random(hash(key) & 0xffff)
        Z = 0.0; parts = []
        wm = mat("hw%.2f%.2f" % (wall[0], wall[2]), wall, 0.88)
        parts.append(box("ht_w", (0, 0, Z + hb / 2), (wb, db, hb), wm, bevel=0))
        for sd in (-1, 1):
            parts.append(box("ht_r", (0, 0.42 * db * sd, Z + hb + 0.55), (wb + 0.3, 0.62 * db, 0.1), SLATE, rot=(0.72 * sd, 0, 0), bevel=0))
        parts.append(box("ht_g", (0, 0, Z + hb + 0.3), (wb - 0.05, 0.62 * db, 0.6), wm, bevel=0))
        parts.append(cyl("ht_ch", (wb * 0.3, 0.3, Z + hb + 1.0), 0.18, 1.0, STONE, verts=8))
        for x in (-wb * 0.3, wb * 0.3):
            for z in (hb * 0.3, hb * 0.72):
                lit = night and rr.random() < 0.55
                parts.append(box("ht_win", (x, -db / 2 - 0.01, Z + z), (0.55, 0.05, 0.6), LITWIN if lit else DARKWIN, bevel=0))
        T = joined(parts, "htpl%d" % len(HTPL)); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); T.location = (0, 0, -600)
        HTPL[key] = T
    o = linked(name, HTPL[key], (loc[0], loc[1], loc[2]), 1.0, rot)
    return o


INST = {}
def inst(key, builder, name, loc, s=1.0, rz=0.0):
    if key not in INST:
        o = builder(); o.location = (0, 0, -700); INST[key] = o
    return linked(name, INST[key], loc, s, rz)


def stars(n=260, seed=5):
    r = random.Random(seed); m = glow("star", (1, 1, 1), 6)
    for i in range(n):
        az = r.uniform(-75, 75); el = r.uniform(6, 55); D = 1500
        x = D * math.cos(math.radians(el)) * math.sin(math.radians(az)); y = D * math.cos(math.radians(el)) * math.cos(math.radians(az))
        inst("star", lambda: ell("startpl", (0, 0, 0), (1, 1, 1), m, seg=6), f"star{i}", (x, y, D * math.sin(math.radians(el))), r.uniform(0.8, 1.8))


def crane(name, loc, rot=0.0):
    R = empty(name, loc); R.rotation_euler = (0, 0, rot)
    cm = mat("cranem", (0.75, 0.45, 0.12), 0.6)
    for x in (-1.5, 1.5):
        for y in (-1.5, 1.5): box(name + f"_l{x}{y}", (x, y, 6), (0.3, 0.3, 12), cm, R, bevel=0.03)
    box(name + "_top", (0, 0, 12.3), (3.6, 3.6, 0.6), cm, R, bevel=0.05)
    box(name + "_cab", (0, 0.5, 13.3), (2.0, 2.0, 1.4), cm, R, bevel=0.1)
    box(name + "_jib", (0, 7.5, 13.6), (0.6, 15, 0.6), cm, R, bevel=0.05)
    cyl(name + "_hook", (0, 13.5, 10.5), 0.03, 6, IRON, R, verts=6)
    return R


LAMPS = []
def cherbourg(night=False):
    global WMAT
    tree_templates(); WMAT = water_mat()
    bpy.ops.mesh.primitive_plane_add(size=6000, location=(0, 0, 0)); wt = bpy.context.object; wt.name = "water"; wt.data.materials.append(WMAT)
    r = random.Random(11)
    land = mat("land2", (0.34, 0.34, 0.3), 0.95)
    box("land", (0, -100.6, 0.0), (700, 199, 2.4), mat("asph", (0.36, 0.35, 0.33), 0.9), bevel=0)
    box("quaywall", (0, -1.0, 0.0), (700, 0.6, 2.5), STONE, bevel=0.05)
    for x in (-12, -10, -6, -2, 2, 6, 10, 12):
        pass
    for x in (-10, -6, -2, 2, 6, 10):
        box(f"finger{x}", (x, 3.6, 0.95), (0.9, 8.6, 0.25), WOOD, bevel=0.03)
        for y in (1.0, 4.0, 7.5): cyl(f"fpile{x}{y}", (x, y, 0.4), 0.1, 1.4, WOOD, verts=8)
    for i in range(14): cyl(f"bollard{i}", (-26 + i * 4, -1.6, 1.45), 0.18, 0.5, IRON, verts=10)
    for i in range(12):
        x = -30 + i * 5.5
        cyl(f"lamp{i}", (x, -2.4, 2.6), 0.05, 2.8, IRON, verts=6)
        ell(f"lampg{i}", (x, -2.4, 4.05), (0.18,) * 3, LITWIN, seg=8)
        if night and i % 3 == 0: LAMPS.append(point(f"lpt{i}", (x, -2.4, 3.8), 60, (1, 0.75, 0.45), 0.3))
    for i in range(60):  # christmas light strings along the quay
        x = -30 + i * 0.95
        inst(("xl", i % 4), lambda: ell("xltpl", (0, 0, 0), (1, 1, 1), XMAS[i % 4], seg=12), f"xl{i}", (x, -2.4, 3.6 - 0.35 * math.sin((x + 30) / 5.5 * math.pi) ** 2), 0.07)
    # christmas tree in the square
    linked("xtree", TREE_C, (14, -7, 1.2), 1.5, 0.3)
    for i in range(40):
        a = i * 0.9; hh = 1.2 + 1.5 + i * 0.12; rr = max(0.2, 1.5 - i * 0.033)
        inst(("xl", i % 4), lambda: ell("xltpl", (0, 0, 0), (1, 1, 1), XMAS[i % 4], seg=12), f"xt{i}", (14 + math.cos(a) * rr, -7 + math.sin(a) * rr, hh), 0.09)
    ell("xstar", (14, -7, 7.8), (0.25,) * 3, XMAS[2], seg=8)
    crane("crane1", (-21, -5, 1.2), 0.0); crane("crane2", (22, -6, 1.2), 0.25)
    box("hangar", (-34, -14, 5.2), (16, 12, 8), city_mat("hang", (0.6, 0.6, 0.58), scale=1.2, bias=0.6 if not night else 0.42), bevel=0.1)
    box("hangar_r", (-34, -14, 9.4), (16.4, 12.4, 0.4), mat("zinc", (0.4, 0.42, 0.44), 0.5, metal=0.4), bevel=0.05)
    # french flags on the quay
    for i, x in enumerate((-16, 18)):
        cyl(f"fpole{i}", (x, -3.5, 4.2), 0.06, 6, IRON, verts=8)
        FLAGS.append(flag(f"frflag{i}", (x, -3.5, 7.0), None, "fr", 1.4))
    # town
    walls = [(0.52, 0.48, 0.42), (0.45, 0.43, 0.4), (0.6, 0.55, 0.46), (0.42, 0.38, 0.35), (0.56, 0.5, 0.4)]
    k = 0
    for row in range(6):
        y = -11 - row * 7.0
        x = -70 + r.uniform(0, 3)
        while x < 70:
            w = r.uniform(3.5, 5.5)
            if not (row == 0 and -40 < x < -26) and not (row == 0 and 10 < x < 18) and not (SHOT == 3 and row < 2 and -8 < x + w / 2 < 16):
                house2(f"h{k}", (x, y, 1.2), 0.0, walls[k % 5], night, r, w=w, d=r.uniform(3, 4), h=r.uniform(2.6, 4.2)); k += 1
            x += w + r.uniform(0.2, 1.2)
    # church
    box("church", (-8, -30, 4.2), (6, 12, 6), STONE, bevel=0.05)
    box("church_t", (-8, -23, 7.5), (3, 3, 12.6), STONE, bevel=0.05)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=2.3, radius2=0, depth=6, location=(-8, -23, 16.8), rotation=(0, 0, math.pi / 4))
    bpy.context.object.data.materials.append(SLATE)
    # hills with trees behind the town and along the coast
    hm = mat("hillg", (0.22, 0.32, 0.13), 0.95); hm2 = mat("hillg2", (0.28, 0.33, 0.16), 0.95)
    for i, (x, y, a, b, c) in enumerate(((0, -105, 70, 40, 42), (-95, -115, 55, 40, 34), (95, -110, 60, 38, 38), (-170, -60, 50, 60, 30), (170, -50, 50, 60, 32), (40, -160, 80, 40, 60), (-60, -170, 80, 40, 55))):
        hill(f"hill{i}", (x, y, -6), (a, b, c), hm if i % 2 else hm2, trees=110, seed=30 + i, tmin=1.8, tmax=3.2)
    for i in range(70):  # houses climbing the first hill
        a = r.uniform(-0.8, 0.8); v = r.uniform(0.55, 0.95)
        x = a * 60; y = -105 + v * 40; z = -6 + 42 * math.sqrt(max(0.02, 1 - a * a - v * v)) - 0.5
        if z > 2: house2(f"hh{i}", (x, y, z), 0.0, walls[i % 5], night, r, w=3.2, d=2.8, h=2.6)
    # side coast going out to sea, with hills and trees
    for sd in (-1, 1):
        box(f"coast{sd}", (sd * 260, 40, 0.0), (200, 300, 2.4), land, bevel=0)
        for i in range(5):
            hill(f"chill{sd}{i}", (sd * r.uniform(190, 240), -40 + i * 55, -5), (r.uniform(30, 45), r.uniform(28, 40), r.uniform(25, 40)), hm if i % 2 else hm2,
                 trees=70, seed=60 + i + (10 if sd > 0 else 0), tmin=1.8, tmax=3.0)
    for i in range(10):
        a = math.radians(-70 + i * 15)
        ell(f"ridge{i}", (math.sin(a) * 700, math.cos(a) * 700 - 200, -30), (150, 80, r.uniform(55, 90)), mat("ridge", (0.3, 0.32, 0.35), 0.95), seg=24) if abs(i - 4.5) > 2.2 else None
    # the great breakwater with a fort and a lighthouse
    for i, (x0, x1) in enumerate(((-150, -9), (9, 150))):
        box(f"digue{i}", ((x0 + x1) / 2, 70, 0.7), (x1 - x0, 4, 1.8), STONE, bevel=0.2)
    cyl("fort", (-60, 70, 2.4), 7, 4.4, STONE)
    for i in range(16):
        a = i / 16 * math.tau; box(f"cren{i}", (-60 + math.cos(a) * 6.8, 70 + math.sin(a) * 6.8, 4.9), (1.0, 1.0, 0.7), STONE, bevel=0.05)
    cyl("fort2", (70, 70, 2.0), 5, 3.4, STONE)
    cyl("lh", (10, 70, 4.5), 0.8, 7, CONC)
    cyl("lh_lamp", (10, 70, 8.4), 0.6, 0.9, glow("lhlamp", (1, 0.9, 0.6), 12))
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.9, radius2=0.1, depth=0.8, location=(10, 70, 9.3)); bpy.context.object.data.materials.append(REDHULL)
    # a few moored fishing boats
    for i, (x, y) in enumerate(((-40, 12), (-46, 18), (35, 14), (44, 20), (-30, 30))):
        B = empty(f"fb{i}", (x, y, 0)); B.rotation_euler = (0, 0, r.uniform(0, 6))
        ell(f"fbh{i}", (0, 0, 0.25), (1.4, 0.55, 0.4), mat(f"fbm{i}", [(0.75, 0.2, 0.15), (0.2, 0.35, 0.6), (0.9, 0.88, 0.8)][i % 3], 0.5), B, seg=14)
        box(f"fbc{i}", (0.2, 0, 0.75), (0.8, 0.7, 0.6), mat("fbcab", (0.9, 0.9, 0.85), 0.5), B, bevel=0.06)
        cyl(f"fbm{i}", (-0.6, 0, 1.4), 0.03, 1.8, WOOD, B, verts=6)


GULLS = []
def gulls(n=10, c=(0, 20), h=(8, 14), seed=3):
    r = random.Random(seed); gm = mat("gull", (0.95, 0.95, 0.95), 0.5)
    for i in range(n):
        G = empty(f"gull{i}")
        ell(f"gb{i}", (0, 0, 0), (0.25, 0.08, 0.08), gm, G, seg=8)
        wl = empty(f"gwl{i}", (0, 0.04, 0), G); box(f"gwlm{i}", (0, 0.3, 0), (0.18, 0.6, 0.02), gm, wl, bevel=0)
        wr = empty(f"gwr{i}", (0, -0.04, 0), G); box(f"gwrm{i}", (0, -0.3, 0), (0.18, 0.6, 0.02), gm, wr, bevel=0)
        GULLS.append((G, wl, wr, r.uniform(0, 6.28), r.uniform(8, 18), r.uniform(*h), c))


def world_update(t, wave=0.35):
    if WMAT is not None:
        mp = WMAT.node_tree.nodes.get("wmap"); mp.inputs["Location"].default_value = (t * wave, t * wave * 0.6, t * 0.12)
    for i, rd in enumerate(RADARS): rd.rotation_euler = (0, 0, t * 2.2 + i)
    for i, f in enumerate(FLAGS): f.rotation_euler = (0, 0, 0.25 * math.sin(t * 3 + i))
    for G, wl, wr, ph, rad, h, c in GULLS:
        a = ph + t * 0.35
        G.location = (c[0] + math.cos(a) * rad, c[1] + math.sin(a) * rad * 0.7, h + 0.6 * math.sin(t * 0.8 + ph))
        G.rotation_euler = (0, 0, a + math.pi / 2)
        f = 0.5 * math.sin(t * 9 + ph * 3); wl.rotation_euler = (f, 0, 0); wr.rotation_euler = (-f, 0, 0)


def moonlight(strength=0.9):
    bpy.ops.object.light_add(type="SUN"); m = bpy.context.object; m.name = "moonlight"
    m.data.energy = strength; m.data.color = (0.55, 0.65, 1.0); m.rotation_euler = Euler((math.radians(55), 0, math.radians(160)))


def sailor(name, coat, s=0.5, hair=(0.12, 0.08, 0.05)):
    f = figure(name, shirt=coat, shorts=(0.15, 0.15, 0.18), hair=hair, height=s, long_sleeves=True, long_pants=True, moustache=False)
    _, el, _ = f["arms"]["R"]
    box(name + "_case", (0, 0, -0.32 * s), (0.42 * s, 0.14 * s, 0.3 * s), mat("case", (0.38, 0.22, 0.1), 0.6), el, bevel=0.02)
    return f


# ================================================================== Haifa (built at HY)
HY = 3000.0
def haifa():
    global WMAT
    tree_templates(); WMAT = water_mat()
    bpy.ops.mesh.primitive_plane_add(size=8000, location=(0, HY, 0)); wt = bpy.context.object; wt.name = "water"; wt.data.materials.append(WMAT)
    r = random.Random(21)
    box("hland", (0, HY + 120, 0.0), (900, 240, 2.4), CONC2, bevel=0)
    box("hquay", (0, HY - 0.9, 0.0), (900, 0.6, 2.5), STONE, bevel=0.05)
    for x in (-10, -6, -2, 2, 6, 10):
        box(f"hfinger{x}", (x, HY - 4.6, 0.95), (0.9, 8.6, 0.25), WOOD, bevel=0.03)
    for i in range(4): crane(f"hcrane{i}", (-60 + i * 30 + (12 if i > 1 else 0), HY + 6, 1.2), math.pi)
    # warehouses
    for i in range(8):
        box(f"whs{i}", (-90 + i * 24 + (30 if i > 3 else 0), HY + 16, 3.2), (16, 8, 4), city_mat(f"whm{i}", (0.78, 0.74, 0.64), scale=1.4, bias=0.7), bevel=0.1)
    # Carmel ridge with houses and trees climbing it
    hm = mat("carmel", (0.26, 0.34, 0.15), 0.95); hm2 = mat("carmel2", (0.32, 0.34, 0.18), 0.95)
    walls = [(0.9, 0.86, 0.76), (0.85, 0.8, 0.68), (0.95, 0.92, 0.85), (0.8, 0.76, 0.66)]
    for i, (x, y, a, b, c) in enumerate(((0, 95, 110, 55, 55), (-150, 110, 90, 55, 50), (150, 100, 100, 60, 48), (-300, 140, 120, 60, 45), (300, 140, 120, 60, 40))):
        hill(f"carm{i}", (x, HY + y, -8), (a, b, c), hm if i % 2 else hm2, trees=260, seed=80 + i, tmin=1.6, tmax=2.8)
    for i in range(300):
        a = r.uniform(-0.85, 0.85); v = r.uniform(-0.95, 0.2)
        x = a * 110; y = HY + 95 + v * 55; z = -8 + 55 * math.sqrt(max(0.02, 1 - a * a - v * v)) - 0.6
        if z > 2:
            hw = r.choice((2.5, 3.5, 4.5)); wi = i % 4; rf = i % 3 == 0
            def _hb(hw=hw, wi=wi, rf=rf):
                Z = 0.0
                ps = [box("hb", (0, 0, Z + 1.2), (hw, 2.6, 2.4), mat("hhw%d" % wi, walls[wi], 0.85), bevel=0),
                      box("hr", (0, 0, Z + 2.5), (hw + 0.2, 2.8, 0.18), mat("hroofr", (0.62, 0.25, 0.15), 0.8) if rf else mat("hroof", (0.7, 0.66, 0.58), 0.8), bevel=0)]
                for k in (-0.3, 0.3): ps.append(box("hw", (k * hw, -1.31, Z + 1.4), (0.5, 0.04, 0.6), DARKWIN, bevel=0))
                o = joined(ps, "hhtpl"); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); return o
            inst(("hh", hw, wi, rf), _hb, f"hh{i}", (x, y, z))
    # golden dome building on the slope (landmark)
    box("dome_b", (20, HY + 70, 13), (6, 6, 6), mat("domeb", (0.9, 0.88, 0.8), 0.7), bevel=0.1)
    ell("dome", (20, HY + 70, 16.5), (2.6, 2.6, 2.6), GOLDM, seg=24)
    for i in range(10):
        a = math.radians(-60 + i * 13)
        ell(f"hridge{i}", (math.sin(a) * 900, HY + math.cos(a) * 900 - 300, -30), (160, 80, r.uniform(55, 95)), mat("ridgeh", (0.42, 0.42, 0.4), 0.95), seg=24) if abs(i - 4.5) > 2.2 else None
    # people waving on the quay
    P = []
    cols = [(0.85, 0.3, 0.2), (0.2, 0.4, 0.8), (0.9, 0.85, 0.75), (0.3, 0.6, 0.3), (0.7, 0.6, 0.2), (0.6, 0.3, 0.6)]
    for i in range(14):
        f = figure(f"hp{i}", shirt=cols[i % 6], height=0.5, long_sleeves=True, long_pants=True, moustache=i % 3 == 0)
        f["root"].location = (-14 + i * 2.1 + r.uniform(-0.4, 0.4), HY + 1.2 + r.uniform(0, 1.5), 1.2); f["root"].rotation_euler = (0, 0, -math.pi / 2)
        P.append((f, r.uniform(0, 6)))
    return P


# ================================================================== per-shot scene build
BOATS = []
CHER_X = (-8, -4, 0, 4, 8)
if SHOT in (1, 2, 3, 4, 5, 6):
    night = SHOT in (1, 4, 5)
    NIGHTB = SHOT in (1, 5)
    if NIGHTB: bpy.context.scene.view_settings.exposure = 0.5
    if SHOT == 4: bpy.context.scene.view_settings.exposure = 0.1
    if SHOT == 2: bpy.context.scene.view_settings.exposure = -0.6
    cherbourg(night=night)
    if SHOT != 6:
        for i, x in enumerate(CHER_X): BOATS.append(boat(f"b{i}", (x, 4.6, 0)))
    gulls(10, (0, 20))
    if SHOT in (1, 5):
        stars(); ell("moon", (-260, 900, 300), (22, 22, 22), glow("moonm", (0.95, 0.95, 1.0), 3), seg=24); ell("moon2", (120, -900, 260), (22, 22, 22), glow("moonm", (0.95, 0.95, 1.0), 3), seg=24)
if SHOT == 1:
    set_sun(2, -20, energy=0.8, col=(0.55, 0.65, 1.0), sky_strength=0.06); moonlight(1.6)
if SHOT == 2:
    set_sun(28, -150, energy=3.0, col=(1.0, 0.9, 0.78), sky_strength=0.12)
    BAR = empty("barrier", (-12, -0.4, 1.3))
    cyl("bar_post", (0, 0, 0.6), 0.12, 1.2, mat("barpost", (0.9, 0.9, 0.9), 0.5), BAR)
    BARARM = empty("bararm", (0, 0, 1.15), BAR)
    for k in range(10):
        box(f"bara{k}", (0.12, 0.0, 0), (0.12, 0.12, 0.12), mat("bars", (0.85, 0.08, 0.08), 0.5), BARARM, bevel=0)
        box(f"barb{k}", (0.12 + 2.4 * k + 1.2, 0, 0), (2.4, 0.16, 0.16), mat("barred" if k % 2 == 0 else "barwhite", (0.85, 0.08, 0.08) if k % 2 == 0 else (0.95, 0.95, 0.95), 0.5), BARARM, bevel=0.02)
    SIGN = empty("embsign", (0, -0.8, 1.2))
    box("embsign_b", (0, 0, 2.0), (6.5, 0.2, 1.4), mat("signred", (0.8, 0.06, 0.06), 0.5), SIGN, bevel=0.06)
    text3d("embtxt", "EMBARGO", (0, 0.12, 2.0), 1.0, FLAGW, SIGN, rot=(math.pi / 2, 0, math.pi), extrude=0.04)
    for x in (-2.8, 2.8): cyl(f"embp{x}", (x, 0, 0.7), 0.08, 1.4, IRON, SIGN, verts=8)
if SHOT == 3:
    set_sun(30, -150, energy=4.2, col=(1.0, 0.92, 0.8), sky_strength=0.14)
    OX, OY, OZ = 4.0, -9.0, 1.2   # office on the first row, window faces the harbour (+Y)
    O = empty("office", (OX, OY, OZ))
    wallm = mat("offwall", (0.82, 0.76, 0.62), 0.85)
    box("o_floor", (0, -3, 0.02), (8, 8, 0.05), mat("ofloor", (0.42, 0.28, 0.16), 0.7), O, bevel=0)
    box("o_ceil", (0, -3, 3.6), (8, 8, 0.1), wallm, O, bevel=0)
    for sd in (-1, 1): box(f"o_side{sd}", (4 * sd, -3, 1.8), (0.1, 8, 3.6), wallm, O, bevel=0)
    box("o_back", (0, -7, 1.8), (8, 0.1, 3.6), wallm, O, bevel=0)
    # front wall with a big window
    box("o_fl", (-2.75, 1.0, 1.8), (2.5, 0.15, 3.6), wallm, O, bevel=0); box("o_fr", (2.75, 1.0, 1.8), (2.5, 0.15, 3.6), wallm, O, bevel=0)
    box("o_fb", (0, 1.0, 0.45), (3.0, 0.15, 0.9), wallm, O, bevel=0); box("o_ft", (0, 1.0, 3.25), (3.0, 0.15, 0.7), wallm, O, bevel=0)
    box("o_mull", (0, 1.0, 1.9), (0.08, 0.12, 2.0), WOOD, O, bevel=0); box("o_mullh", (0, 1.0, 1.9), (3.0, 0.12, 0.08), WOOD, O, bevel=0)
    box("o_desk", (0, -1.4, 0.95), (3.2, 1.5, 0.1), WOOD, O, bevel=0.03)
    for x in (-1.45, 1.45):
        for y in (-2.0, -0.8): box(f"o_leg{x}{y}", (x, y, 0.45), (0.1, 0.1, 0.9), WOOD, O, bevel=0)
    DOC = empty("doc", (-0.5, -1.4, 1.02), O)
    box("doc_p", (0, 0, 0), (0.75, 1.0, 0.01), PAPER, DOC, bevel=0)
    for k in range(7): box(f"doc_l{k}", (0, 0.35 - k * 0.09, 0.008), (0.55 if k else 0.4, 0.02, 0.003), INK, DOC, bevel=0)
    text3d("doc_h", "STARBOAT", (0, 0.42, 0.012), 0.1, INK, DOC, rot=(0, 0, 0), extrude=0.002)
    STAMP = empty("stamp", (-0.2, -1.65, 1.03), O)
    box("stamp_s", (0, 0, 0), (0.28, 0.18, 0.005), mat("stampb", (0.15, 0.3, 0.75), 0.5), STAMP, bevel=0)
    PLATE = text3d("plate", "STARBOAT  OSLO", (0, -6.93, 2.6), 0.42, GOLDM, O, rot=(math.pi / 2, 0, 0), extrude=0.03)
    RIG = empty("rig", (1.2, -1.0, 1.0), O)
    for x in (-0.12, 0.12):
        for y in (-0.12, 0.12): cyl(f"rig_l{x}{y}", (x * 0.6, y * 0.6, 0.35), 0.015, 0.7, IRON, RIG, rot=(-y * 0.6, x * 0.6, 0), verts=6)
    box("rig_p", (0, 0, 0.72), (0.3, 0.3, 0.04), mat("rigp", (0.85, 0.6, 0.1), 0.5), RIG, bevel=0)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.12, radius2=0.02, depth=0.6, location=(0, 0, 1.0)); c = bpy.context.object; c.data.materials.append(IRON); c.parent = RIG
    PH = empty("phone", (-1.2, -1.7, 1.05), O); box("ph_b", (0, 0, 0), (0.35, 0.25, 0.12), mat("phone", (0.05, 0.05, 0.05), 0.3), PH, bevel=0.03)
    area("o_fill", (OX, OY - 3, OZ + 3.4), (OX, OY - 1.4, OZ + 1), 120, 3, (1, 0.9, 0.75))
if SHOT == 4:
    set_sun(2, -60, energy=1.8, col=(1.0, 0.55, 0.35), sky_strength=0.08); moonlight(0.5)
    SAIL = []
    coats = [(0.35, 0.3, 0.25), (0.2, 0.22, 0.3), (0.45, 0.35, 0.22), (0.25, 0.28, 0.22), (0.3, 0.2, 0.18), (0.22, 0.22, 0.24)]
    for i in range(6):
        SAIL.append(sailor(f"s{i}", coats[i], 0.6, hair=[(0.12, 0.08, 0.05), (0.3, 0.2, 0.1), (0.05, 0.05, 0.05)][i % 3]))
if SHOT == 5:
    set_sun(1, -20, energy=0.4, col=(0.5, 0.6, 0.9), sky_strength=0.04); moonlight(1.0)
    RAIN = []; rr = random.Random(5)
    rm = glow("rain", (0.75, 0.8, 0.9), 0.6)
    for i in range(260):
        o = inst("rain", lambda: cyl("raintpl", (0, 0, 0), 0.012, 0.9, rm, verts=4, smooth=False), f"rain{i}", (0, 0, -500)); o.rotation_euler = (0.25, 0, 0); o.visible_shadow = False
        RAIN.append((o, rr.uniform(-6, 6), rr.uniform(2, 28), rr.uniform(0, 12)))
    bpy.ops.object.light_add(type="SUN"); LIGHTNING = bpy.context.object; LIGHTNING.data.color = (0.8, 0.85, 1.0); LIGHTNING.rotation_euler = Euler((math.radians(40), 0, math.radians(170)))
if SHOT == 6:
    set_sun(12, -110, energy=2.4, col=(0.92, 0.94, 1.0), sky_strength=0.09)
    REP = figure("reporter", shirt=(0.55, 0.45, 0.3), height=0.6, long_sleeves=True, long_pants=True, hat=None, moustache=True)
    _, el, _ = REP["arms"]["R"]; box("cam_b", (0.12, 0, -0.3 * 0.5), (0.18, 0.12, 0.12), mat("camb", (0.08, 0.08, 0.08), 0.4), el, bevel=0.02)
    ROPES = [cyl(f"rope{i}", (x, 0.2, 1.0), 0.04, 1.6, mat("rope", (0.7, 0.6, 0.4), 0.8), rot=(1.2, 0, 0.3 * (i - 2)), verts=6) for i, x in enumerate(CHER_X)]
    PLANES = []
    pm = mat("plane", (0.75, 0.77, 0.8), 0.4)
    for i in range(3):
        Pl = empty(f"plane{i}")
        ell(f"pl_f{i}", (0, 0, 0), (2.2, 0.35, 0.35), pm, Pl, seg=12)
        box(f"pl_w{i}", (0.2, 0, 0.1), (1.0, 6.0, 0.08), pm, Pl, bevel=0.03)
        box(f"pl_t{i}", (-2.0, 0, 0.4), (0.6, 0.1, 0.8), pm, Pl, bevel=0.02)
        PLANES.append(Pl)
if SHOT == 7:
    tree_templates(); WMAT = water_mat()
    rm7 = random.Random(4)
    for i in range(12):  # far coastlines on the horizon (Spain / Africa) for the sea part
        a = math.radians(-80 + i * 14)
        ell(f"scoast{i}", (math.sin(a) * 1100, math.cos(a) * 1100, -40), (180, 90, rm7.uniform(60, 110)), mat("scoast", (0.25, 0.22, 0.22), 0.95), seg=24)
    ell("gib", (-300, 760, -40), (170, 70, 110), rock_mat("gibr", (0.35, 0.3, 0.26), (0.5, 0.45, 0.36)), seg=32)
    for i, x in enumerate(CHER_X):
        BOATS.append(boat(f"b{i}", (0, -i * 16, 0), 0.0, il=False))
    P8 = haifa()
    for i, x in enumerate(CHER_X): BOATS.append(boat(f"hb{i}", ((i % 2) * 3.0, HY - 50 - i * 12, 0), 0.0, il=True))
    gulls(8, (0, HY - 20), (6, 12))
    QM = None
if SHOT == 8:
    P8 = haifa()
    set_sun(30, -150, energy=4.5, col=(1.0, 0.92, 0.8), sky_strength=0.15)
    for i, x in enumerate(CHER_X): BOATS.append(boat(f"hb{i}", (x * 2.5, HY - 4.6, 0), math.pi, il=True))
    gulls(10, (0, HY - 10), (6, 12))
    QM = text3d("qmark", "?", (0, HY + 40, -40), 26, GOLDM, rot=(math.pi / 2, 0, 0), extrude=1.5)


# ================================================================== shots
def bob(B, t, ph, amp=1.0):
    B.location.z = 0.08 * amp * math.sin(t * 1.3 + ph)
    B.rotation_euler.x = 0.03 * amp * math.sin(t * 1.1 + ph); B.rotation_euler.y = 0.04 * amp * math.sin(t * 0.9 + ph * 2)


def leave(i, t, t0, speed=3.2):
    """Boat i sails out from its berth after t0: back to the channel, then out through the breakwater gap."""
    B, W = BOATS[i]; x0 = CHER_X[i]
    d = max(0.0, t - t0 - i * 0.55) * speed
    if d <= 0:
        B.location.x = x0; B.location.y = 4.6; W.hide_render = True; return
    yy = 4.6 + d
    B.location.x = x0 * max(0.0, 1 - max(0, yy - 10) / 14) + (i - 2) * 0.0
    B.location.y = yy + max(0, yy - 14) * 0.0
    W.hide_render = False; W.scale = (1, min(1.0, d / 6), 1)


def shot1(t, D):
    world_update(t)
    for i in range(5):
        B, W = BOATS[i]; bob(B, t, i)
        d = 9 + t * 4.2 - i * 5.0
        B.location = (lerp(CHER_X[i], (i - 2) * 0.6 - 1.5, min(1.0, max(0.0, d / 14))), 4.6 + max(0.0, d), B.location.z)
        W.hide_render = d < 0.5; W.scale = (1, min(1.0, max(0.1, d / 8)), 1)
    k = ease(t / D)
    look(cam, vlerp((7.0, 34, 2.4), (6.0, 30, 2.0), k), vlerp((-2, 14, 1.4), (-1.5, 22, 1.4), k), lens=26)


def shot2(t, D):
    world_update(t)
    for i in range(5): B, W = BOATS[i]; bob(B, t, i, 0.4); W.hide_render = True
    if t < 6.0:
        k = ease(t / 6.0)
        look(cam, vlerp((-30, 36, 16), (-14, 20, 8), k), (0, 2, 2), lens=lerp(26, 30, k))
    else:
        k = ease((t - 6.0) / 2.2)
        look(cam, vlerp((-14, 20, 8), (-7, 7.5, 3.4), k), vlerp((0, 2, 2), (-2, -0.6, 2.6), k), lens=lerp(30, 28, k))
    a = ease((t - 6.6) / 1.0)
    BARARM.rotation_euler = (0, lerp(-1.5, 0.0, a), 0)
    SIGN.scale = (pop((t - 7.3) / 0.6),) * 3; SIGN.location = (-2, -0.8, 1.2)


def shot3(t, D):
    world_update(t)
    for i in range(5): B, W = BOATS[i]; bob(B, t, i, 0.4); W.hide_render = True
    k = ease(t / D)
    if t < 4.6:
        look(cam, vlerp((OX - 1.6, OY - 5.6, OZ + 2.1), (OX - 1.0, OY - 4.0, OZ + 2.0), k), (OX + 0.6, OY + 8, OZ + 1.0), lens=24)
    else:
        kk = ease((t - 4.6) / 2.6)
        look(cam, vlerp((OX - 1.0, OY - 4.0, OZ + 2.0), (OX - 0.3, OY - 2.9, OZ + 1.9), kk), vlerp((OX + 0.6, OY + 8, OZ + 1.0), (OX - 0.3, OY - 1.2, OZ + 1.0), kk), lens=lerp(24, 30, kk))
    s = ease((t - 3.2) / 0.5); STAMP.location.z = lerp(1.3, 1.03, s) if t > 2.8 else 1.6
    STAMP.hide_render = t < 2.8
    RIG.scale = (0.55 * pop((t - 5.0) / 0.6),) * 3


def shot4(t, D):
    world_update(t)
    for i in range(5): B, W = BOATS[i]; bob(B, t, i, 0.4); W.hide_render = True
    for i, f in enumerate(SAIL):
        x = -15 - i * 1.6 + t * 1.5
        tx = CHER_X[i % 5] - 1.0
        if x < tx:
            f["root"].location = (x, -1.7 + (i % 2) * 0.45, 1.2); f["root"].rotation_euler = (0, 0, 0)
            pose_run(f, t * 7 + i, amp=0.35, speed_lean=0.05, bob=0.03)
        else:
            dy = (x - tx); f["root"].location = (tx, -1.7 + dy * 1.0, 1.2 if dy < 0.6 else 1.2); f["root"].rotation_euler = (0, 0, math.pi / 2)
            pose_run(f, t * 7 + i, amp=0.35, speed_lean=0.05, bob=0.03)
        f["head"].rotation_euler = (0, 0, 0.4 * math.sin(t * 1.5 + i)) if i % 2 else (0, 0, 0)
    k = ease(t / D)
    look(cam, vlerp((-5.5, -5.8, 2.3), (-4.5, -5.0, 2.1), k), vlerp((-12, -1.4, 1.3), (-8, 0.5, 1.4), k), lens=30)


def shot5(t, D):
    world_update(t, wave=1.2)
    WMAT.node_tree.nodes.get("Bump").inputs["Strength"].default_value = 0.9
    for i in range(5):
        B, W = BOATS[i]; bob(B, t, i, 2.4)
        leave(i, t, 3.6, 8.0)
    for o, dx, dz0, ph in RAIN:
        z = 14 - ((t * 18 + ph * 3) % 16)
        o.location = (cam.location.x + dx, cam.location.y + 3 + dz0 * 0.6, cam.location.z - 4 + z)
    fl = 1.0 if (1.9 < t < 2.0 or 2.1 < t < 2.2 or 6.4 < t < 6.5) else 0.0
    LIGHTNING.data.energy = 2.5 * fl
    k = ease(t / D)
    look(cam, vlerp((13, 64, 4.5), (12, 62, 4.2), k), vlerp((0, 8, 1.5), (0, 30, 1.5), ease((t - 4) / 4.5)), lens=lerp(30, 26, k))


def shot6(t, D):
    world_update(t)
    REP["root"].location = (lerp(-6, -2.5, ease(t / 4)), -1.6, 1.2); REP["root"].rotation_euler = (0, 0, lerp(0, math.pi / 2, ease((t - 3.5) / 1.0)))
    if t < 3.5: pose_run(REP, t * 6, amp=0.35, speed_lean=0.05, bob=0.03)
    else: pose_stand(REP); REP["head"].rotation_euler = (0, 0, 0.6 * math.sin(t * 1.2))
    for i, Pl in enumerate(PLANES):
        x = -120 + (t * 22 + i * 60) % 260
        Pl.location = (x, 90 + i * 35, 16 + i * 4); Pl.rotation_euler = (0, 0, 0); Pl.scale = (2, 2, 2)
    k = ease(t / D)
    look(cam, vlerp((-7, -5.5, 6.5), (-5, -4.5, 6.0), k), vlerp((0, 4, 0.8), (6, 70, 8), ease((t - 3.5) / 4.5)), lens=lerp(24, 28, k))


def shot7(t, D):
    world_update(t)
    if t < 3.3:
        set_sun(7, -25, energy=2.4, col=(1.0, 0.55, 0.3), sky_strength=0.35)
        for i in range(5):
            B, W = BOATS[i]; bob(B, t, i, 1.2); B.location.y = -i * 16 + t * 6; W.hide_render = False
        look(cam, (16 - t * 1.5, -46 + t * 6, 9), (0, 40 + t * 6, 3), lens=26)
        for i in range(5, 10): BOATS[i][0].hide_render = True
    else:
        set_sun(30, -150, energy=4.5, col=(1.0, 0.92, 0.8), sky_strength=0.15)
        tt = t - 3.3
        for i in range(5):
            BOATS[i][0].hide_render = True
        for i in range(5, 10):
            B, W = BOATS[i]; B.hide_render = False; bob(B, t, i)
            B.location.y = HY - 50 - (i - 5) * 12 + tt * 6; W.hide_render = False
        look(cam, (lerp(12, 9, ease(tt / 3.4)), HY - 108 + tt * 6, lerp(9, 7, ease(tt / 3.4))), (0, HY + 10, 10), lens=24)


def shot8(t, D):
    world_update(t)
    for i in range(5): B, W = BOATS[i]; bob(B, t, i, 0.4); W.hide_render = True
    for f, ph in P8:
        pose_stand(f, wave="R" if int(ph) % 2 else "L", t=t + ph)
    k = ease(t / D)
    look(cam, vlerp((-16, HY - 30, 3), (-6, HY - 48, 16), k), vlerp((0, HY - 2, 2), (0, HY + 40, 14), ease((t - 2) / 7)), lens=lerp(26, 24, k))
    QM.location = (0, HY + 40, lerp(-40, 48, ease((t - 7.8) / 2.0)))
    QM.rotation_euler = (math.pi / 2, 0, 0.25 * math.sin(t * 1.5))


for o in bpy.data.objects:
    if o.type == "LIGHT" and o.data.type != "SUN":
        o.visible_camera = False; o.visible_glossy = False
FN = {1: shot1, 2: shot2, 3: shot3, 4: shot4, 5: shot5, 6: shot6, 7: shot7, 8: shot8}[SHOT]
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
