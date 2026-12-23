"""Render one shot of the 3D Reel 043: Operation Rooster 53, 1969 (toy-diorama look, Cycles).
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


SITE = Vector((0, -30, 0.6))
CAB = None; ANT = None; ARR = None; SOLD = []; GUARD = None
night = SHOT in (1, 5, 6, 7)
if SHOT in (1, 2, 5, 6, 7, 8):
    egypt_coast(night)
    if SHOT in (2, 5, 6):
        CAB = radar_cabin("cab", SITE)
        ANT, ARR = radar_antenna("ant", SITE + Vector((8, -4, 0)))
        tent("tentA", SITE + Vector((-9, 4, 0)), 0.3); tent("tentB", SITE + Vector((-13, -3, 0)), -0.4)
        sandbags("bags", SITE + Vector((3, -2, 0)), 9.5, 34, gap=(1.2, 1.9))
        box("gen", SITE + Vector((-3.5, -4, 0.55)), (1.4, 0.9, 1.0), OLIVE2, bevel=0.05)
        for i in range(5): cyl(f"bar{i}", SITE + Vector((-5 - (i % 3) * 0.7, -6 - (i // 3) * 0.7, 1.05)), 0.32, 0.9, BARREL, verts=14)
        for i in range(10):  # poles of a camouflage net
            pass
    if night:
        stars(); ell("moon", (-520, 900, 300), (13, 13, 13), glow("moonm", (0.95, 0.95, 1.0), 3), seg=24)
        bpy.context.scene.view_settings.exposure = 0.55
if SHOT in (7, 8):
    SY = sinai_shore()

if SHOT == 1:
    set_sun(2, -20, energy=0.6, col=(0.55, 0.65, 1.0), sky_strength=0.05); moonlight(1.8)
    H1 = heli("y1"); CAB = radar_cabin("cabL"); CBL = [cable(f"c{i}") for i in range(4)]
if SHOT == 2:
    set_sun(5, -60, energy=3.2, col=(1.0, 0.6, 0.35), sky_strength=0.3)
    bpy.context.scene.view_settings.exposure = -0.2
    GUARD = soldier("guard", guard=True); GUARD["root"].location = SITE + Vector((-5, 3, 0)); GUARD["root"].rotation_euler = (0, 0, math.pi / 2)
    point("cablight", SITE + Vector((2.5, 2, 3)), 120, (1, 0.7, 0.4), 0.5)
if SHOT == 3:
    tree_templates()
    set_sun(35, -150, energy=4.2, col=(1.0, 0.93, 0.82), sky_strength=0.16)
    hm = mat("hillgreen", (0.30, 0.36, 0.17), 0.95); hm2 = mat("hillgreen2", (0.36, 0.38, 0.2), 0.95)
    box("o_ground", (0, 0, -0.05), (2000, 2000, 0.1), mat("field", (0.42, 0.40, 0.22), 0.95), bevel=0)
    for i, (x, y, a, b, c) in enumerate(((0, 160, 120, 50, 40), (-180, 200, 100, 50, 36), (180, 190, 110, 55, 44), (-60, 320, 160, 60, 70), (140, 360, 160, 60, 80))):
        hill(f"ohill{i}", (x, y, -8), (a, b, c), hm if i % 2 else hm2, trees=90, seed=10 + i, tmin=1.8, tmax=3.0)
    rr3 = random.Random(9)
    for i in range(14): palm(f"opalm{i}", (rr3.uniform(-60, 60), rr3.uniform(12, 70), 0), rr3.uniform(0.8, 1.2), rr3.uniform(0, 6))
    for i in range(10): house2(f"oh{i}", (-50 + i * 11, 55 + (i % 3) * 6, 0), 0.0, (0.88, 0.85, 0.76), False, None, w=6, d=5, h=3)
    O = empty("office", (0, 0, 0))
    wallm = mat("offwall", (0.80, 0.78, 0.66), 0.85)
    box("o_floor", (0, 0, 0.02), (6, 6, 0.05), mat("ofloor", (0.4, 0.36, 0.3), 0.7), O, bevel=0)
    box("o_ceil", (0, 0, 3.2), (6, 6, 0.1), wallm, O, bevel=0)
    for sd in (-1, 1): box(f"o_side{sd}", (3 * sd, 0, 1.6), (0.1, 6, 3.2), wallm, O, bevel=0)
    box("o_back", (0, -3, 1.6), (6, 0.1, 3.2), wallm, O, bevel=0)
    box("o_fl", (-2.1, 3, 1.6), (1.8, 0.15, 3.2), wallm, O, bevel=0); box("o_fr", (2.1, 3, 1.6), (1.8, 0.15, 3.2), wallm, O, bevel=0)
    box("o_fb", (0, 3, 0.45), (2.4, 0.15, 0.9), wallm, O, bevel=0); box("o_ft", (0, 3, 2.9), (2.4, 0.15, 0.6), wallm, O, bevel=0)
    box("o_mull", (0, 3, 1.75), (0.06, 0.12, 1.7), WOOD, O, bevel=0)
    box("o_desk", (0, 0, 0.95), (2.6, 1.4, 0.08), WOOD, O, bevel=0.03)
    for x in (-1.2, 1.2):
        for y in (-0.6, 0.6): box(f"o_leg{x}{y}", (x, y, 0.47), (0.08, 0.08, 0.92), WOOD, O, bevel=0)
    PH = empty("photo", (0, -0.15, 1.0), O)
    bpy.ops.mesh.primitive_plane_add(size=1); pp = bpy.context.object; pp.name = "photo_p"; pp.data.materials.append(img_mat("photom", os.path.join(HERE, "photo.png")))
    pp.parent = PH; pp.scale = (1.05, 0.8, 1)
    for k, (x, y, rz) in enumerate(((-0.9, 0.25, 0.2), (0.85, 0.35, -0.3), (-0.7, -0.35, -0.1))):
        bpy.ops.mesh.primitive_plane_add(size=1); q = bpy.context.object; q.name = f"photo_x{k}"; q.data.materials.append(img_mat(f"photox{k}", os.path.join(HERE, "photo.png")))
        q.parent = O; q.location = (x, y, 0.995); q.scale = (0.7, 0.53, 1); q.rotation_euler = (0, 0, rz)
    RING = torus("ring", (0.276, -0.15 - 0.179, 1.02), 0.08, 0.008, glow("ringm", (1.0, 0.1, 0.05), 12), O)
    MAG = empty("mag", (0.5, -0.5, 1.12), O)
    torus("mag_r", (0, 0, 0), 0.12, 0.015, IRON, MAG); cyl("mag_g", (0, 0, 0), 0.115, 0.01, beam_mat((0.8, 0.9, 1.0), 0.05), MAG)
    box("mag_h", (0.22, -0.1, 0), (0.25, 0.04, 0.03), WOOD, MAG, rot=(0, 0, -0.4), bevel=0)
    box("lamp_b", (-1.0, 0.45, 1.05), (0.25, 0.25, 0.06), IRON, O, bevel=0)
    cyl("lamp_s", (-1.0, 0.45, 1.35), 0.02, 0.6, IRON, O, verts=6)
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.18, radius2=0.06, depth=0.2, location=(-0.85, 0.3, 1.62)); lc = bpy.context.object; lc.data.materials.append(mat("lampshade", (0.15, 0.3, 0.2), 0.5)); lc.parent = O
    point("lamp_l", (-0.8, 0.2, 1.5), 40, (1, 0.85, 0.6), 0.1)
    AN = soldier("analyst", s=0.78); AN["root"].location = (0, 1.25, 0.0); AN["root"].rotation_euler = (0, 0, -math.pi / 2)
    for o in bpy.data.objects:
        if o.name.startswith("analyst_helmet") or o.name.startswith("analyst_pack"): o.hide_render = True
    box("chair", (0, 1.4, 0.5), (0.6, 0.6, 0.08), WOOD, bevel=0.02); box("chairb", (0, 1.72, 0.95), (0.6, 0.06, 0.9), WOOD, bevel=0.02)
    MAP = box("o_map", (0, -2.94, 1.9), (2.4, 0.03, 1.5), img_mat("mapm", os.path.join(HERE, "photo.png")), O, bevel=0)
    area("o_fill", (0, -1.5, 3.0), (0, 0, 1), 150, 3, (1, 0.92, 0.8))
if SHOT == 4:
    tree_templates()
    set_sun(6, -40, energy=3.0, col=(1.0, 0.6, 0.35), sky_strength=0.3)
    bpy.context.scene.view_settings.exposure = -0.1
    box("af_ground", (0, 0, -0.05), (3000, 3000, 0.1), SAND2, bevel=0)
    box("runway", (0, 30, 0.02), (900, 30, 0.06), mat("asphalt", (0.16, 0.16, 0.17), 0.85), bevel=0)
    for i in range(40): box(f"rwl{i}", (-400 + i * 20, 30, 0.06), (8, 0.6, 0.02), FLAGW, bevel=0)
    box("apron", (0, -6, 0.02), (140, 30, 0.05), mat("apronm", (0.4, 0.4, 0.38), 0.85), bevel=0)
    for i, x in enumerate((-50, -20, 30, 60)):
        box(f"hng{i}", (x, -40, 3.0), (22, 18, 6), mat("hngm", (0.55, 0.52, 0.45), 0.8), bevel=0.1)
        cyl(f"hngr{i}", (x, -40, 6.0), 9.0, 22.4, mat("hngroof", (0.45, 0.46, 0.44), 0.5, metal=0.4), rot=(0, math.pi / 2, 0), verts=24)
        box(f"hngd{i}", (x, -30.9, 2.8), (16, 0.2, 5.4), mat("hngdoor", (0.1, 0.1, 0.1), 0.6), bevel=0)
    box("tower", (85, -10, 6), (4, 4, 12), CONC, bevel=0.05); box("tower_c", (85, -10, 13.2), (6, 6, 2.4), mat("towerg", (0.3, 0.5, 0.6), 0.1, emit=(0.6, 0.5, 0.3)), bevel=0.05)
    rr4 = random.Random(4)
    for i in range(22): palm(f"apalm{i}", (rr4.uniform(-120, 120), rr4.uniform(-70, -55), 0), rr4.uniform(0.9, 1.3), rr4.uniform(0, 6))
    hm = mat("hill4", (0.34, 0.36, 0.2), 0.95)
    for i, (x, y, a, b, c) in enumerate(((-150, -180, 120, 60, 45), (60, -220, 140, 60, 55), (250, -170, 110, 60, 40), (-320, -150, 110, 60, 38))):
        hill(f"ahill{i}", (x, y, -8), (a, b, c), hm, trees=60, seed=20 + i, tmin=1.8, tmax=3.0)
    JETS = []
    jm = mat("jet", (0.6, 0.55, 0.42), 0.4)
    for i in range(3):
        J = empty(f"jet{i}", (-30 + i * 11, -8, 0))
        ell(f"jf{i}", (0, 0, 1.3), (4.0, 0.6, 0.6), jm, J, seg=20)
        ell(f"jc{i}", (1.6, 0, 1.75), (1.0, 0.4, 0.35), GLASS, J)
        bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=3.2, radius2=0.2, depth=0.12, location=(0, 0, 1.15)); w = bpy.context.object; w.data.materials.append(jm); w.parent = J; w.rotation_euler = (0, 0, math.pi)
        box(f"jt{i}", (-3.4, 0, 2.3), (1.3, 0.1, 1.8), jm, J, rot=(0, -0.4, 0), bevel=0.05)
        for sd in (-1, 1):
            cyl(f"jw{i}{sd}", (-0.3, 0.9 * sd, 0.3), 0.25, 0.15, TIRE, J, rot=(math.pi / 2, 0, 0), verts=12)
            cyl(f"jb{i}{sd}", (0.1, 1.6 * sd, 0.75), 0.18, 1.8, mat("bomb", (0.25, 0.27, 0.2), 0.5), J, rot=(0, math.pi / 2, 0), verts=12)
        cyl(f"jn{i}", (1.6, 0, 0.35), 0.22, 0.14, TIRE, J, rot=(math.pi / 2, 0, 0), verts=12)
        JETS.append(J)
    HA = heli("ya"); HA["root"].location = (25, -10, 0); HA["root"].rotation_euler = (0, 0, 0.25)
    HB = heli("yb"); HB["root"].location = (44, -12, 0); HB["root"].rotation_euler = (0, 0, 0.1)
    PIL = soldier("pilot"); PIL["root"].location = (20, -4, 0); PIL["root"].rotation_euler = (0, 0, -math.pi / 2)
if SHOT == 5:
    set_sun(2, -20, energy=0.6, col=(0.55, 0.65, 1.0), sky_strength=0.05); moonlight(1.8)
    FR = [heli(f"sf{i}", frelon=True) for i in range(3)]
    for i in range(10):
        SOLD.append(soldier(f"p{i}"))
    GUARD = soldier("guard", guard=True)
    SPK = [ell(f"spk{i}", (0, 0, -900), (0.12, 0.12, 0.12), SPARK, seg=8) for i in range(3)]
    SPL = [point(f"spl{i}", (0, 0, -900), 0, (1, 0.7, 0.35), 0.05) for i in range(3)]
    point("genlight", SITE + Vector((-2, 1, 3.5)), 90, (1, 0.75, 0.45), 0.4)
if SHOT == 6:
    set_sun(2, -20, energy=0.6, col=(0.55, 0.65, 1.0), sky_strength=0.05); moonlight(1.8)
    HY1 = heli("y1"); HY2 = heli("y2")
    CBL = [cable(f"c{i}") for i in range(8)]
    for i in range(6):
        SOLD.append(soldier(f"p{i}"))
    point("genlight", SITE + Vector((-2, 1, 3.5)), 90, (1, 0.75, 0.45), 0.4)
if SHOT == 7:
    set_sun(2, -20, energy=0.7, col=(0.55, 0.65, 1.0), sky_strength=0.06); moonlight(1.8)
    H7 = heli("y1"); CAB = radar_cabin("cabL"); CBL = [cable(f"c{i}") for i in range(4)]
    WL7 = point("warnlight", (0, 0, -900), 0, (1, 0.1, 0.05), 0.3)
if SHOT == 8:
    set_sun(6, 80, energy=3.0, col=(1.0, 0.62, 0.4), sky_strength=0.3)
    bpy.context.scene.view_settings.exposure = -0.1
    CAB = radar_cabin("cab8", (4, SY + 10, 0.6)); CAB.rotation_euler = (0, 0, 0.3)
    H8 = heli("y1"); H8["root"].location = (-6, SY + 22, 0.6); H8["root"].rotation_euler = (0, 0, -0.5)
    for i in range(8): SOLD.append(soldier(f"p{i}"))
    QM = text3d("qmark", "?", (0, SY + 120, -40), 26, GOLDM, rot=(math.pi / 2, 0, math.pi), extrude=1.5)


# ================================================================== shots
def hang(H, CBL, load, drop=8.0, sway=0.0, t=0.0):
    """Hang the 4-ton van 'drop' metres under the helicopter hook on four cables."""
    R = H["root"]; bpy.context.view_layer.update()
    hk = R.matrix_world @ H["hook"]
    load.location = (hk.x + sway * math.sin(t * 1.3), hk.y + sway * 0.5 * math.cos(t * 1.1), hk.z - drop)
    load.rotation_euler = (0.04 * sway * math.sin(t * 1.3), 0.04 * sway * math.cos(t * 1.1), R.rotation_euler.z)
    bpy.context.view_layer.update()
    for i, (x, y) in enumerate(((-1.4, -0.7), (1.4, -0.7), (-1.4, 0.7), (1.4, 0.7))):
        p = load.matrix_world @ Vector((x, y, 2.66))
        set_cable(CBL[i], hk, p)


def shot1(t, D):
    world_update(t, wave=0.6)
    R = H1["root"]; R.location = (-10 + t * 7, 60, 22 + 0.3 * math.sin(t * 2)); R.rotation_euler = (0, 0.06, 0)
    spin(H1, t); hang(H1, CBL, CAB, 8.5, 0.6, t)
    k = ease(t / D)
    look(cam, vlerp((R.location.x + 14, 38, 9), (R.location.x + 9, 42, 10.5), k), (R.location.x - 1, 60, 16), lens=22)


def shot2(t, D):
    world_update(t)
    ARR.rotation_euler = (0, 0, t * 0.9)
    pose_stand(GUARD); GUARD["head"].rotation_euler = (0, 0, 0.5 * math.sin(t * 0.7))
    k = ease(t / D)
    look(cam, vlerp((60, 40, 34), (17, -10, 7.5), k), vlerp((0, -10, 2), (1, -31, 2.0), k), lens=lerp(24, 28, k))


def shot3(t, D):
    k1 = ease(t / 4.0)
    if t < 4.0:
        look(cam, vlerp((0.4, -2.6, 1.9), (0.2, -1.8, 1.75), k1), (0, 2, 1.25), lens=24)
    else:
        kk = ease((t - 4.0) / 1.6)
        look(cam, vlerp((0.2, -1.8, 1.75), (0.28, -0.42, 1.55), kk), vlerp((0, 2, 1.25), (0.276, -0.33, 1.0), kk), lens=lerp(24, 32, kk))
    pose_sit(AN)
    _, elR, _ = AN["arms"]["R"]; shR, _, _ = AN["arms"]["R"]
    shR.rotation_euler = (-0.2, -1.1, 0); elR.rotation_euler = (0, -0.4, 0)
    AN["head"].rotation_euler = (0, 0.45, 0)
    MAG.location = (lerp(0.5, 0.29, ease((t - 1.0) / 2.5)) - 0.45 * ease((t - 3.8) / 1.2), lerp(-0.5, -0.33, ease((t - 1.0) / 2.5)) + 0.25 * ease((t - 3.8) / 1.2), 1.12)
    PT = 5.76
    s = pop((t - PT) / 0.5); RING.scale = (s, s, s); RING.hide_render = t < PT


def shot4(t, D):
    for H in (HA, HB): spin(H, t, 0.25 if t > 3.4 else 0.0)
    pose_stand(PIL, wave="R" if t > 3.6 else None, t=t)
    if t < 3.4:
        k = ease(t / 3.4)
        look(cam, vlerp((-21, 9, 2.6), (-17, 8, 2.8), k), vlerp((-21, -8, 1.3), (-18, -8, 1.3), k), lens=28)
    else:
        kk = ease((t - 3.4) / 1.4)
        look(cam, vlerp((-17, 8, 2.8), (32, 12, 4.5), kk), vlerp((-18, -8, 1.3), (34, -11, 2.2), kk), lens=lerp(28, 26, kk))


def run_to(f, start, end, t, t0, dur, ph=0.0):
    k = min(1.0, max(0.0, (t - t0) / dur))
    p = Vector(start).lerp(Vector(end), k)
    f["root"].location = p
    d = Vector(end) - Vector(start)
    f["root"].rotation_euler = (0, 0, math.atan2(d.y, d.x))
    if 0 < k < 1: pose_run(f, t * 9 + ph, amp=0.6, speed_lean=0.12, bob=0.04)
    else: pose_stand(f)
    return k >= 1


LZ = [SITE + Vector((-34, -22, 0)), SITE + Vector((-24, -34, 0)), SITE + Vector((-44, -36, 0))]
def shot5(t, D):
    world_update(t)
    ARR.rotation_euler = (0, 0, 0.6)
    for i, H in enumerate(FR):
        spin(H, t)
        z = max(0.0, 25 * (1 - ease((t - i * 0.4) / 3.2)))
        H["root"].location = (LZ[i].x - z * 1.2, LZ[i].y, LZ[i].z + z); H["root"].rotation_euler = (0, 0, 0.6)
    # paratroopers run from the helicopters to the van, then work on it
    for i, f in enumerate(SOLD):
        st = LZ[i % 3] + Vector((2.5, 1.5 + (i // 3) * 0.6, 0))
        en = SITE + Vector((math.cos(i * 0.63) * 3.2, math.sin(i * 0.63) * 2.6, 0))
        if t < 3.2 + i * 0.08: f["root"].location = (0, 0, -900); continue
        arrived = run_to(f, st, en, t, 3.2 + i * 0.08, 2.6, i)
        if arrived:
            d = SITE - Vector(f["root"].location); f["root"].rotation_euler = (0, 0, math.atan2(d.y, d.x))
            sh, el, _ = f["arms"]["R"]; sh.rotation_euler = (0, -1.3 + 0.3 * math.sin(t * 8 + i), 0); el.rotation_euler = (0, -0.5, 0)
    GUARD["root"].location = SITE + Vector((-6, 5, 0)); GUARD["root"].rotation_euler = (0, 0, -0.6)
    if t < 4.3:
        pose_stand(GUARD)
    else:
        pose_stand(GUARD)
        for key, sg in (("L", 1), ("R", -1)):
            sh, el, _ = GUARD["arms"][key]; sh.rotation_euler = (2.8 * sg, 0, 0); el.rotation_euler = (0.3 * sg, 0, 0)
    for i, (S, L) in enumerate(zip(SPK, SPL)):
        on = t > 6.0 and (int(t * 12 + i * 5) % 3 != 0)
        p = SITE + Vector(((-1.0, 0.8, 1.2)[i], (1.05, -1.05, 1.05)[i], (0.8, 1.4, 2.2)[i]))
        S.location = p if on else (0, 0, -900); L.location = p; L.data.energy = 60 if on else 0
    if t < 5.6:
        k = ease(t / 5.6)
        look(cam, vlerp((-12, 6, 6), (-4, 10, 4.2), k), vlerp((-36, -30, 6), (-4, -30, 1.8), ease((t - 1.5) / 4.0)), lens=24)
    else:
        kk = ease((t - 5.6) / 3.0)
        look(cam, vlerp((-4, 10, 4.2), (4.5, -18, 3.0), kk), vlerp((-4, -30, 1.8), (0, -30, 1.6), kk), lens=lerp(24, 28, kk))


def shot6(t, D):
    world_update(t)
    for H in (HY1, HY2): spin(H, t)
    lift = ease((t - 3.8) / 3.2) * 9.0
    wob = 0.0 if t < 7.0 else 0.25 * math.sin(t * 7)
    HY1["root"].location = (SITE.x - 0.3, SITE.y, SITE.z + 13 + lift + 2.5 * (1 - ease(t / 3.0)))
    HY1["root"].rotation_euler = (wob * 0.1, 0.04, 0)
    HY2["root"].location = (SITE.x + 7.7, SITE.y - 4 - 6 * ease((t - 3.8) / 3.2), SITE.z + 15 + lift * 1.1 + 3 * (1 - ease(t / 3.0)))
    hk1 = HY1["root"].matrix_world @ HY1["hook"]; bpy.context.view_layer.update()
    hk1 = HY1["root"].matrix_world @ HY1["hook"]; hk2 = HY2["root"].matrix_world @ HY2["hook"]
    CAB.location = (SITE.x, SITE.y, SITE.z + max(0.0, lift - 0.3) + wob * 0.3)
    CAB.rotation_euler = (wob * 0.15, 0, 0)
    ANT.location = (SITE.x + 8, SITE.y - 4 - 6 * ease((t - 3.8) / 3.2), SITE.z + max(0.0, lift * 1.1 - 0.3))
    ARR.rotation_euler = (0, 0, 0.0)
    bpy.context.view_layer.update()
    for i, (x, y) in enumerate(((-1.4, -0.7), (1.4, -0.7), (-1.4, 0.7), (1.4, 0.7))):
        set_cable(CBL[i], hk1, CAB.matrix_world @ Vector((x, y, 2.66)))
        set_cable(CBL[4 + i], hk2, ANT.matrix_world @ Vector((x * 0.9, y * 0.9, 1.0)))
    for i, f in enumerate(SOLD):
        a = i * 1.05
        f["root"].location = SITE + Vector((math.cos(a) * 6.5, math.sin(a) * 5.5 + 2, 0)); f["root"].rotation_euler = (0, 0, a + math.pi)
        pose_stand(f, wave="R" if (i % 2 == 0 and t > 6) else None, t=t + i)
        f["head"].rotation_euler = (0, -0.5, 0)
    if t < 7.0:
        k = ease(t / 7.0)
        look(cam, vlerp((14, -14, 2.0), (12, -16, 2.4), k), vlerp((0, -30, 6), (2, -31, 12), k), lens=22)
    else:
        kk = ease((t - 7.0) / 2.5)
        look(cam, vlerp((12, -16, 2.4), (9.5, -21, 8.5), kk), vlerp((2, -31, 12), (0, -30, CAB.location.z + 4.5), kk), lens=lerp(22, 26, kk))


def shot7(t, D):
    world_update(t, wave=0.6)
    R = H7["root"]
    k = ease(t / 7.2)
    if t <= 7.2:
        x = 3 * math.sin(t * 0.7); y = lerp(250, SY + 8, k); z = lerp(24, 8.4, ease(t / 7.2))
    else:
        kk = ease((t - 7.2) / 1.9)
        x = 3 * math.sin(7.2 * 0.7) - 9 * kk; y = SY + 8; z = lerp(8.4, 0.6, kk)
    R.location = (x, y, z); R.rotation_euler = (0.05 * math.sin(t * 3) if 2.4 < t < 6 else 0, 0.08 * (1 - ease((t - 7.2) / 1.0)), math.pi / 2)
    spin(H7, t)
    if t <= 7.2:
        hang(H7, CBL, CAB, 8.5, 0.8 * (1 - ease((t - 5.5) / 1.7)), t)
    else:
        for c in CBL: c.hide_render = True
    on = 2.4 < t < 7.5 and int(t * 4) % 2 == 0
    WARN.node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"].default_value = 25.0 if on else 0.0
    WL7.location = R.matrix_world @ Vector((4.6, 0, 2.6)); WL7.data.energy = 80 if on else 0
    cx = 3 * math.sin(min(t, 7.2) * 0.7)
    look(cam, (cx + 24 - 4 * k, R.location.y - 12 if t <= 7.2 else SY - 6, max(3.0, (z if t <= 7.2 else 8.4) - 5)), (cx - (4 * ease((t - 7.2) / 1.9) if t > 7.2 else 0), (R.location.y if t <= 7.2 else SY + 8), max(2.0, (z if t <= 7.2 else 8.4) - 4.5)), lens=24)


def shot8(t, D):
    world_update(t)
    spin(H8, t, max(0.0, 0.3 - t * 0.05))
    for i, f in enumerate(SOLD):
        f["root"].location = (CAB.location.x + 4 + (i % 4) * 1.4 - 2, CAB.location.y - 4 - (i // 4) * 1.3, 0.6)
        f["root"].rotation_euler = (0, 0, -math.pi / 2 + 0.2 * (i - 4) * 0.2 + math.pi)
        pose_stand(f, wave="R" if i % 2 else "L", t=t + i * 0.4)
        f["body"].location.z = f["s"] * 0.92 + 0.05 * abs(math.sin(t * 6 + i))
    k = ease(t / D)
    look(cam, vlerp((18, SY - 14, 3.0), (8, SY - 22, 9.0), k), vlerp((2, SY + 10, 2.0), (0, SY + 60, 12), ease((t - 2.5) / 4.0)), lens=lerp(24, 22, k))
    QM.location = (0, SY + 110, lerp(-40, 38, ease((t - 3.8) / 2.0)))
    QM.rotation_euler = (math.pi / 2, 0, math.pi + 0.25 * math.sin(t * 1.5))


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
