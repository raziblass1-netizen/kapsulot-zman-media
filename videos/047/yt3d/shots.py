"""Render one shot of the 3D Reel 047: Operation Diamond 1966, the Iraqi MiG-21 that landed in Israel (toy-diorama look, Cycles).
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
        if ILFLAG is None: ILFLAG = img_mat("ilflag", os.path.join(os.path.dirname(os.path.abspath(__file__)), "flag_il.png") + "")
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



# ================================================================== Operation Rooster 53 (1969) world
HERE = os.path.dirname(os.path.abspath(__file__))
SAND = rock_mat("sand", (0.62, 0.48, 0.30), (0.74, 0.60, 0.40))
SAND2 = rock_mat("sand2", (0.55, 0.42, 0.27), (0.68, 0.55, 0.36))
ROCKM = rock_mat("rockm", (0.36, 0.27, 0.20), (0.52, 0.40, 0.29))
MOUNT = rock_mat("mount", (0.30, 0.22, 0.17), (0.45, 0.34, 0.25))
OLIVE = mat("olive", (0.22, 0.25, 0.13), 0.75)
OLIVE2 = mat("olive2", (0.30, 0.32, 0.17), 0.75)
HELIM = rock_mat("helicamo", (0.42, 0.34, 0.20), (0.55, 0.47, 0.30))
HELIG = rock_mat("helicamo2", (0.40, 0.40, 0.33), (0.52, 0.50, 0.40))
GLASS = mat("glass", (0.05, 0.08, 0.1), 0.05, spec=0.9)
TENTM = mat("tent", (0.13, 0.10, 0.08), 0.95)
BAGM = mat("sandbag", (0.58, 0.50, 0.34), 0.95)
BARREL = mat("barrel", (0.30, 0.20, 0.12), 0.6, metal=0.3)
CABLE = mat("cable", (0.08, 0.08, 0.08), 0.5, metal=0.5)
TIRE = mat("tire2", (0.03, 0.03, 0.03), 0.8)
WARN = glow("warnred", (1.0, 0.05, 0.02), 0.0)
SPARK = glow("spark", (1.0, 0.75, 0.3), 30)
TORCH = glow("torch", (1.0, 0.92, 0.7), 8)
BLUE = mat("ilblue", (0.0, 0.2, 0.7), 0.5)

HELIS = []


def heli(name, frelon=False):
    """CH-53 Yasur (or Super Frelon) facing +X. Returns dict(root, rotor, tail, hook, warn)."""
    R = empty(name)
    m = HELIG if frelon else HELIM
    s = 0.9 if frelon else 1.0
    ell(name + "_body", (0, 0, 1.7 * s), (4.4 * s, 1.15 * s, 1.15 * s), m, R, seg=28)
    box(name + "_belly", (0, 0, 1.15 * s), (7.0 * s, 1.9 * s, 0.9 * s), m, R, bevel=0.35)
    ell(name + "_nose", (4.1 * s, 0, 1.95 * s), (1.0 * s, 0.95 * s, 0.75 * s), m, R)
    ell(name + "_glass", (4.55 * s, 0, 2.15 * s), (0.62 * s, 0.85 * s, 0.42 * s), GLASS, R)
    WL = ell(name + "_cockpit", (4.1 * s, 0, 2.0 * s), (0.4 * s, 0.6 * s, 0.25 * s), WARN, R)
    for sd in (-1, 1):
        ell(name + f"_spon{sd}", (0.4 * s, 1.25 * sd * s, 1.0 * s), (1.6 * s, 0.45 * s, 0.4 * s), m, R)
        box(name + f"_win{sd}", (2.3 * s, 1.08 * sd * s, 2.0 * s), (0.5 * s, 0.05, 0.35 * s), GLASS, R, bevel=0)
        box(name + f"_door{sd}", (1.0 * s, 1.1 * sd * s, 1.5 * s), (0.9 * s, 0.05, 1.1 * s), mat("doorgap", (0.12, 0.1, 0.07), 0.8), R, bevel=0)
        cyl(name + f"_wheel{sd}", (0.4 * s, 1.35 * sd * s, 0.32), 0.32, 0.25, TIRE, R, rot=(math.pi / 2, 0, 0), verts=16)
        # star of David roundel on the side
        cyl(name + f"_rnd{sd}", (-1.2 * s, 1.16 * sd * s, 1.9 * s), 0.42 * s, 0.04, FLAGW, R, rot=(math.pi / 2, 0, 0), verts=24)
        for k in range(2):
            bpy.ops.mesh.primitive_cylinder_add(vertices=3, radius=0.3 * s, depth=0.03)
            tri = bpy.context.object; tri.name = name + f"_tri{sd}{k}"; tri.data.materials.append(BLUE)
            tri.parent = R; tri.location = (-1.2 * s, 1.19 * sd * s, 1.9 * s); tri.rotation_euler = (math.pi / 2, k * math.pi + math.pi / 2, 0)
            bpy.ops.mesh.primitive_cylinder_add(vertices=3, radius=0.2 * s, depth=0.035)
            tri2 = bpy.context.object; tri2.name = name + f"_trw{sd}{k}"; tri2.data.materials.append(FLAGW)
            tri2.parent = R; tri2.location = (-1.2 * s, 1.205 * sd * s, 1.9 * s); tri2.rotation_euler = (math.pi / 2, k * math.pi + math.pi / 2, 0)
    cyl(name + "_wheelN", (3.6 * s, 0, 0.3), 0.28, 0.22, TIRE, R, rot=(math.pi / 2, 0, 0), verts=16)
    for k, y in enumerate((-0.55, 0.55) if not frelon else (-0.6, 0, 0.6)):
        ell(name + f"_eng{k}", (1.2 * s, y * s, 2.95 * s), (1.3 * s, 0.32 * s, 0.32 * s), m, R)
        cyl(name + f"_exh{k}", (-0.1 * s, y * s, 2.98 * s), 0.18 * s, 0.3, IRON, R, rot=(0, math.pi / 2, 0), verts=12)
    ell(name + "_boom", (-5.6 * s, 0, 2.25 * s), (3.0 * s, 0.38 * s, 0.45 * s), m, R)
    box(name + "_fin", (-8.4 * s, 0, 3.1 * s), (0.9 * s, 0.18, 1.8 * s), m, R, rot=(0, -0.35, 0), bevel=0.08)
    cyl(name + "_mast", (0.6 * s, 0, 3.4 * s), 0.18, 0.6, IRON, R, verts=12)
    ROT = empty(name + "_rotor", (0.6 * s, 0, 3.75 * s), R)
    ell(name + "_hub", (0, 0, 0), (0.35, 0.35, 0.2), IRON, ROT)
    nb = 5 if frelon else 6
    for k in range(nb):
        a = k * math.tau / nb
        box(name + f"_blade{k}", (math.cos(a) * 3.0 * s, math.sin(a) * 3.0 * s, 0), (6.0 * s, 0.36, 0.05), mat("blade", (0.1, 0.1, 0.1), 0.5), ROT, rot=(0, 0, a), bevel=0.01)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=6.0 * s, depth=0.02, location=(0, 0, 0)); d = bpy.context.object
    d.name = name + "_disc"; d.data.materials.append(beam_mat((0.6, 0.6, 0.6), 0.0)); d.parent = ROT
    d.data.materials[0].node_tree.nodes.get("Emission").inputs["Strength"].default_value = 0.0
    TR = empty(name + "_tail", (-8.6 * s, 0.25, 3.6 * s), R)
    for k in range(4):
        a = k * math.pi / 2
        box(name + f"_tb{k}", (math.cos(a) * 0.65, 0, math.sin(a) * 0.65), (1.3, 0.05, 0.16), mat("blade", (0.1, 0.1, 0.1), 0.5), TR, rot=(0, -a, 0), bevel=0)
    LED = ell(name + "_beacon", (-2.5 * s, 0, 2.85 * s), (0.12, 0.12, 0.12), REDLAMP, R, seg=8)
    H = dict(root=R, rotor=ROT, tail=TR, hook=Vector((0.3 * s, 0, 0.75)), warn=WL, led=LED)
    HELIS.append(H)
    return H


def spin(H, t, speed=1.0):
    H["rotor"].rotation_euler = (0, 0, t * 9.7 * speed)
    H["tail"].rotation_euler = (0, t * 23.1 * speed, 0)
    H["led"].hide_render = (int(t * 2) % 2 == 1)


def radar_cabin(name, loc=(0, 0, 0)):
    """The P-12 radar van: a 4-ton box on wheels."""
    R = empty(name, loc)
    box(name + "_van", (0, 0, 1.55), (3.6, 2.0, 1.9), OLIVE, R, bevel=0.08)
    box(name + "_roof", (0, 0, 2.55), (3.7, 2.1, 0.1), OLIVE2, R, bevel=0.03)
    box(name + "_chassis", (0, 0, 0.52), (3.9, 1.6, 0.25), IRON, R, bevel=0.02)
    for x in (-1.2, 1.2):
        for sd in (-1, 1):
            cyl(name + f"_w{x}{sd}", (x, 0.85 * sd, 0.42), 0.42, 0.3, TIRE, R, rot=(math.pi / 2, 0, 0), verts=16)
    box(name + "_door", (1.81, 0.3, 1.45), (0.05, 0.75, 1.4), OLIVE2, R, bevel=0)
    box(name + "_vent", (-0.8, 1.01, 2.0), (1.0, 0.05, 0.35), IRON, R, bevel=0)
    box(name + "_win", (0.6, 1.01, 1.9), (0.5, 0.05, 0.3), mat("vanwin", (0.6, 0.5, 0.25), 0.3, emit=(0.6, 0.45, 0.2)), R, bevel=0)
    cyl(name + "_ant", (-1.3, -0.6, 3.1), 0.02, 1.1, IRON, R, verts=6)
    for k, (x, y) in enumerate(((-1.4, -0.7), (1.4, -0.7), (-1.4, 0.7), (1.4, 0.7))):
        torus(name + f"_eye{k}", (x, y, 2.66), 0.12, 0.03, IRON, R)
    return R


def radar_antenna(name, loc=(0, 0, 0)):
    """The antenna trailer with a rotating Yagi array frame."""
    R = empty(name, loc)
    box(name + "_trl", (0, 0, 0.75), (3.0, 1.8, 0.5), OLIVE, R, bevel=0.05)
    for x in (-0.9, 0.9):
        for sd in (-1, 1):
            cyl(name + f"_w{x}{sd}", (x, 0.8 * sd, 0.4), 0.4, 0.28, TIRE, R, rot=(math.pi / 2, 0, 0), verts=16)
    cyl(name + "_mast", (0, 0, 2.0), 0.14, 2.2, IRON, R, verts=12)
    A = empty(name + "_arr", (0, 0, 3.1), R)
    fm = mat("antframe", (0.55, 0.57, 0.52), 0.5, metal=0.6)
    box(name + "_bh", (0, 0, 0), (0.12, 5.2, 0.12), fm, A, bevel=0)
    box(name + "_bh2", (0, 0, 2.2), (0.12, 5.2, 0.12), fm, A, bevel=0)
    for y in (-2.6, 0, 2.6): box(name + f"_bv{y}", (0, y, 1.1), (0.1, 0.1, 2.3), fm, A, bevel=0)
    for row in range(4):
        for col in range(6):
            cyl(name + f"_yg{row}{col}", (0.7, -2.1 + col * 0.84, 0.3 + row * 0.55), 0.025, 1.4, fm, A, rot=(0, math.pi / 2, 0), verts=6)
    return R, A


def tent(name, loc, rz=0.0, s=1.0):
    R = empty(name, loc); R.rotation_euler = (0, 0, rz)
    ell(name + "_c", (0, 0, 0.0), (2.6 * s, 1.7 * s, 1.15 * s), TENTM, R, seg=20)
    for x in (-1.8, 0, 1.8): cyl(name + f"_p{x}", (x * s, 1.75 * s, 0.4 * s), 0.04, 0.8 * s, WOOD, R, verts=6)
    return R


def sandbags(name, c, r=3.0, n=16, gap=None):
    for i in range(n):
        a = i / n * math.tau
        if gap and gap[0] < a < gap[1]: continue
        for z in (0.2, 0.5):
            ell(f"{name}{i}{z}", (c[0] + math.cos(a) * r, c[1] + math.sin(a) * r, c[2] + z), (0.45, 0.28, 0.17), BAGM, rot=(0, 0, a + math.pi / 2), seg=12)


PALM = None
def palm(name, loc, s=1.0, rz=0.0):
    global PALM
    if PALM is None:
        parts = []
        for k in range(6):
            parts.append(cyl("pt", (0.06 * k * k * 0.1, 0, 0.5 + k * 1.0), 0.22 - k * 0.015, 1.05, mat("palmbark", (0.42, 0.32, 0.2), 0.9), rot=(0, 0.05 * k, 0), verts=8))
        lm = mat("palmleaf", (0.18, 0.32, 0.1), 0.8)
        for k in range(9):
            a = k * math.tau / 9
            parts.append(box("pl", (0.35 + math.cos(a) * 1.3, math.sin(a) * 1.3, 6.0 - 0.3), (2.8, 0.45, 0.05), lm, rot=(0, 0.45, a), bevel=0))
        PALM = joined(parts, "palmtpl"); bpy.ops.object.transform_apply(location=False, rotation=True, scale=True); PALM.location = (0, 0, -800)
    return linked(name, PALM, loc, s, rz)


def soldier(name, s=0.62, guard=False):
    f = figure(name, shirt=(0.62, 0.55, 0.36) if guard else (0.3, 0.32, 0.18), shorts=(0.55, 0.48, 0.3) if guard else (0.27, 0.29, 0.16),
               height=s, long_sleeves=True, long_pants=True, moustache=guard, shoes=(0.12, 0.09, 0.06), socks=(0.12, 0.09, 0.06))
    if not guard:
        ell(name + "_helmet", (-0.01 * s, 0, 0.12 * s), (0.25 * s, 0.25 * s, 0.17 * s), OLIVE, f["head"])
        box(name + "_pack", (-0.24 * s, 0, 0.35 * s), (0.18 * s, 0.38 * s, 0.4 * s), OLIVE2, f["body"], bevel=0.02)
    else:
        ell(name + "_cap", (0, 0, 0.17 * s), (0.22 * s, 0.21 * s, 0.09 * s), mat("gcap", (0.5, 0.43, 0.27), 0.8), f["head"])
    return f


def cable(name):
    o = cyl(name, (0, 0, -900), 0.035, 1.0, CABLE, verts=6); return o


def set_cable(o, p1, p2):
    p1 = Vector(p1); p2 = Vector(p2); d = p2 - p1
    o.location = (p1 + p2) / 2; o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); o.scale = (1, 1, max(0.01, d.length))


def egypt_coast(night=True):
    """Egyptian shore of the Gulf of Suez (y < 0), sea to +Y, Sinai mountains on the far horizon."""
    global WMAT
    tree_templates(); WMAT = water_mat()
    bpy.ops.mesh.primitive_plane_add(size=8000, location=(0, 0, 0)); wt = bpy.context.object; wt.name = "water"; wt.data.materials.append(WMAT)
    r = random.Random(13)
    box("eland", (0, -400, 0.0), (1600, 800, 1.2), SAND, bevel=0)
    ell("beach", (0, -2, -0.3), (800, 6, 0.9), SAND2, seg=48)
    # dunes and low hills with a few desert trees, then the Red Sea mountains on the horizon
    for i in range(16):
        x = r.uniform(-260, 260); y = r.uniform(-60, -150)
        hill(f"dune{i}", (x, y, -2), (r.uniform(18, 40), r.uniform(12, 25), r.uniform(5, 12)), SAND2 if i % 2 else SAND, trees=3, seed=40 + i, kinds=(1,), tmin=1.0, tmax=1.6)
    for i in range(9):
        a = math.radians(-60 + i * 15)
        cx, cy = math.sin(a) * 600, -math.cos(a) * 600 - 100
        ell(f"emount{i}", (cx, cy, -20), (150, 70, r.uniform(55, 110)), MOUNT, seg=28)
        for j in range(3):
            ell(f"epeak{i}_{j}", (cx + r.uniform(-90, 90), cy + r.uniform(10, 40), r.uniform(10, 40)), (r.uniform(25, 50), r.uniform(20, 35), r.uniform(45, 90)), MOUNT, seg=16, rot=(0, r.uniform(-0.3, 0.3), 0))
    for i in range(40):  # rocks and scrub in the foreground
        x = r.uniform(-60, 60); y = r.uniform(-75, -6)
        ell(f"rock{i}", (x, y, 0.6), (r.uniform(0.3, 1.2), r.uniform(0.3, 1.0), r.uniform(0.2, 0.6)), ROCKM, seg=10)
    for i in range(25):
        x = r.uniform(-70, 70); y = r.uniform(-80, -8)
        ell(f"scrub{i}", (x, y, 0.75), (0.5, 0.5, 0.3), mat("scrub", (0.25, 0.27, 0.12), 0.9), seg=10)
    for i in range(8): palm(f"epalm{i}", (r.uniform(-90, -40) if i % 2 else r.uniform(40, 90), r.uniform(-20, -50), 0.6), r.uniform(1.0, 1.4), r.uniform(0, 6))
    # the Sinai mountains across the gulf (Israeli-held side)
    for i in range(12):
        a = math.radians(-70 + i * 13)
        ell(f"smount{i}", (math.sin(a) * 1100, math.cos(a) * 900 + 300, -30), (190, 90, r.uniform(70, 140)), mat("sinai", (0.36, 0.26, 0.22), 0.95), seg=24)


def sinai_shore():
    r = random.Random(17)
    SY = 420
    box("sland", (0, SY + 300, 0.0), (1600, 600, 1.2), SAND, bevel=0)
    ell("sbeach", (0, SY + 2, -0.3), (800, 6, 0.9), SAND2, seg=48)
    for i in range(14):
        hill(f"shill{i}", (r.uniform(-300, 300), SY + r.uniform(60, 160), -2), (r.uniform(25, 50), r.uniform(15, 30), r.uniform(8, 18)), SAND2 if i % 2 else MOUNT,
             trees=4, seed=70 + i, kinds=(1,), tmin=1.0, tmax=1.5)
    for i in range(30):
        ell(f"srock{i}", (r.uniform(-50, 50), SY + r.uniform(6, 60), 0.6), (r.uniform(0.3, 1.1), r.uniform(0.3, 0.9), r.uniform(0.2, 0.5)), ROCKM, seg=10)
    for i in range(6): palm(f"spalm{i}", (r.uniform(-60, -20) if i % 2 else r.uniform(25, 70), SY + r.uniform(15, 40), 0.6), r.uniform(1.0, 1.3), r.uniform(0, 6))
    # small army post with an Israeli flag
    tent("ptent", (-14, SY + 16, 0.6), 0.2, 0.8)
    cyl("ppole", (-9, SY + 13, 3.6), 0.06, 6, IRON, verts=8)
    FLAGS.append(flag("pflag", (-9, SY + 13, 6.5), None, "il", 1.6))
    sandbags("pbag", (-12, SY + 15, 0.6), 4.5, 18, gap=(4.2, 5.2))
    return SY


# ================================================================== Operation Diamond (1966) world
SILVER = mat("silver", (0.72, 0.74, 0.76), 0.28, metal=0.85)
DARKM = mat("darkint", (0.04, 0.04, 0.05), 0.6)
IQG = mat("iqgreen", (0.05, 0.45, 0.15), 0.5); IQR = mat("iqred", (0.8, 0.08, 0.06), 0.5)
MIRM = rock_mat("miragecamo", (0.55, 0.45, 0.28), (0.40, 0.42, 0.30))
FIRE = glow("burner", (1.0, 0.55, 0.15), 18)
ASPH = mat("asphalt", (0.16, 0.16, 0.17), 0.85)
FIELDG = mat("fieldg", (0.33, 0.42, 0.18), 0.95); FIELDY = mat("fieldy", (0.62, 0.55, 0.28), 0.95)
PLANES = []


def roundel(name, P, loc, s, kind, axis="side", sd=1):
    """Iraqi (green-white-red rings) or Israeli (white disc + blue star) roundel."""
    rot = (math.pi / 2, 0, 0) if axis == "side" else (0, 0, 0)
    if kind == "iq":
        for k, (r, m) in enumerate(((1.0, IQG), (0.66, FLAGW), (0.36, IQR))):
            off = Vector((0, 0.01 * k * sd, 0)) if axis == "side" else Vector((0, 0, 0.01 * k))
            cyl(f"{name}_{k}", Vector(loc) + off, r * s, 0.02, m, P, rot=rot, verts=24)
    else:
        cyl(name + "_w", loc, s, 0.02, FLAGW, P, rot=rot, verts=24)
        for k in range(2):
            bpy.ops.mesh.primitive_cylinder_add(vertices=3, radius=0.75 * s, depth=0.025)
            tri = bpy.context.object; tri.name = name + f"_t{k}"; tri.data.materials.append(BLUE); tri.parent = P
            if axis == "side":
                tri.location = Vector(loc) + Vector((0, 0.012 * sd, 0)); tri.rotation_euler = (math.pi / 2, k * math.pi + math.pi / 2, 0)
            else:
                tri.location = Vector(loc) + Vector((0, 0, 0.012)); tri.rotation_euler = (0, 0, k * math.pi + math.pi / 2)
            bpy.ops.mesh.primitive_cylinder_add(vertices=3, radius=0.5 * s, depth=0.03)
            t2 = bpy.context.object; t2.name = name + f"_tw{k}"; t2.data.materials.append(FLAGW); t2.parent = P
            t2.location = tri.location + (Vector((0, 0.005 * sd, 0)) if axis == "side" else Vector((0, 0, 0.005))); t2.rotation_euler = tri.rotation_euler


def delta(name, P, loc, span, chord, m, thick=0.12):
    """Flat delta wing (triangle) with the apex toward +X."""
    bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=1.0, radius2=0.0, depth=thick, location=(0, 0, 0))
    w = bpy.context.object; w.name = name; w.data.materials.append(m); w.parent = P
    w.scale = (span / 1.73, chord / 1.5, 1); w.location = loc; w.rotation_euler = (0, 0, -math.pi / 2)
    return w


def mig(name, kind="iq", num=None):
    """MiG-21F-13 facing +X, ~13.5 m long. Returns dict(root, gear, fire)."""
    R = empty(name)
    m = SILVER
    cyl(name + "_fus", (0, 0, 0), 0.62, 11.0, m, R, rot=(0, math.pi / 2, 0), verts=28)
    ell(name + "_spine", (0.4, 0, 0.45), (4.2, 0.35, 0.35), m, R)
    torus(name + "_lip", (5.55, 0, 0), 0.6, 0.07, m, R, rot=(0, math.pi / 2, 0))
    cyl(name + "_intake", (5.5, 0, 0), 0.55, 0.06, DARKM, R, rot=(0, math.pi / 2, 0), verts=24)
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.32, radius2=0.02, depth=1.1, location=(5.9, 0, 0)); c = bpy.context.object
    c.data.materials.append(m); c.parent = R; c.rotation_euler = (0, math.pi / 2, 0); c.name = name + "_cone"
    ell(name + "_canopy", (3.2, 0, 0.62), (0.95, 0.36, 0.34), GLASS, R)
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.62, radius2=0.5, depth=0.8, location=(-5.9, 0, 0)); n = bpy.context.object
    n.data.materials.append(IRON); n.parent = R; n.rotation_euler = (0, -math.pi / 2, 0); n.name = name + "_nozzle"
    FI = cyl(name + "_fire", (-6.35, 0, 0), 0.45, 0.1, FIRE, R, rot=(0, math.pi / 2, 0), verts=20)
    delta(name + "_wing", R, (-2.2, 0, -0.25), 7.4, 6.0, m)
    delta(name + "_stab", R, (-5.4, 0, 0.1), 3.0, 1.8, m, 0.08)
    fin = delta(name + "_fin", R, (-4.9, 0, 0.5), 2.0, 2.8, m, 0.08); fin.rotation_euler = (math.pi / 2, -0.5, 0); fin.scale = (3.2 / 1.73, 1.9 / 1.5, 1)
    box(name + "_ventral", (-4.2, 0, -0.75), (1.4, 0.06, 0.4), m, R, rot=(0, 0.3, 0), bevel=0.02)
    for sd in (-1, 1):
        if kind == "iq": roundel(name + f"_rw{sd}", R, (-3.2, 1.8 * sd, -0.25), 0.42, "iq", axis="top")
        else: roundel(name + f"_rw{sd}", R, (-3.2, 1.8 * sd, -0.25), 0.42, "il", axis="top")
    if kind == "iq":
        for sd in (-1, 1):
            for k, (zz, mm) in enumerate(((0.35, IQR), (0.0, FLAGW), (-0.35, IQG))):
                box(name + f"_flash{sd}{k}", (-5.6, 0.06 * sd, 1.0 + zz * 0.6), (0.7, 0.02, 0.2), mm, R, bevel=0)
    G = empty(name + "_gear", (0, 0, 0), R)
    for x, y in ((-1.0, 1.25), (-1.0, -1.25), (3.8, 0)):
        cyl(name + f"_strut{x}{y}", (x, y, -0.95), 0.06, 0.9, IRON, G, verts=8)
        cyl(name + f"_tire{x}{y}", (x, y, -1.4), 0.32 if x < 0 else 0.24, 0.2, TIRE, G, rot=(math.pi / 2, 0, 0), verts=16)
    if num:
        for sd in (-1, 1):
            t = text3d(name + f"_num{sd}", num, (0, 0, 0), 0.75, mat("numblk", (0.05, 0.05, 0.06), 0.5), parent=R, rot=(math.pi / 2, 0, 0 if sd < 0 else math.pi), extrude=0.01)
            t.location = (4.3, 0.645 * sd, -0.05)
    D = dict(root=R, gear=G, fire=FI); PLANES.append(D)
    return D


def mirage(name):
    """Dassault Mirage IIIC in Israeli desert camouflage, facing +X, tailless delta."""
    R = empty(name)
    cyl(name + "_fus", (-0.5, 0, 0), 0.6, 10.0, MIRM, R, rot=(0, math.pi / 2, 0), verts=24)
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.6, radius2=0.03, depth=3.2, location=(6.0, 0, 0)); c = bpy.context.object
    c.data.materials.append(MIRM); c.parent = R; c.rotation_euler = (0, math.pi / 2, 0)
    ell(name + "_canopy", (3.4, 0, 0.55), (1.1, 0.35, 0.32), GLASS, R)
    for sd in (-1, 1): ell(name + f"_intk{sd}", (1.6, 0.62 * sd, 0), (1.2, 0.3, 0.35), MIRM, R)
    delta(name + "_wing", R, (-2.6, 0, -0.2), 8.4, 8.0, MIRM)
    fin = delta(name + "_fin", R, (-4.4, 0, 0.5), 2.2, 3.2, MIRM, 0.08); fin.rotation_euler = (math.pi / 2, -0.5, 0); fin.scale = (3.4 / 1.73, 2.2 / 1.5, 1)
    cyl(name + "_noz", (-5.7, 0, 0), 0.45, 0.6, IRON, R, rot=(0, math.pi / 2, 0), verts=20)
    for sd in (-1, 1):
        roundel(name + f"_rnd{sd}", R, (-2.8, 2.4 * sd, -0.12), 0.55, "il", axis="top")
    roundel(name + "_rfin", R, (-4.6, 0.06, 1.6), 0.4, "il", axis="side", sd=1)
    D = dict(root=R); PLANES.append(D)
    return D


def desert(seed=21, green=False):
    """Endless desert (or Israeli fields when green): ground, dunes/hills with trees, mountains on the horizon, scrub and rocks."""
    tree_templates()
    r = random.Random(seed)
    box("ground", (0, 0, -0.05), (9000, 9000, 0.1), FIELDG if green else SAND, bevel=0)
    if green:
        for i in range(40):  # patchwork of fields
            box(f"fld{i}", (r.uniform(-900, 900), r.uniform(-900, 900), 0.0), (r.uniform(60, 160), r.uniform(60, 160), 0.1), FIELDY if i % 2 else mat("fieldg2", (0.26, 0.36, 0.14), 0.95), bevel=0, rot=(0, 0, r.uniform(-0.2, 0.2)))
    for i in range(26):
        a = r.uniform(0, math.tau); d = r.uniform(140, 700)
        hill(f"dune{i}", (math.cos(a) * d, math.sin(a) * d, -3), (r.uniform(30, 80), r.uniform(20, 50), r.uniform(8, 22)),
             (mat("ghill", (0.30, 0.38, 0.17), 0.95) if green else (SAND2 if i % 2 else SAND)), trees=(40 if green else 4), seed=60 + i, kinds=((0, 1) if green else (1,)), tmin=1.6, tmax=2.6)
    for i in range(16):
        a = i / 16 * math.tau
        ell(f"mount{i}", (math.cos(a) * 2200, math.sin(a) * 2200, -40), (420, 260, r.uniform(160, 320)), MOUNT, seg=24)
    for i in range(60):
        ell(f"rock{i}", (r.uniform(-120, 120), r.uniform(-120, 120), 0.3), (r.uniform(0.3, 1.4), r.uniform(0.3, 1.0), r.uniform(0.2, 0.6)), ROCKM, seg=10)
    for i in range(18): palm(f"palm{i}", (r.uniform(-160, 160), r.uniform(-160, 160), 0), r.uniform(1.0, 1.5), r.uniform(0, 6))


def airfield(seed=4, green=False, flagpole=False, hangars=True):
    """Runway along X at y=0, apron and hangars at y<0, tower, palms and trees."""
    r = random.Random(seed)
    box("runway", (0, 0, 0.02), (1400, 34, 0.06), ASPH, bevel=0)
    for i in range(60): box(f"rwl{i}", (-700 + i * 24, 0, 0.06), (10, 0.7, 0.02), FLAGW, bevel=0)
    box("apron", (0, -40, 0.02), (180, 40, 0.05), mat("apronm", (0.42, 0.41, 0.38), 0.85), bevel=0)
    if hangars:
        for i, x in enumerate((-60, -25, 25, 60)):
            box(f"hng{i}", (x, -78, 3.0), (24, 20, 6), mat("hngm", (0.6, 0.56, 0.48), 0.8), bevel=0.1)
            cyl(f"hngr{i}", (x, -78, 6.0), 10.0, 24.4, mat("hngroof", (0.45, 0.46, 0.44), 0.5, metal=0.4), rot=(0, math.pi / 2, 0), verts=24)
            box(f"hngd{i}", (x, -67.9, 2.8), (17, 0.2, 5.4), mat("hngdoor", (0.1, 0.1, 0.1), 0.6), bevel=0)
    box("tower", (100, -40, 6), (4, 4, 12), CONC, bevel=0.05)
    box("tower_c", (100, -40, 13.2), (6, 6, 2.4), mat("towerg", (0.3, 0.5, 0.6), 0.1, emit=(0.6, 0.5, 0.3)), bevel=0.05)
    for i in range(30):
        x = r.uniform(-200, 200); y = r.uniform(-120, -95) if i % 2 else r.uniform(40, 70)
        if green: linked(f"atree{i}", TREE_R, (x, y, 0), r.uniform(2.0, 3.0), r.uniform(0, 6))
        else: palm(f"apalm{i}", (x, y, 0), r.uniform(0.9, 1.3), r.uniform(0, 6))
    if flagpole:
        cyl("fpole", (20, -24, 4.5), 0.08, 9, IRON, verts=8)
        FLAGS.append(flag("ilf", (20, -24, 8.6), None, "il", 3.0))


def fly(D, pos, yaw=0.0, pitch=0.0, roll=0.0):
    D["root"].location = pos; D["root"].rotation_euler = (roll, -pitch, yaw)


night = SHOT in (4,)
if SHOT == 1:
    desert(21)
    set_sun(4, -90, energy=3.4, col=(1.0, 0.55, 0.3), sky_strength=0.35)
    bpy.context.scene.view_settings.exposure = -0.1
    M1 = mig("m1")
    M1["gear"].hide_render = True
    for o in M1["gear"].children: o.hide_render = True
if SHOT in (2, 6):
    desert(22)
    airfield(5)
    set_sun(16 if SHOT == 2 else 12, -140, energy=3.6, col=(1.0, 0.85, 0.65), sky_strength=0.18)
    bpy.context.scene.view_settings.exposure = -0.9 if SHOT == 2 else -0.5
    M2 = mig("m2"); fly(M2, (-20, -40, 1.45), 0.0)
    if SHOT == 2:
        for i in range(2):
            MX = mig(f"mx{i}"); fly(MX, (-48 + i * 0, -40 - 0, 1.45), 0.0); MX["root"].location = (-40, -56 + i * 30, 1.45); MX["root"].rotation_euler = (0, 0, 0)
        PIL2 = soldier("pilot2", s=0.95); PIL2["root"].location = (-6, -46, 0)
        GRD = [soldier(f"g{i}", guard=True) for i in range(2)]
    else:
        M2["root"].location = (-500, 0, 1.45)
        TECH = [soldier(f"t{i}", guard=True) for i in range(3)]
if SHOT == 3:
    tree_templates()
    set_sun(30, -150, energy=4.2, col=(1.0, 0.93, 0.82), sky_strength=0.16)
    box("o_ground", (0, 0, -0.05), (2000, 2000, 0.1), mat("field", (0.42, 0.40, 0.22), 0.95), bevel=0)
    hm = mat("hillgreen", (0.30, 0.36, 0.17), 0.95)
    for i, (x, y, a, b, c) in enumerate(((0, 160, 120, 50, 40), (-180, 200, 100, 50, 36), (180, 190, 110, 55, 44), (-60, 320, 160, 60, 70))):
        hill(f"ohill{i}", (x, y, -8), (a, b, c), hm, trees=90, seed=10 + i, tmin=1.8, tmax=3.0)
    for i in range(12): house2(f"oh{i}", (-60 + i * 11, 55 + (i % 3) * 7, 0), 0.0, (0.9, 0.87, 0.78), False, None, w=6, d=5, h=3 + (i % 3) * 3)
    O = empty("office", (0, 0, 0)); wallm = mat("offwall", (0.70, 0.72, 0.68), 0.85)
    box("o_floor", (0, 0, 0.02), (6, 6, 0.05), mat("ofloor", (0.3, 0.27, 0.24), 0.7), O, bevel=0)
    box("o_ceil", (0, 0, 3.2), (6, 6, 0.1), wallm, O, bevel=0)
    for sd in (-1, 1): box(f"o_side{sd}", (3 * sd, 0, 1.6), (0.1, 6, 3.2), wallm, O, bevel=0)
    box("o_back", (0, -3, 1.6), (6, 0.1, 3.2), wallm, O, bevel=0)
    box("o_fl", (-2.1, 3, 1.6), (1.8, 0.15, 3.2), wallm, O, bevel=0); box("o_fr", (2.1, 3, 1.6), (1.8, 0.15, 3.2), wallm, O, bevel=0)
    box("o_fb", (0, 3, 0.45), (2.4, 0.15, 0.9), wallm, O, bevel=0); box("o_ft", (0, 3, 2.9), (2.4, 0.15, 0.6), wallm, O, bevel=0)
    box("o_desk", (0, 0, 0.95), (2.6, 1.4, 0.08), WOOD, O, bevel=0.03)
    for x in (-1.2, 1.2):
        for y in (-0.6, 0.6): box(f"o_leg{x}{y}", (x, y, 0.47), (0.08, 0.08, 0.92), WOOD, O, bevel=0)
    DOS = empty("dossier", (0, -0.1, 1.0), O)
    bpy.ops.mesh.primitive_plane_add(size=1); pp = bpy.context.object; pp.name = "dos_p"; pp.data.materials.append(img_mat("dosm", os.path.join(HERE, "dossier.png")))
    pp.parent = DOS; pp.scale = (1.05, 0.8, 1)
    STAMP = box("stamp", (0.0, -0.1, 1.06), (0.12, 0.12, 0.1), mat("stampm", (0.6, 0.1, 0.08), 0.5), O, bevel=0.02)
    GAUGE = empty("gauge", (0.85, 0.35, 1.0), O)  # little fuel gauge prop
    cyl("g_body", (0, 0, 0.06), 0.18, 0.1, IRON, GAUGE); cyl("g_face", (0, 0, 0.115), 0.16, 0.01, PAPER, GAUGE)
    NEEDLE = box("g_needle", (0.0, 0.0, 0.125), (0.02, 0.14, 0.01), REDLAMP, GAUGE, bevel=0)
    box("lamp_b", (-1.0, 0.45, 1.05), (0.25, 0.25, 0.06), IRON, O, bevel=0)
    cyl("lamp_s", (-1.0, 0.45, 1.35), 0.02, 0.6, IRON, O, verts=6)
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.18, radius2=0.06, depth=0.2, location=(-0.85, 0.3, 1.62)); lc = bpy.context.object; lc.data.materials.append(mat("lampshade", (0.15, 0.3, 0.2), 0.5)); lc.parent = O
    point("lamp_l", (-0.8, 0.2, 1.5), 40, (1, 0.85, 0.6), 0.1)
    AG = figure("agent", shirt=(0.85, 0.85, 0.82), shorts=(0.2, 0.2, 0.24), height=0.78, long_sleeves=True, long_pants=True, moustache=False, hair=(0.3, 0.3, 0.3))
    AG["root"].location = (0, 1.25, 0.0); AG["root"].rotation_euler = (0, 0, -math.pi / 2)
    box("chair", (0, 1.4, 0.5), (0.6, 0.6, 0.08), WOOD, bevel=0.02); box("chairb", (0, 1.72, 0.95), (0.6, 0.06, 0.9), WOOD, bevel=0.02)
    box("o_map", (0, -2.94, 1.9), (2.4, 0.03, 1.5), img_mat("mapm", os.path.join(HERE, "dossier.png")), O, bevel=0)
    area("o_fill", (0, -1.5, 3.0), (0, 0, 1), 150, 3, (1, 0.92, 0.8))
if SHOT == 4:
    tree_templates()
    set_sun(2, -20, energy=0.6, col=(0.55, 0.65, 1.0), sky_strength=0.05); moonlight(1.8)
    box("n_ground", (0, 0, -0.05), (4000, 4000, 0.1), SAND2, bevel=0)
    rr = random.Random(31)
    for i in range(30): house2(f"bh{i}", (rr.uniform(-90, 90), rr.uniform(25, 120), 0), rr.uniform(-0.2, 0.2), (0.82, 0.76, 0.62), True, rr, w=rr.choice((5, 6, 8)), d=5, h=rr.choice((3, 6, 9)))
    for i in range(14): palm(f"np{i}", (rr.uniform(-60, 60), rr.uniform(8, 40), 0), rr.uniform(0.9, 1.3), rr.uniform(0, 6))
    for i in range(10):
        a = math.radians(-60 + i * 13); ell(f"nm{i}", (math.sin(a) * 1500, math.cos(a) * 1300, -30), (260, 120, rr.uniform(90, 170)), MOUNT, seg=24)
    house2("home", (0, 0, 0), 0.0, (0.85, 0.8, 0.68), True, None, w=8, d=6, h=3)
    point("doorlight", (0, -4.0, 2.6), 60, (1, 0.75, 0.45), 0.3)
    stars(); ell("moon", (-520, 900, 300), (13, 13, 13), glow("moonm", (0.95, 0.95, 1.0), 3), seg=24)
    bpy.context.scene.view_settings.exposure = 0.55
    DAD = soldier("dad", s=0.95, guard=True)
    MOM = figure("mom", shirt=(0.55, 0.2, 0.25), height=0.88, dress=True, moustache=False, long_sleeves=True, hair=(0.1, 0.07, 0.05))
    KID1 = figure("kid1", shirt=(0.3, 0.5, 0.8), height=0.55, moustache=False); KID2 = figure("kid2", shirt=(0.9, 0.7, 0.2), height=0.45, moustache=False, dress=True)
    SUIT = box("suitcase", (0, 0, -900), (0.55, 0.2, 0.4), mat("suitm", (0.35, 0.2, 0.1), 0.6), bevel=0.03)
if SHOT == 5:
    tree_templates()
    set_sun(3, 70, energy=2.2, col=(1.0, 0.6, 0.45), sky_strength=0.25)
    bpy.context.scene.view_settings.exposure = 0.0
    box("m_ground", (0, 0, -0.05), (5000, 5000, 0.1), ROCKM, bevel=0)
    rr = random.Random(41)
    snow = mat("snow", (0.9, 0.92, 0.95), 0.6)
    for i in range(22):
        x = rr.uniform(-400, 400); y = rr.uniform(60, 600); h = rr.uniform(60, 180)
        ell(f"pk{i}", (x, y, -10), (rr.uniform(70, 140), rr.uniform(50, 90), h), MOUNT, seg=24)
        ell(f"sn{i}", (x, y, -10 + h * 0.72), (rr.uniform(20, 35), rr.uniform(15, 25), h * 0.3), snow, seg=16)
    for i in range(12):
        hill(f"mh{i}", (rr.uniform(-140, 140), rr.uniform(30, 90), -6), (rr.uniform(20, 40), rr.uniform(15, 25), rr.uniform(6, 14)), ROCKM if i % 2 else MOUNT, trees=14, seed=80 + i, kinds=(0,), tmin=1.0, tmax=1.8)
    for i in range(50): ell(f"mr{i}", (rr.uniform(-25, 25), rr.uniform(-10, 20), 0.3), (rr.uniform(0.3, 1.0), rr.uniform(0.3, 0.8), rr.uniform(0.2, 0.5)), ROCKM, seg=10)
    box("path", (0, 0, 0.01), (200, 1.6, 0.04), mat("pathm", (0.5, 0.42, 0.3), 0.95), bevel=0, rot=(0, 0, 0.15))
    WALK = [figure("fa", shirt=(0.4, 0.35, 0.3), height=0.92, long_sleeves=True, long_pants=True),
            figure("fb", shirt=(0.35, 0.25, 0.3), height=0.85, dress=True, moustache=False, long_sleeves=True),
            figure("fc", shirt=(0.5, 0.45, 0.35), height=0.88, long_sleeves=True, long_pants=True, hair=(0.6, 0.6, 0.6))]
    KURD = [soldier(f"kd{i}", s=0.95, guard=True) for i in range(2)]
    for i, K in enumerate(KURD): ell(f"kdh{i}", (0, 0, 0.17 * 0.95), (0.24, 0.24, 0.1), mat("turban", (0.25, 0.22, 0.2), 0.8), K["head"])
    AIR = empty("airliner")
    am = mat("airw", (0.92, 0.92, 0.9), 0.4)
    cyl("a_f", (0, 0, 0), 1.6, 26, am, AIR, rot=(0, math.pi / 2, 0), verts=24); ell("a_n", (13, 0, 0), (2.2, 1.6, 1.6), am, AIR); ell("a_t", (-13, 0, 0.3), (2.5, 1.3, 1.3), am, AIR)
    box("a_w", (0, 0, -0.4), (5, 32, 0.25), am, AIR, rot=(0, 0, 0), bevel=0.1); box("a_s", (-12, 0, 0.6), (2.5, 10, 0.2), am, AIR, bevel=0.05)
    box("a_v", (-12, 0, 3.0), (3, 0.25, 4.5), mat("airblue", (0.1, 0.2, 0.6), 0.4), AIR, rot=(0, -0.3, 0), bevel=0.05)
    for sd in (-1, 1): cyl(f"a_e{sd}", (1.5, 7 * sd, -1.4), 0.8, 3.4, am, AIR, rot=(0, math.pi / 2, 0), verts=16)
    box("a_stripe", (0, 0, 0.3), (26, 3.25, 0.25), mat("airblue2", (0.1, 0.2, 0.6), 0.4), AIR, bevel=0)
if SHOT == 7:
    desert(23, green=True)
    airfield(7, green=True, flagpole=True)
    set_sun(25, -110, energy=4.0, col=(1.0, 0.9, 0.75), sky_strength=0.18)
    M7 = mig("m7"); MA = mirage("ma"); MB = mirage("mb")
    FUEL = None
if SHOT == 8:
    desert(24)
    set_sun(5, -60, energy=3.0, col=(1.0, 0.62, 0.4), sky_strength=0.3)
    bpy.context.scene.view_settings.exposure = -0.1
    box("museum_pad", (0, 0, 0.02), (120, 60, 0.05), mat("padm", (0.5, 0.48, 0.45), 0.85), bevel=0)
    M8 = mig("m8", num="007"); fly(M8, (0, 0, 1.45), math.pi / 2)
    for i, x in enumerate((-30, 30)):
        MM = mirage(f"mm{i}"); MM["root"].location = (x, 8, 1.6); MM["root"].rotation_euler = (0, 0, math.pi / 2 + (0.3 if x < 0 else -0.3))
        for j in range(3): cyl(f"st{i}{j}", (x + (j - 1) * 2.5, 8, 0.8), 0.15, 1.6, IRON, verts=8)
    for i in range(6):
        cyl(f"ch{i}", (-12 + i * 5, -14, 0.5), 0.05, 1.0, IRON, verts=6)
    VIS = [figure(f"v{i}", shirt=[(0.8, 0.3, 0.2), (0.2, 0.4, 0.8), (0.9, 0.8, 0.3), (0.3, 0.6, 0.4)][i % 4], height=[0.9, 0.55, 0.85, 0.5][i % 4], moustache=(i % 2 == 0), dress=(i == 2)) for i in range(4)]
    QM = text3d("qmark", "?", (0, 140, -40), 30, GOLDM, rot=(math.pi / 2, 0, math.pi), extrude=1.5)


# ================================================================== shots
def gear(D, k):
    """k=1 gear down, k=0 up (fold into the belly)."""
    for o in D["gear"].children: o.hide_render = k < 0.05
    D["gear"].scale = (1, 1, max(0.05, k)); D["gear"].location = (0, 0, -0.4 * (1 - k))


def shot1(t, D):
    world_update(t)
    x = -40 + t * 60
    fly(M1, (x, 0, 12 + 0.4 * math.sin(t * 2)), 0.0, 0.03, 0.15 * math.sin(t * 1.2))
    M1["fire"].hide_render = False
    k = ease(t / D)
    look(cam, (x + lerp(10, 16, k), lerp(-15, -19, k), lerp(19, 18, k)), (x - 0.5, 0, 11.0), lens=24)


def shot2(t, D):
    world_update(t)
    gear(M2, 1); M2["fire"].hide_render = True
    for i, g in enumerate(GRD):
        g["root"].location = (-20 + (i * 2 - 1) * 6, -48, 0); g["root"].rotation_euler = (0, 0, math.pi / 2); pose_stand(g)
    run_to(PIL2, (-2, -52, 0), (-16, -43, 0), t, 1.5, 4.5, 0)
    if t > 6.0: pose_stand(PIL2, wave="R", t=t)
    k = ease(t / D)
    a = lerp(-0.9, 0.5, k); r = lerp(34, 13, k)
    r = lerp(36, 17, k)
    look(cam, (-20 + math.cos(a) * r, -40 - math.sin(a) * r, lerp(10, 3.2, k)), (lerp(-24, -17, k), -40, lerp(1.5, 1.8, k)), lens=lerp(26, 28, k))


def shot3(t, D):
    k1 = ease(t / 6.8)
    if t < 6.8:
        look(cam, vlerp((0.4, -2.6, 1.9), (0.2, -1.6, 1.7), k1), (0, 1.5, 1.2), lens=24)
    else:
        kk = ease((t - 6.8) / 1.0)
        look(cam, vlerp((0.2, -1.6, 1.7), (0.75, -0.2, 1.75), kk), vlerp((0, 1.5, 1.2), (0.85, 0.35, 1.05), kk), lens=lerp(24, 34, kk))
    pose_sit(AG)
    _, elR, _ = AG["arms"]["R"]; shR, _, _ = AG["arms"]["R"]
    shR.rotation_euler = (-0.2, -1.1, 0); elR.rotation_euler = (0, -0.4, 0)
    AG["head"].rotation_euler = (0, 0.45, 0)
    # stamp falls on the dossier at ~2.5 s
    z = 1.06 + 0.5 * (1 - ease((t - 1.8) / 0.4)) if t < 2.2 else 1.06
    STAMP.location = (-0.35, -0.1, z if t > 1.8 else 1.56)
    NEEDLE.rotation_euler = (0, 0, lerp(-1.2, 1.1, ease(t / 2.0)) if t < 7.4 else lerp(1.1, -1.25, ease((t - 7.4) / 0.6)))


def run_to(f, start, end, t, t0, dur, ph=0.0):
    k = min(1.0, max(0.0, (t - t0) / dur))
    p = Vector(start).lerp(Vector(end), k)
    f["root"].location = p
    d = Vector(end) - Vector(start)
    f["root"].rotation_euler = (0, 0, math.atan2(d.y, d.x))
    if 0 < k < 1: pose_run(f, t * 9 + ph, amp=0.6, speed_lean=0.12, bob=0.04)
    else: pose_stand(f)
    return k >= 1


def walk(f, start, end, t, t0, dur, ph=0.0):
    k = min(1.0, max(0.0, (t - t0) / dur))
    f["root"].location = Vector(start).lerp(Vector(end), k)
    d = Vector(end) - Vector(start); f["root"].rotation_euler = (0, 0, math.atan2(d.y, d.x))
    if 0 < k < 1: pose_run(f, t * 5 + ph, amp=0.3, speed_lean=0.04, bob=0.02)
    else: pose_stand(f)


def shot4(t, D):
    world_update(t)
    DAD["root"].location = (2.2, -5.0, 0); DAD["root"].rotation_euler = (0, 0, math.pi)
    pose_stand(DAD, wave="R" if 0.8 < t < 3.0 else None, t=t)
    for f, x in ((MOM, -0.5), (KID1, -1.6), (KID2, -2.4)):
        f["root"].location = (x, -4.2, 0); f["root"].rotation_euler = (0, 0, 0)
        pose_stand(f)
    SUIT.location = (-1.0, -3.9, 0.2)
    k = ease(t / D)
    look(cam, vlerp((-12, -19, 3.4), (-6.5, -12.5, 1.8), k), vlerp((2, 4, 3.0), (0.3, -4.2, 1.0), k), lens=lerp(24, 28, k))


def shot5(t, D):
    world_update(t)
    for i, f in enumerate(KURD + WALK):
        x0 = -10 + i * -2.2
        walk(f, (x0, x0 * 0.15 - 0.1 * i, 0.0), (x0 + 14, (x0 + 14) * 0.15 - 0.1 * i, 0.0), t, 0, D, i)
    AIR.location = (lerp(-120, 160, t / D), 150, 55); AIR.rotation_euler = (0, -0.06, 0)
    cx = lerp(-12, 0, t / D)
    up = 1 - ease((t - 2.6) / 1.6)
    look(cam, (cx + 9, -11, 2.4 + 1.0 * up), vlerp((cx, 0, 1.2), (AIR.location.x * 0.6, 150, 55), up), lens=24)


def shot6(t, D):
    world_update(t)
    for i, f in enumerate(TECH):
        f["root"].location = (-60 + i * 3, -26, 0); f["root"].rotation_euler = (0, 0, math.pi / 2)
        pose_stand(f, wave="R" if i == 1 and t < 2.5 else None, t=t)
    # take-off roll then climb, then a hard bank to the west (turn left toward +Y)
    if t < 2.6:
        x = -80 + 30 * t * t / 2.6; z = 1.45; yaw = 0; pitch = 0; roll = 0
        gear(M2, 1)
    else:
        tt = t - 2.6
        x = -80 + 30 * 2.6 / 2 + 30 * tt + 8 * tt * tt; z = 1.45 + 3.0 * tt * tt; pitch = min(0.28, 0.25 * tt)
        gear(M2, max(0, 1 - tt / 1.0)); yaw = 0; roll = 0
        if t > 4.2:
            b = ease((t - 4.2) / 1.6); yaw = 1.1 * b; roll = -0.9 * b * (1 - ease((t - 7.0) / 2.0)) ; pitch = 0.2
    M2["fire"].hide_render = False
    fly(M2, (x, 2.0 * max(0, t - 4.2) ** 2, z), yaw, pitch, roll)
    p = M2["root"].location
    if t < 4.0:
        look(cam, (p.x + 22, -26, 2.5), (p.x, 0, z), lens=24)
    else:
        kk = ease((t - 4.0) / 3.0)
        look(cam, vlerp((p.x + 22, -26, 2.5), (p.x - 26, p.y - 18, p.z + 4), kk), (p.x, p.y, p.z), lens=lerp(24, 26, kk))


def shot7(t, D):
    world_update(t)
    # 0-6.5 s: escort over the Israeli fields, gear drops at ~4.4 s; 6.5-11.6 s: approach and touchdown at Hatzor
    if t < 6.5:
        x = -900 + t * 70; z = 60 - t * 4
    else:
        tt = (t - 6.5) / (D - 6.5); x = -900 + 6.5 * 70 + (t - 6.5) * 55; z = max(1.45, (60 - 26) * (1 - ease(tt * 1.25)) + 1.45)
    fly(M7, (x, 0, z), 0.0, -0.05 if z > 2 else 0.0, 0.0)
    M7["fire"].hide_render = True
    gear(M7, ease((t - 4.2) / 0.8))
    off = 1 - ease((t - 7.0) / 2.5)
    fly(MA, (x - 8, -11 - 30 * (1 - off), z + 2 + 20 * (1 - off)), 0.0, 0.05 * (1 - off), 0.0)
    fly(MB, (x - 10, 11 + 30 * (1 - off), z + 3 + 24 * (1 - off)), 0.0, 0.05 * (1 - off), 0.0)
    for P in (MA, MB):
        a = ease(t / 2.0); P["root"].location.x -= 40 * (1 - a)
    k = ease(t / D)
    if t < 6.5:
        look(cam, (x + 30, -30, z + 9), (x - 5, 0, z + 1), lens=22)
    else:
        kk = ease((t - 6.5) / 2.5)
        look(cam, vlerp((x + 26, -34, z + 6), (x + 40, -30, 4.0), kk), (x - 2, 0, z + 0.5), lens=lerp(22, 26, kk))
    if t >= 7.4:  # the low landing camera passes through a dune: hide dunes near the camera
        c = cam.location
        for o in bpy.data.objects:
            if o.name.startswith("dune") or o.name.startswith("atree"):
                o.hide_render = (Vector(o.location) - c).length < max(o.dimensions) * 0.9 + 25


def shot8(t, D):
    world_update(t)
    gear(M8, 1); M8["fire"].hide_render = True
    for i, f in enumerate(VIS):
        f["root"].location = (-4 + i * 2.0, -9, 0); f["root"].rotation_euler = (0, 0, math.pi / 2)
        pose_stand(f, wave=("R" if i % 2 else None), t=t + i)
    k = ease(t / D)
    look(cam, vlerp((12, -12, 2.2), (4.5, -9, 1.6), ease(t / 4.0)) if t < 5.0 else vlerp((4.5, -9, 1.6), (7, -20, 3.5), ease((t - 5.0) / 3.0)),
         vlerp((0, 4.5, 1.1), (0, 4.0, 1.2), k) if t < 5.0 else vlerp((0, 4.0, 1.2), (0, 40, 8), ease((t - 5.0) / 3.0)), lens=lerp(26, 24, k))
    QM.location = (0, 130, lerp(-40, 34, ease((t - 5.2) / 2.0)))
    QM.rotation_euler = (math.pi / 2, 0, math.pi + 0.25 * math.sin(t * 1.5))


for o in bpy.data.objects:
    if o.type == "LIGHT" and o.data.type != "SUN":
        o.visible_camera = False; o.visible_glossy = False
FN = {1: shot1, 2: shot2, 3: shot3, 4: shot4, 5: shot5, 6: shot6, 7: shot7, 8: shot8}[SHOT]
cam.data.clip_end = 6000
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
