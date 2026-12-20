"""Render one shot of the 3D Reel 039 'Houdini's secret code' (toy-diorama look, Cycles).
usage: python3.11 shots.py -- SHOT OUTDIR [fps] [preview]"""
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
def hide(o): o.location = (0, 0, -80)


# ------------------------------------------------------------ sky / light
def set_day(elev=30, rot=-50, energy=4.5, strength=0.16):
    sun.rotation_euler = Euler((math.radians(90 - elev), 0, math.radians(rot)))
    sun.data.energy = energy; sun.data.color = (1.0, 0.9, 0.78)
    for n in bpy.context.scene.world.node_tree.nodes:
        if n.type == "TEX_SKY": n.sun_elevation = math.radians(elev); n.sun_rotation = math.radians(rot + 90)
        if n.type == "BACKGROUND": n.inputs[1].default_value = strength


def set_night(moon_energy=0.9, sky=(0.012, 0.02, 0.06), strength=1.0):
    w = bpy.context.scene.world; N = w.node_tree.nodes; L = w.node_tree.links
    bg = N.get("Background")
    for l in list(bg.inputs[0].links): L.remove(l)
    # vertical gradient: deep navy up top, a faint violet glow at the horizon
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sep.inputs[0])
    ramp = N.new("ShaderNodeValToRGB"); L.new(sep.outputs["Z"], ramp.inputs[0])
    ramp.color_ramp.elements[0].position = 0.48; ramp.color_ramp.elements[0].color = (0.10, 0.07, 0.16, 1)
    ramp.color_ramp.elements[1].position = 0.62; ramp.color_ramp.elements[1].color = (*sky, 1)
    L.new(ramp.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = strength
    sun.rotation_euler = Euler((math.radians(55), 0, math.radians(-140)))
    sun.data.energy = moon_energy; sun.data.color = (0.6, 0.7, 1.0)


def stars(n=160, R=420, seed=1):
    rng = random.Random(seed); sm = mat("star", (1, 1, 1), 0.5, emit=(1, 0.97, 0.9))
    for i in range(n):
        th = rng.uniform(-1.3, 1.3); ph = rng.uniform(0.12, 1.1)
        r = rng.uniform(0.5, 1.3)
        ell(f"star{i}", (R * math.cos(th) * math.cos(ph), R * math.sin(th) * math.cos(ph), R * math.sin(ph)), (r, r, r), sm, seg=6, smooth=False)


def moon(loc=(380, 90, 160), r=16):
    ell("moon", loc, (r, r, r), mat("moon", (1, 0.97, 0.85), 0.5, emit=(1, 0.95, 0.8)), seg=24)


def lit_mat(name, wall, lit=True):
    """Building facade: brick pattern = rows of windows, some glowing at night."""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name)
    try: m.use_nodes = True
    except Exception: pass
    N = m.node_tree.nodes; L = m.node_tree.links; b = N.get("Principled BSDF")
    tc = N.new("ShaderNodeTexCoord")
    sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0])
    ad = N.new("ShaderNodeMath"); ad.operation = "ADD"; L.new(sp.outputs["X"], ad.inputs[0]); L.new(sp.outputs["Y"], ad.inputs[1])
    cb = N.new("ShaderNodeCombineXYZ"); L.new(ad.outputs[0], cb.inputs["X"]); L.new(sp.outputs["Z"], cb.inputs["Y"])
    br = N.new("ShaderNodeTexBrick"); L.new(cb.outputs[0], br.inputs["Vector"])
    br.inputs["Bias"].default_value = -0.2 if lit else 0.0
    br.inputs["Scale"].default_value = 0.4; br.inputs["Mortar Size"].default_value = 0.35
    br.inputs["Brick Width"].default_value = 0.9; br.inputs["Row Height"].default_value = 1.1
    br.offset = 0.0
    br.inputs["Color1"].default_value = (1.0, 0.75, 0.35, 1) if lit else (0.25, 0.3, 0.38, 1)
    br.inputs["Color2"].default_value = (0.05, 0.05, 0.06, 1) if lit else (0.2, 0.25, 0.3, 1)
    br.inputs["Mortar"].default_value = (*wall, 1)
    L.new(br.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.8
    if lit:
        L.new(br.outputs["Color"], b.inputs["Emission Color"])
        mr = N.new("ShaderNodeMath"); mr.operation = "SUBTRACT"; L.new(br.outputs["Fac"], mr.inputs[0]); mr.inputs[1].default_value = 0.0
        inv = N.new("ShaderNodeMath"); inv.operation = "MULTIPLY"; L.new(mr.outputs[0], inv.inputs[0]); inv.inputs[1].default_value = 0.0
        b.inputs["Emission Strength"].default_value = 2.2
        # mortar (fac=1) should not glow: emission colour of mortar is the wall colour, dark enough
    MATS[name] = m
    return m


def skyline(x0, x1, y0, y1, seed=2, lit=True, n=40, hmin=8, hmax=40):
    rng = random.Random(seed)
    walls = [(0.12, 0.1, 0.1), (0.16, 0.13, 0.12), (0.1, 0.1, 0.13)] if lit else [(0.75, 0.68, 0.58), (0.62, 0.55, 0.5), (0.8, 0.76, 0.7)]
    ms = [lit_mat(f"fac{lit}{i}", walls[i], lit) for i in range(3)]
    for i in range(n):
        x = rng.uniform(x0, x1); y = rng.uniform(y0, y1); h = rng.uniform(hmin, hmax); w = rng.uniform(5, 11)
        box(f"bld{seed}_{i}", (x, y, h / 2), (w, w, h), ms[i % 3], bevel=0); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        if rng.random() < 0.25:
            box(f"bldt{seed}_{i}", (x, y, h + 2), (w * 0.5, w * 0.5, 4), ms[(i + 1) % 3], bevel=0); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)


def hills(x0, x1, ycen, spread, seed=5, col=(0.08, 0.1, 0.07), n=10, zs=(14, 30)):
    rng = random.Random(seed); hm = mat("hill%s" % str(col), col, 0.95)
    for i in range(n):
        ell(f"hill{seed}_{i}", (rng.uniform(x0, x1), ycen + rng.uniform(-spread, spread), -8), (rng.uniform(35, 70), rng.uniform(35, 60), rng.uniform(*zs)), hm, seg=24)


def treeline(x0, x1, y0, y1, n, seed=4, s=(0.9, 1.6)):
    rng = random.Random(seed)
    for i in range(n):
        tree(f"tr{seed}_{i}", (rng.uniform(x0, x1), rng.uniform(y0, y1), 0), rng.uniform(*s), rng=rng)


def flat_ground(col, size=3000, name="floor"):
    bpy.ops.mesh.primitive_plane_add(size=size); g = bpy.context.object; g.name = name
    g.data.materials.append(mat(name + "m", col, 0.9)); return g


def plight(name, loc, energy, col=(1.0, 0.7, 0.4), r=0.1):
    bpy.ops.object.light_add(type="POINT", location=loc); o = bpy.context.object; o.name = name
    o.data.energy = energy; o.data.color = col; o.data.shadow_soft_size = r
    return o


def room(xw=4.0, yl=-3.2, floorc=(0.32, 0.2, 0.12), wallc=(0.45, 0.3, 0.25), win=(-1.1, 1.1, 1.0, 2.6), side=True):
    """Floor + back wall at x=xw with a window hole (y0,y1,z0,z1) + left side wall. Outside = whatever is built beyond x=xw."""
    fm = mat("floorm", floorc, 0.6); wm = mat("wallm", wallc, 0.9); tr = mat("trim", (0.25, 0.14, 0.08), 0.6)
    box("rfloor", (0, 0, -0.05), (xw * 2 + 6, 12, 0.1), fm, bevel=0)
    y0, y1, z0, z1 = win; H = 3.6
    box("wl", (xw, (yl - 6 + y0) / 2 - 1.5, H / 2), (0.2, (y0 - yl + 9), H), wm, bevel=0)
    box("wr", (xw, (y1 + 6) / 2, H / 2), (0.2, 6 - y1, H), wm, bevel=0)
    box("wb", (xw, (y0 + y1) / 2, z0 / 2), (0.2, y1 - y0, z0), wm, bevel=0)
    box("wt", (xw, (y0 + y1) / 2, (z1 + H) / 2), (0.2, y1 - y0, H - z1), wm, bevel=0)
    for z in (z0, z1): box(f"sill{z}", (xw - 0.08, (y0 + y1) / 2, z), (0.16, y1 - y0 + 0.2, 0.08), tr, bevel=0)
    for y in (y0, y1, (y0 + y1) / 2): box(f"mull{y}", (xw - 0.05, y, (z0 + z1) / 2), (0.08, 0.06, z1 - z0), tr, bevel=0)
    box("mullh", (xw - 0.05, (y0 + y1) / 2, (z0 + z1) / 2), (0.08, y1 - y0, 0.05), tr, bevel=0)
    if side: box("wside", (xw / 2 - 2, yl, H / 2), (xw + 6, 0.2, H), wm, bevel=0)
    box("skirt", (xw - 0.12, 0, 0.1), (0.04, 12, 0.2), tr, bevel=0)
    # outside ground beyond the window
    bpy.ops.mesh.primitive_plane_add(size=2000, location=(xw + 1000, 0, -0.3)); g = bpy.context.object
    g.data.materials.append(mat("outg", (0.05, 0.08, 0.04), 0.95))


# ------------------------------------------------------------ characters
BLACK = (0.03, 0.03, 0.035)
def houdini(name="hou", s=1.0):
    f = figure(name, skin="light", shirt=BLACK, shorts=BLACK, hair=(0.06, 0.04, 0.03), height=s, moustache=False,
               long_sleeves=True, long_pants=True, socks=BLACK, shoes=(0.02, 0.02, 0.02))
    box(name + "_shirtf", (0.165 * s, 0, 0.45 * s), (0.03 * s, 0.13 * s, 0.32 * s), mat("whiteshirt", (0.95, 0.95, 0.92), 0.5), f["body"], bevel=0.01)
    ell(name + "_bow", (0.215 * s, 0, 0.62 * s), (0.03 * s, 0.09 * s, 0.035 * s), mat("bowtie", (0.02, 0.02, 0.02), 0.4), f["body"])
    return f


def bess(name="bess", s=0.9, col=(0.45, 0.05, 0.1)):
    f = figure(name, skin="pale", shirt=col, shorts=col, hair=(0.1, 0.06, 0.03), height=s, moustache=False, dress=True, long_sleeves=True)
    for sd in (-1, 1):
        ell(name + f"_curl{sd}", (-0.02 * s, 0.17 * sd * s, -0.02 * s), (0.1 * s, 0.07 * s, 0.12 * s), mat(name + "_hair", (0.1, 0.06, 0.03), 0.6), f["head"])
    ell(name + "_pearl", (0.17 * s, 0, 0.6 * s), (0.06 * s, 0.17 * s, 0.03 * s), mat("pearl", (0.95, 0.93, 0.88), 0.2), f["body"])
    return f


def rabbi(name="rabbi"):
    f = figure(name, skin="light", shirt=BLACK, shorts=BLACK, hair=(0.08, 0.06, 0.05), height=1.05, moustache=True,
               long_sleeves=True, long_pants=True, socks=BLACK, hat="bowler", shoes=(0.02, 0.02, 0.02))
    s = 1.05
    ell(name + "_beard", (0.13 * s, 0, -0.17 * s), (0.12 * s, 0.15 * s, 0.17 * s), mat(name + "_hair", (0.08, 0.06, 0.05), 0.6), f["head"])
    ell(name + "_coat", (0, 0, -0.1 * s), (0.27 * s, 0.31 * s, 0.6 * s), mat("coat", (0.05, 0.05, 0.06), 0.8), f["body"])
    return f


def chain(name, n=10, r=0.06, parent=None):
    cm = mat("chain", (0.7, 0.7, 0.72), 0.25, metal=1.0); out = []
    for i in range(n):
        out.append(torus(f"{name}{i}", (0, 0, 0), r, r * 0.25, cm, parent, rot=(0, 0, (i % 2) * math.pi / 2)))
    return out


def simple_person(name, loc, rng, seated=True):
    R = empty(name, loc)
    col = rng.choice([(0.1, 0.1, 0.14), (0.3, 0.08, 0.08), (0.15, 0.18, 0.25), (0.25, 0.2, 0.12), (0.4, 0.35, 0.3)])
    z = 0.45 if seated else 0.9
    ell(name + "_b", (0, 0, z + 0.3), (0.2, 0.25, 0.33), mat("pp%s" % str(col), col, 0.8), R, seg=12)
    hd = ell(name + "_h", (0, 0, z + 0.78), (0.15, 0.15, 0.17), mat("skin_pp", SKIN[rng.choice(["light", "tan", "pale"])], 0.5), R, seg=12)
    if rng.random() < 0.6:
        hm = mat("pphat", (0.06, 0.06, 0.07), 0.6)
        cyl(name + "_hb", (0, 0, z + 0.9), 0.2, 0.02, hm, R, verts=12); cyl(name + "_hc", (0, 0, z + 0.98), 0.12, 0.14, hm, R, verts=12)
    return R


def candle(name, loc, s=1.0, parent=None, light=True):
    R = empty(name, loc, parent)
    cyl(name + "_wax", (0, 0, 0.12 * s), 0.04 * s, 0.24 * s, mat("wax", (0.95, 0.92, 0.82), 0.5), R, verts=16)
    fl = ell(name + "_fl", (0, 0, 0.29 * s), (0.022 * s, 0.022 * s, 0.05 * s), mat("flame", (1, 0.7, 0.3), 0.5, emit=(1, 0.6, 0.2)), R, seg=10)
    pl = plight(name + "_pl", (0, 0, 0.36 * s), 6 * s, r=0.03) if light else None
    if pl: pl.parent = R
    return dict(root=R, fl=fl, pl=pl)


def flicker(c, t, k=1.0, seed=0):
    f = 1 + 0.12 * math.sin(t * 23 + seed) + 0.08 * math.sin(t * 37 + seed * 2)
    c["fl"].scale = (0.022 * f * k + 1e-4, 0.022 * f * k + 1e-4, 0.05 * f * k + 1e-4)
    if c["pl"]: c["pl"].data.energy = 6 * f * k


def pumpkin(name, loc, s=0.35):
    R = empty(name, loc)
    ell(name + "_p", (0, 0, s * 0.8), (s, s, s * 0.8), mat("pumpkin", (0.9, 0.38, 0.05), 0.6, emit=(0.5, 0.15, 0.0)), R, seg=16)
    cyl(name + "_st", (0, 0, s * 1.65), s * 0.08, s * 0.3, mat("stem", (0.2, 0.3, 0.1), 0.8), R, verts=8)
    for sd in (-1, 1):
        ell(name + f"_eye{sd}", (-s * 0.92, s * 0.35 * sd, s * 0.95), (0.05 * s, 0.14 * s, 0.14 * s), mat("pkglow", (1, 0.8, 0.2), 0.5, emit=(1, 0.75, 0.2)), R, seg=8)
    ell(name + "_mouth", (-s * 0.95, 0, s * 0.55), (0.05 * s, 0.42 * s, 0.1 * s), mat("pkglow", (1, 0.8, 0.2), 0.5, emit=(1, 0.75, 0.2)), R, seg=8)
    return R


def text3d(name, txt, loc, size, m, rot=(math.pi / 2, 0, -math.pi / 2), extrude=0.04):
    bpy.ops.object.text_add(location=loc); o = bpy.context.object; o.name = name
    o.data.body = txt; o.data.size = size; o.data.extrude = extrude; o.data.align_x = "CENTER"; o.data.align_y = "CENTER"
    o.rotation_euler = rot; o.data.materials.append(m)
    return o


def ring(name, loc, s=1.0):
    R = empty(name, loc)
    torus(name + "_band", (0, 0, 0), 0.5 * s, 0.09 * s, mat("goldring", (1.0, 0.72, 0.25), 0.18, metal=1.0), R, rot=(math.pi / 2, 0, 0))
    return R


GOLDM = mat("goldglow", (1.0, 0.75, 0.25), 0.3, metal=0.6, emit=(1.0, 0.6, 0.15))
PAPER = mat("paper", (0.95, 0.92, 0.84), 0.6)
WOOD = mat("wood", (0.38, 0.2, 0.09), 0.55)
CLOTH = mat("cloth", (0.3, 0.05, 0.08), 0.85)

# ------------------------------------------------------------------ build per shot
rng = random.Random(SHOT * 7)
if SHOT == 1:
    set_night(); stars(); moon((300, 120, 120), 13)
    flat_ground((0.05, 0.05, 0.06), name="street")
    box("sidewalk", (6, 0, 0.05), (14, 40, 0.1), mat("pave", (0.18, 0.17, 0.17), 0.8), bevel=0)
    skyline(40, 140, -70, 70, seed=2, n=45)
    hills(180, 320, 0, 160, seed=3, col=(0.03, 0.04, 0.05))
    for i, y in enumerate((-6, 6)):
        cyl(f"lamp{i}", (8, y, 1.8), 0.06, 3.6, mat("iron", (0.1, 0.1, 0.1), 0.4, metal=0.8))
        ell(f"lampg{i}", (8, y, 3.7), (0.22, 0.22, 0.28), mat("lampg", (1, 0.85, 0.5), 0.3, emit=(1, 0.75, 0.4)))
        plight(f"lampl{i}", (7.6, y, 3.5), 220, r=0.3)
    HOU = houdini("hou"); BES = bess("bess")
    CH = chain("ch", 14, 0.07)
    ENV = empty("env", (0, 0, -80)); box("envb", (0, 0, 0), (0.04, 0.5, 0.34), GOLDM, ENV, bevel=0.01)
    box("envs", (-0.025, 0, 0), (0.01, 0.12, 0.12), mat("seal", (0.7, 0.05, 0.05), 0.4), ENV, bevel=0)
    ENVL = plight("envl", (0, 0, -80), 60, (1, 0.7, 0.3), 0.2)
if SHOT == 2:
    set_day(34, -40, 4.5, 0.17); ground(4000)
    for sd in (-1, 1):
        for i in range(10):
            house(f"hs{sd}_{i}", (-6 + i * 5.2, sd * 7.5, 0), sd * math.pi / 2 + math.pi / 2,
                  rng.choice([(0.88, 0.8, 0.62), (0.85, 0.68, 0.55), (0.78, 0.8, 0.72), (0.9, 0.86, 0.76)]))
    # synagogue with a green dome at the end of the street
    SM = mat("syn", (0.86, 0.78, 0.62), 0.8)
    box("syn_b", (58, 0, 4), (8, 12, 8), SM, bevel=0.1)
    ell("syn_dome", (58, 0, 8.2), (3.4, 3.4, 3.0), mat("dome", (0.25, 0.5, 0.42), 0.4, metal=0.3), seg=32)
    for sd in (-1, 1):
        cyl(f"syn_tw{sd}", (56, 6.5 * sd, 6), 1.1, 12, SM, verts=16)
        ell(f"syn_twd{sd}", (56, 6.5 * sd, 12.3), (1.2, 1.2, 1.4), mat("dome", (0.25, 0.5, 0.42), 0.4, metal=0.3), seg=16)
    box("syn_door", (53.95, 0, 1.6), (0.1, 2, 3.2), mat("door", (0.35, 0.2, 0.1), 0.6), bevel=0)
    for z in (5.2,):
        for dy in (-3, 0, 3):
            ell(f"syn_win{dy}", (53.98, dy, z), (0.05, 0.6, 1.0), mat("stained", (0.2, 0.35, 0.7), 0.2), seg=12)
    treeline(-10, 70, 14, 40, 28, seed=2); treeline(-10, 70, -40, -14, 28, seed=3)
    hills(40, 260, 0, 150, seed=4, col=(0.22, 0.32, 0.14))
    RAB = rabbi("rab"); BOY = figure("boy", skin="light", shirt=(0.6, 0.62, 0.7), shorts=(0.15, 0.12, 0.1), hair=(0.12, 0.08, 0.05), height=0.6, moustache=False,
                                   long_sleeves=True, socks=(0.8, 0.8, 0.8))
    cyl("boy_cap", (0, 0, 0.2 * 0.6), 0.15, 0.06, mat("kippa", (0.05, 0.05, 0.25), 0.6), BOY["head"])
    BOOK = box("book", (0, 0, -80), (0.06, 0.32, 0.4), mat("bookc", (0.35, 0.08, 0.06), 0.6), bevel=0.01)
if SHOT == 3:
    set_day(24, -60, 4.6, 0.18)
    WAT = bpy.ops.mesh.primitive_plane_add(size=3000, location=(0, 0, -0.4)); W_ = bpy.context.object
    wm = bpy.data.materials.new("water"); wm.use_nodes = True
    bb = wm.node_tree.nodes.get("Principled BSDF"); bb.inputs["Base Color"].default_value = (0.05, 0.18, 0.24, 1); bb.inputs["Roughness"].default_value = 0.08
    tcn = wm.node_tree.nodes.new("ShaderNodeTexCoord"); mp = wm.node_tree.nodes.new("ShaderNodeMapping")
    wm.node_tree.links.new(tcn.outputs["Object"], mp.inputs["Vector"])
    nz = wm.node_tree.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.4; wm.node_tree.links.new(mp.outputs[0], nz.inputs["Vector"])
    bp = wm.node_tree.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.3
    wm.node_tree.links.new(nz.outputs["Fac"], bp.inputs["Height"]); wm.node_tree.links.new(bp.outputs["Normal"], bb.inputs["Normal"])
    W_.data.materials.append(wm); WMAP = mp
    # pier with crowd
    box("pier", (-2, -4.5, 0.4), (14, 3.6, 0.3), WOOD, bevel=0.02)
    for x in range(-8, 6, 2):
        for y in (-6.1, -2.9): cyl(f"pile{x}{y}", (x, y, -0.2), 0.12, 1.5, WOOD, verts=8)
    CROWD = [simple_person(f"cr{i}", (-6 + i * 1.1 + rng.uniform(-0.2, 0.2), -5.0 + rng.uniform(-0.6, 0.6), 0.55), rng, seated=False) for i in range(10)]
    # crane arm + crate
    cyl("crane_post", (3.5, -3.6, 2.6), 0.15, 4.4, mat("iron", (0.1, 0.1, 0.1), 0.4, metal=0.8), verts=10)
    box("crane_arm", (4.6, -2.0, 4.7), (0.2, 3.6, 0.2), mat("iron", (0.1, 0.1, 0.1), 0.4, metal=0.8), rot=(0, 0, 0), bevel=0)
    CRATE = empty("crate", (0, 0, 0)); box("crate_b", (0, 0, 0), (1.1, 1.1, 1.1), mat("crate", (0.55, 0.36, 0.17), 0.7), CRATE, bevel=0.03)
    for z in (-0.3, 0.3): torus(f"cr_ch{z}", (0, 0, z), 0.6, 0.03, mat("chain", (0.7, 0.7, 0.72), 0.25, metal=1.0), CRATE)
    box("cr_lock", (-0.58, 0, 0), (0.06, 0.2, 0.25), mat("lock", (0.8, 0.65, 0.2), 0.3, metal=1), CRATE, bevel=0.01)
    ROPE = cyl("rope", (0, 0, 0), 0.025, 1.0, mat("ropem", (0.6, 0.5, 0.3), 0.9), verts=6)
    HOU = houdini("hou")
    SPL = [ell(f"spl{i}", (0, 0, -80), (0.12, 0.12, 0.12), mat("foam", (0.9, 0.95, 1.0), 0.3), seg=8) for i in range(12)]
    skyline(60, 160, -80, 80, seed=7, lit=False, n=40, hmin=10, hmax=45)
    treeline(30, 60, -40, 40, 18, seed=5)
    skyline(-60, 70, 70, 160, seed=8, lit=False, n=45, hmin=10, hmax=45); treeline(-30, 40, 40, 60, 22, seed=9)
    hills(-200, 200, 260, 40, seed=10, col=(0.3, 0.38, 0.45))
    hills(200, 360, 0, 200, seed=6, col=(0.3, 0.38, 0.45))
if SHOT == 4:
    set_night(0.5)
    room(4.0, -3.2, floorc=(0.18, 0.09, 0.05), wallc=(0.22, 0.12, 0.12))
    stars(80); moon((260, 40, 70), 9); treeline(10, 40, -30, 30, 18, seed=8); hills(60, 220, 0, 140, seed=9, col=(0.04, 0.06, 0.06))
    cyl("table", (1.2, 0, 0.75), 0.9, 0.05, WOOD, verts=32)
    CLOTHO = empty("clotho", (1.2, 0, 0))
    cyl("cloth", (0, 0, 0.42), 0.98, 0.72, CLOTH, CLOTHO, verts=32)
    CAN = [candle(f"can{i}", (1.2 + 0.45 * math.cos(i * 2.1), 0.45 * math.sin(i * 2.1), 0.78)) for i in range(3)]
    MED = figure("med", skin="tan", shirt=(0.3, 0.12, 0.4), shorts=(0.3, 0.12, 0.4), hair=(0.05, 0.03, 0.02), height=0.92, moustache=False, dress=True, long_sleeves=True)
    ell("turban", (0, 0, 0.18 * 0.92), (0.24, 0.24, 0.17), mat("turban", (0.85, 0.7, 0.3), 0.5), MED["head"])
    ell("gem", (0.22, 0, 0.18), (0.03, 0.04, 0.04), mat("gem", (0.1, 0.8, 0.4), 0.1, emit=(0.1, 0.8, 0.4)), MED["head"])
    HOU = houdini("hou"); HOU2 = None
    HELP = figure("help", skin="light", shirt=(0.2, 0.2, 0.22), shorts=(0.2, 0.2, 0.22), hair=(0.3, 0.2, 0.1), height=0.8, moustache=True, long_sleeves=True, long_pants=True)
    TRUMP = empty("trump", (0, 0, -80))
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.16, radius2=0.03, depth=0.7); tp = bpy.context.object
    tp.data.materials.append(mat("brass", (0.95, 0.7, 0.3), 0.25, metal=1.0)); tp.parent = TRUMP; tp.rotation_euler = (0, math.pi / 2, 0)
    STICK = cyl("stick", (0, 0, -80), 0.015, 1.2, WOOD, verts=6)
    plight("room_fill", (-1.5, 0.5, 3.0), 160, (0.7, 0.65, 1.0), 1.0)
if SHOT == 5:
    set_night(0.6, sky=(0.03, 0.04, 0.12))
    room(4.0, -3.2, floorc=(0.35, 0.2, 0.1), wallc=(0.55, 0.45, 0.32))
    stars(80); moon((260, -40, 60), 9)
    skyline(30, 120, -60, 60, seed=11, n=35)
    box("rug", (0.8, 0, 0.01), (3.2, 2.4, 0.02), mat("rug", (0.45, 0.1, 0.12), 0.9), bevel=0)
    box("sofa", (3.1, -2.4, 0.4), (1.4, 0.8, 0.8), mat("sofa", (0.15, 0.25, 0.2), 0.8), bevel=0.12)
    cyl("lampst", (3.2, 2.4, 0.8), 0.03, 1.6, mat("brass", (0.95, 0.7, 0.3), 0.25, metal=1.0))
    ell("lampsh", (3.2, 2.4, 1.7), (0.3, 0.3, 0.25), mat("shade", (1, 0.85, 0.6), 0.6, emit=(1, 0.7, 0.4)))
    plight("lampl", (3.0, 2.2, 1.6), 120, r=0.3)
    plight("fill5", (-2, 0, 2.5), 80, (1, 0.85, 0.7), 1.0)
    box("frame5", (3.88, -2.0, 2.0), (0.04, 0.6, 0.45), mat("framegold", (0.8, 0.6, 0.2), 0.3, metal=1), bevel=0.01)
    HOU = houdini("hou"); BES = bess("bess")
    RING = ring("ring", (0, 0, -80))
    RL = plight("ringl", (0, 0, -80), 40, (1, 0.75, 0.35), 0.2)
    SPARK = [ell(f"sp{i}", (0, 0, -80), (0.03, 0.03, 0.03), GOLDM, seg=6) for i in range(14)]
if SHOT == 6:
    set_night(0.7); stars(); moon((320, -60, 140), 13)
    flat_ground((0.05, 0.05, 0.06), name="street6")
    box("walk6", (6.5, 0, 0.06), (5, 40, 0.12), mat("pave", (0.18, 0.17, 0.17), 0.8), bevel=0)
    TM = mat("theatre", (0.42, 0.18, 0.12), 0.8)
    box("th_b", (14, 0, 4), (6, 16, 8), TM, bevel=0.1)
    box("th_marq", (10.4, 0, 4.6), (1.4, 9, 1.6), mat("marq", (0.08, 0.06, 0.05), 0.5), bevel=0.05)
    SIGNM = mat("signw", (1, 0.95, 0.85), 0.4, emit=(1, 0.9, 0.7))
    SIGN = text3d("sign", "HOUDINI", (9.65, 0, 4.6), 1.05, SIGNM)
    BULBS = []
    for i in range(28):
        y = -4.4 + i * (8.8 / 27)
        for z in (3.85, 5.35):
            BULBS.append(ell(f"bulb{i}_{z}", (9.66, y, z), (0.06, 0.06, 0.06), mat(f"bulbm{i}{z}", (1, 0.85, 0.5), 0.3, emit=(1, 0.8, 0.4)), seg=8))
    box("th_door", (10.98, 0, 1.4), (0.05, 3, 2.8), mat("thdoor", (0.25, 0.08, 0.05), 0.6), bevel=0)
    for i, y in enumerate((-2.8, 2.8)):
        box(f"step{i}", (10.4, 0, 0.12 + i * 0.12), (1.2 - i * 0.4, 6, 0.12), mat("stone", (0.5, 0.48, 0.45), 0.8), bevel=0)
    PK = [pumpkin(f"pk{i}", (10.0, y, 0.12), 0.32) for i, y in enumerate((-2.6, -1.9, 2.1, 2.7))]
    for i, y in enumerate((-10, 10)):
        cyl(f"lamp6{i}", (7, y, 1.8), 0.06, 3.6, mat("iron", (0.1, 0.1, 0.1), 0.4, metal=0.8))
        ell(f"lamp6g{i}", (7, y, 3.7), (0.22, 0.22, 0.28), mat("lampg", (1, 0.85, 0.5), 0.3, emit=(1, 0.75, 0.4)))
        plight(f"lamp6l{i}", (6.6, y, 3.5), 160, r=0.3)
    MARQL = plight("marql", (8.5, 0, 4.0), 400, (1, 0.8, 0.5), 1.0)
    skyline(40, 140, -80, 80, seed=12, n=40); skyline(-20, 30, 30, 120, seed=17, n=25)
    treeline(-4, 4, -18, -10, 4, seed=13); treeline(-4, 4, 10, 18, 4, seed=14)
    LEAVES = [ell(f"lf{i}", (0, 0, -80), (0.09, 0.06, 0.01), mat(f"leafc{i % 3}", [(0.8, 0.35, 0.05), (0.7, 0.2, 0.05), (0.85, 0.6, 0.1)][i % 3], 0.7), seg=6) for i in range(30)]
    HAT = empty("hat6", (0, 0, -80)); cyl("hat6c", (0, 0, 0.16), 0.13, 0.3, mat("bowler", (0.03, 0.03, 0.04), 0.4), HAT); cyl("hat6b", (0, 0, 0.01), 0.22, 0.02, mat("bowler", (0.03, 0.03, 0.04), 0.4), HAT)
if SHOT == 7 or SHOT == 9:
    set_night(0.45, sky=(0.02, 0.025, 0.08))
    room(3.0, -3.2, floorc=(0.25, 0.14, 0.08), wallc=(0.3, 0.22, 0.2), win=(-1.4, 1.4, 0.9, 2.9))
    stars(140, seed=3); moon((240, 30, 90), 10)
    skyline(40, 140, -70, 70, seed=15, n=40); hills(160, 320, 0, 160, seed=16, col=(0.03, 0.04, 0.05))
    cyl("tbl7", (2.0, 0, 0.72), 0.55, 0.05, WOOD, verts=32); cyl("tbl7l", (2.0, 0, 0.36), 0.06, 0.72, WOOD, verts=10)
    C7 = candle("c7", (2.0, -0.18, 0.75), 1.2)
    FR = empty("frame7", (2.15, 0.22, 0.75)); FR.rotation_euler = (0, -0.2, 0.2)
    box("fr_o", (0, 0, 0.25), (0.04, 0.38, 0.48), mat("framegold", (0.8, 0.6, 0.2), 0.3, metal=1), FR, bevel=0.01)
    box("fr_i", (-0.022, 0, 0.25), (0.01, 0.3, 0.4), mat("photo", (0.55, 0.5, 0.42), 0.6), FR, bevel=0)
    ell("fr_head", (-0.03, 0, 0.32), (0.01, 0.07, 0.09), mat("photohead", (0.25, 0.22, 0.18), 0.6), FR)
    ell("fr_body", (-0.03, 0, 0.16), (0.01, 0.12, 0.08), mat("photobody", (0.08, 0.07, 0.06), 0.6), FR)
    BES = bess("bess")
    box("chair7", (0.95, 0, 0.45), (0.5, 0.5, 0.08), WOOD, bevel=0.02); box("chair7b", (0.7, 0, 0.85), (0.06, 0.5, 0.8), WOOD, bevel=0.02)
    CAL = empty("cal", (2.9, 2.0, 2.0)); box("cal_b", (0, 0, 0), (0.03, 0.6, 0.8), PAPER, CAL, bevel=0)
    box("cal_h", (-0.02, 0, 0.32), (0.02, 0.6, 0.16), mat("calred", (0.7, 0.08, 0.06), 0.6), CAL, bevel=0)
    PAGES = [box(f"pg{i}", (0, 0, -80), (0.01, 0.58, 0.62), PAPER, bevel=0) for i in range(10)]
    PK7 = pumpkin("pk7", (2.92, 0.9, 0.9), 0.2)
    box("sill7", (2.8, 0, 0.88), (0.4, 3.0, 0.06), WOOD, bevel=0)
    plight("fill7", (-1.5, -1.0, 2.5), 25, (0.5, 0.55, 0.9), 1.0)
    SMOKE = [ell(f"smk{i}", (0, 0, -80), (0.03, 0.03, 0.03), mat("smoke", (0.95, 0.95, 0.97), 0.9, emit=(0.15, 0.15, 0.17)), seg=8) for i in range(8)]
if SHOT == 8:
    set_night(0.6, sky=(0.02, 0.03, 0.09)); stars(200, seed=8); moon((300, 80, 110), 12)
    flat_ground((0.2, 0.19, 0.18), size=60, name="roof")
    box("parapet", (14, 0, 0.5), (0.4, 30, 1.0), mat("parap", (0.45, 0.4, 0.36), 0.8), bevel=0)
    for sd in (-1, 1): box(f"parap{sd}", (0, 15 * sd, 0.5), (28, 0.4, 1.0), mat("parap", (0.45, 0.4, 0.36), 0.8), bevel=0)
    # city far below (lower z) + Hollywood hills
    skyline(40, 160, -120, 120, seed=21, n=70, hmin=-30, hmax=-5)
    bpy.ops.mesh.primitive_plane_add(size=3000, location=(0, 0, -30)); g = bpy.context.object; g.data.materials.append(mat("cityg", (0.03, 0.03, 0.04), 0.9))
    hills(180, 330, 0, 200, seed=22, col=(0.05, 0.05, 0.06), zs=(30, 55))
    # bleachers with the audience (both sides)
    rr = random.Random(5); AUD = []
    for sd in (-1, 1):
        for tier in range(3):
            box(f"bl{sd}{tier}", (3.0, sd * (4.2 + tier * 1.1), 0.25 + tier * 0.5), (11, 1.0, 0.5 + tier * 1.0), mat("bleach", (0.35, 0.25, 0.15), 0.7), bevel=0.02)
            for j in range(10):
                AUD.append(simple_person(f"au{sd}{tier}{j}", (-1.8 + j * 1.05 + rr.uniform(-0.1, 0.1), sd * (4.2 + tier * 1.1), 0.5 + tier * 1.0 - 0.45), rr))
                AUD[-1].rotation_euler = (0, 0, -sd * math.pi / 2)
    # the seance circle
    cyl("rtable", (5.0, 0, 0.72), 0.9, 0.05, WOOD, verts=32); cyl("rtablec", (5.0, 0, 0.38), 0.95, 0.7, CLOTH, verts=32)
    C8 = candle("c8", (5.0, 0, 0.76), 1.3)
    BES = bess("bess"); SAINT = figure("saint", skin="light", shirt=(0.08, 0.08, 0.1), shorts=(0.08, 0.08, 0.1), hair=(0.4, 0.4, 0.42), long_sleeves=True, long_pants=True, moustache=True)
    MIC = empty("mic", (6.2, 1.3, 0)); cyl("mic_st", (0, 0, 0.75), 0.02, 1.5, mat("iron", (0.1, 0.1, 0.1), 0.4, metal=0.8), MIC, verts=8)
    ell("mic_h", (0, 0, 1.55), (0.07, 0.11, 0.13), mat("chrome", (0.8, 0.8, 0.82), 0.15, metal=1), MIC, seg=12)
    torus("mic_r", (0, 0, 1.55), 0.13, 0.015, mat("chrome", (0.8, 0.8, 0.82), 0.15, metal=1), MIC, rot=(math.pi / 2, 0, 0))
    RADIO = empty("radio", (6.4, -1.4, 0)); box("rad_b", (0, 0, 0.5), (0.5, 0.8, 1.0), WOOD, RADIO, bevel=0.06)
    ell("rad_d", (-0.26, 0, 0.62), (0.02, 0.25, 0.25), mat("dial", (1, 0.8, 0.4), 0.3, emit=(1, 0.6, 0.2)), RADIO)
    WAVES = [torus(f"wave{i}", (0, 0, -80), 0.3, 0.02, mat("wavem", (0.5, 0.8, 1), 0.3, emit=(0.4, 0.7, 1.0))) for i in range(4)]
    for i, (x, y) in enumerate(((1, -2.5), (1, 2.5), (8, -3), (8, 3))):
        plight(f"roofl{i}", (x, y, 3.0), 160, (1, 0.75, 0.45), 0.4)
    BEAMS = []
    for i in range(2):
        bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=3.0, radius2=0.2, depth=160)
        b = bpy.context.object; b.name = f"beam{i}"
        bm = bpy.data.materials.new(f"beamm{i}"); bm.use_nodes = True; nn = bm.node_tree.nodes
        pb = nn.get("Principled BSDF"); nn.remove(pb)
        em = nn.new("ShaderNodeEmission"); em.inputs[0].default_value = (0.8, 0.85, 1, 1); em.inputs[1].default_value = 0.35
        tr = nn.new("ShaderNodeBsdfTransparent"); mx = nn.new("ShaderNodeMixShader"); mx.inputs[0].default_value = 0.85
        bm.node_tree.links.new(em.outputs[0], mx.inputs[1]); bm.node_tree.links.new(tr.outputs[0], mx.inputs[2])
        bm.node_tree.links.new(mx.outputs[0], nn.get("Material Output").inputs[0])
        b.data.materials.append(bm); BEAMS.append(b)


# ------------------------------------------------------------------ shots
def face(f, ang): f["root"].rotation_euler = (0, 0, ang)


def talk(f, t, on=True, sp=11): mouth_open(f, (0.5 + 0.5 * math.sin(t * sp)) if on else 0.0)


def shot1(t, D):
    # hook: Houdini bursts out of his chains on a night street; a glowing sealed envelope rises toward Bess
    HOU["root"].location = (1.2, -0.7, 0); face(HOU, math.pi + 0.35); pose_stand(HOU)
    BES["root"].location = (1.4, 0.95, 0); face(BES, math.pi - 0.4); pose_stand(BES)
    k = ease(t / 0.9)
    for key in ("L", "R"):
        sh, el, _ = HOU["arms"][key]; sg = 1 if key == "L" else -1
        sh.rotation_euler = (lerp(0.1, 2.5, k) * sg, 0, 0); el.rotation_euler = (0, -0.2, 0)
    mouth_open(HOU, 0.4 * k)
    for i, c in enumerate(CH):  # chain links fly apart and drop
        a = i * math.tau / len(CH)
        r = 0.32 + k * (0.8 + 0.3 * (i % 3))
        z = max(0.05, 1.25 + 0.15 * math.sin(a * 2) + 1.4 * k - 4.0 * max(0, t - 0.6) ** 2)
        c.location = (1.2 + r * math.cos(a) * 0.6, -0.7 + r * math.sin(a), z)
        c.rotation_euler = (t * 6 + i, t * 4, i)
    ENV.location = (1.4, 0.15, lerp(1.0, 2.15, ease((t - 0.3) / 2.2)) + 0.05 * math.sin(t * 5))
    ENV.rotation_euler = (0.2 * math.sin(t * 3), 0, t * 1.4)
    ENVL.location = ENV.location + Vector((-0.5, 0, 0))
    sh, el, _ = BES["arms"]["R"]; sh.rotation_euler = (-0.3, -1.4 * ease(t / 1.5), 0); el.rotation_euler = (0, -0.6, 0)
    look(cam, vlerp((-3.4, -0.4, 1.5), (-2.4, -0.2, 1.65), ease(t / D)), (1.3, 0.1, 1.45), lens=26)


def shot2(t, D):
    # a little Erik Weisz walks with his father the rabbi down a Hungarian street toward the synagogue
    x = 9 - 0.9 * t
    RAB["root"].location = (x, 0.45, 0); face(RAB, math.pi); pose_run(RAB, t * 6.5, amp=0.35, speed_lean=0.02, bob=0.02)
    BOY["root"].location = (x + 0.05, -0.45, 0); face(BOY, math.pi); pose_run(BOY, t * 9, amp=0.5, speed_lean=0.05, bob=0.03)
    sh, el, _ = RAB["arms"]["R"]; sh.rotation_euler = (-0.35, 0, 0); el.rotation_euler = (0, 0, 0)
    sh, el, _ = BOY["arms"]["L"]; sh.rotation_euler = (0.6, 0, 0); el.rotation_euler = (0, 0, 0)
    sh, el, _ = RAB["arms"]["L"]; sh.rotation_euler = (0.1, -1.2, 0); el.rotation_euler = (0, -0.8, 0)
    BOOK.location = Vector(RAB["root"].location) + Vector((-0.32, 0.45, 1.05)); BOOK.rotation_euler = (0, 0, 0)
    BOY["head"].rotation_euler = (0, -0.25, 0.35 * math.sin(t * 1.2))
    talk(RAB, t, on=2.0 < t < 4.5)
    look(cam, vlerp((1.0, -1.4, 1.2), (2.0, -1.2, 1.35), ease(t / D)), (x + 2.0, 0.0, 1.25 + 0.4 * ease(t / D)), lens=24)


SINK, POP = 2.2, 5.8
def shot3(t, D):
    # escape king: a chained, padlocked crate is lowered into the harbour... and Houdini pops up, arms high
    WMAP.inputs["Location"].default_value = (t * 0.3, t * 0.2, t * 0.15)
    cz = 3.4 - 1.2 * ease(t / SINK) - 3.5 * ease((t - SINK) / 1.6)
    CRATE.location = (4.6, -0.4, cz); CRATE.rotation_euler = (0.05 * math.sin(t * 3), 0.05 * math.sin(t * 2), 0.1 * math.sin(t))
    top = 4.6
    ROPE.location = (4.6, -0.4, (top + cz + 0.55) / 2); ROPE.scale = (1, 1, max(0.05, top - cz - 0.55))
    for i, s in enumerate(SPL):
        for T0 in (SINK + 0.3, POP):
            age = t - T0 - i * 0.02
            if 0 <= age < 1.0:
                a = i * math.tau / len(SPL)
                s.location = (4.6 + math.cos(a) * (0.6 + age * 1.2), -0.4 + math.sin(a) * (0.6 + age * 1.2), -0.3 + 2.2 * age - 3.6 * age * age)
                s.scale = (0.12 * (1 - age) + 0.01,) * 3
                break
        else:
            hide(s)
    if t < POP: hide(HOU["root"])
    else:
        a = ease((t - POP) / 0.5)
        HOU["root"].location = (4.6, -0.4, lerp(-1.8, -0.75, a) + 0.05 * math.sin(t * 4)); face(HOU, math.pi + 0.3)
        pose_stand(HOU, wave="L", t=t); sh, el, _ = HOU["arms"]["R"]; sh.rotation_euler = (-2.6, 0, 0); el.rotation_euler = (0, 0, 0)
        mouth_open(HOU, 0.8)
    for i, c in enumerate(CROWD):
        c.rotation_euler = (0, 0, math.pi / 2 + 0.3)
        c.location.z = 0.55 + (0.12 * abs(math.sin(t * 9 + i)) if t > POP else 0.0)
    look(cam, vlerp((10.5, -9.0, 3.2), (8.4, -6.4, 2.2), ease(t / D)), (4.4, -0.6, lerp(2.4, 0.9, ease((t - 1.5) / 3))), lens=24)


REVEAL = 4.4
def shot4(t, D):
    # fake medium "talks to the dead", a brass trumpet floats... Houdini yanks the tablecloth: a helper with a stick
    MED["root"].location = (2.15, 0, 0); face(MED, math.pi); pose_stand(MED)
    for key in ("L", "R"):
        sh, el, _ = MED["arms"][key]; sg = 1 if key == "L" else -1
        sh.rotation_euler = (2.2 * sg, -0.4, 0); el.rotation_euler = (0.3 * math.sin(t * 6) * sg, 0, 0)
    MED["head"].rotation_euler = (0, -0.3, 0.2 * math.sin(t * 2)); mouth_open(MED, 0.3 + 0.3 * math.sin(t * 5) if t < REVEAL else 1.0)
    for i, c in enumerate(CAN): flicker(c, t, seed=i)
    HOU["root"].location = (1.0, -1.45, 0); face(HOU, math.pi / 2 - 0.2); pose_stand(HOU)
    k = ease((t - REVEAL + 0.4) / 0.5)
    CLOTHO.location = (1.2 - 0.3 * k, 1.9 * k, 0.6 * k); CLOTHO.rotation_euler = (1.2 * k, 0, 0); CLOTHO.scale = (1, 1, max(0.05, 1 - 0.7 * k))
    sh, el, _ = HOU["arms"]["L"]; sh.rotation_euler = (0.2, -1.1 - 0.6 * k, 0); el.rotation_euler = (0, -0.4 + 0.3 * k, 0)
    if t > REVEAL + 0.6:  # then points at the trick
        sh, el, _ = HOU["arms"]["R"]; sh.rotation_euler = (-0.3, -1.5, 0); el.rotation_euler = (0, 0, 0); mouth_open(HOU, 0.5 + 0.5 * math.sin(t * 10))
    # helper crouched under the table holds the trumpet up on a stick
    HELP["root"].location = (1.25, 0.05, -0.95); face(HELP, -math.pi / 2); pose_sit(HELP)
    HELP["head"].rotation_euler = (0.2, 0, 0)
    if t > REVEAL: HELP["head"].rotation_euler = (0, -0.3, 0); mouth_open(HELP, 1.0)
    sh, el, _ = HELP["arms"]["L"]; sh.rotation_euler = (2.8, 0, 0); el.rotation_euler = (0, 0, 0)
    tz = 1.55 + 0.15 * math.sin(t * 2.2)
    TRUMP.location = (1.25 + 0.1 * math.sin(t * 1.7), 0.05, tz); TRUMP.rotation_euler = (0, 0.3 * math.sin(t * 1.3), 0.6 * math.sin(t))
    STICK.location = (1.25 + 0.05 * math.sin(t * 1.7), 0.05, (tz + 0.4) / 2) if t > REVEAL else (0, 0, -80); STICK.scale = (1, 1, (tz - 0.35) / 1.2)
    look(cam, vlerp((-2.8, 0.9, 1.9), (-2.1, 0.6, 1.7), ease(t / D)), (1.1, -0.65, 1.1), lens=24)
    if REVEAL < t < REVEAL + 0.4: cam.location.z += 0.04 * math.sin(t * 60)


RING_T = 4.6
def shot5(t, D):
    # Houdini and Bess make a promise (handshake); a gold ring rises between them: "Rosabelle"
    HOU["root"].location = (1.6, -0.6, 0); face(HOU, math.pi / 2 + 0.25); pose_stand(HOU)
    BES["root"].location = (1.6, 0.6, 0); face(BES, -math.pi / 2 - 0.25); pose_stand(BES)
    k = ease((t - 0.5) / 0.8) * (1 - ease((t - RING_T + 0.6) / 0.6))
    for f in (HOU, BES):
        sh, el, _ = f["arms"]["R"]; sh.rotation_euler = (0, -1.1 * k, 0); el.rotation_euler = (0.12 * math.sin(t * 8) * k, -0.4 * k, 0)
    talk(HOU, t, on=0.6 < t < 2.5); talk(BES, t, on=2.6 < t < 4.0, sp=9)
    HOU["head"].rotation_euler = (0, 0.1, 0); BES["head"].rotation_euler = (0, 0.15, 0)
    a = pop((t - RING_T) / 0.6)
    if t > RING_T:
        RING.location = (1.6, 0, 1.55 + 0.35 * ease((t - RING_T) / 1.0) + 0.03 * math.sin(t * 3)); RING.scale = (max(a, 0.001) * 0.45,) * 3
        RING.rotation_euler = (0, 0, t * 1.6); RL.location = RING.location + Vector((-0.6, 0, 0.2))
        for i, s in enumerate(SPARK):
            an = i * math.tau / len(SPARK) + t * 1.5; r = 0.45 + 0.1 * math.sin(t * 4 + i)
            s.location = RING.location + Vector((0, r * math.cos(an), r * math.sin(an)))
    else:
        hide(RING); hide(RL); [hide(s) for s in SPARK]
    look(cam, vlerp((-2.8, -0.9, 1.6), (-1.6, -0.5, 1.75), ease(t / D)), (1.6, 0, lerp(1.3, 1.75, ease((t - RING_T) / 1.2))), lens=26)


def shot6(t, D):
    # Halloween night 1926: the theatre marquee bulbs go dark one by one; his hat rests on the steps; leaves fall
    n = len(BULBS); off = int(n * ease((t - 1.0) / 3.5))
    for i, b in enumerate(BULBS):
        on = i >= off
        b.scale = (0.06 if on else 0.045,) * 3
        bs = b.active_material.node_tree.nodes.get("Principled BSDF"); bs.inputs["Emission Strength"].default_value = 6 if on else 0.0
        bs.inputs["Base Color"].default_value = (1, 0.85, 0.5, 1) if on else (0.05, 0.05, 0.05, 1)
    SIGNM.node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"].default_value = 6 * (1 - 0.8 * ease((t - 3.0) / 2.0))
    MARQL.data.energy = 400 * (1 - 0.75 * ease((t - 1.0) / 4.0))
    HAT.location = (10.3, 0.0, 0.36); HAT.rotation_euler = (0, 0, 0.4)
    r2 = random.Random(3)
    for i, l in enumerate(LEAVES):
        x0 = r2.uniform(2, 11); y0 = r2.uniform(-6, 6); sp = r2.uniform(0.5, 0.9)
        z = 6 - ((t * sp + r2.uniform(0, 6)) % 6)
        l.location = (x0 + 0.4 * math.sin(t * 2 + i), y0 + 0.3 * math.cos(t * 1.7 + i), z)
        l.rotation_euler = (t * 3 + i, t * 2, i)
    look(cam, vlerp((1.0, -8.0, 1.2), (3.5, -6.0, 1.3), ease(t / D)), vlerp((9.5, 2.0, 4.2), (9.8, 0.5, 2.6), ease(t / D)), lens=20)


def shot7(t, D):
    # ten Halloweens: Bess sits by the window, a candle burns beside his photo, calendar pages fly away
    BES["root"].location = (0.95, 0, 0); face(BES, 0); pose_sit(BES)
    BES["body"].location.z = 0.92 * 0.9 - 0.42
    sh, el, _ = BES["arms"]["L"]; sh.rotation_euler = (0.2, -1.3, 0); el.rotation_euler = (0, -0.7, 0)
    BES["head"].rotation_euler = (0, 0.1, 0.15 * math.sin(t * 0.8))
    flicker(C7, t)
    for i, p in enumerate(PAGES):
        T0 = 0.5 + i * 0.6; age = t - T0
        if age < 0: p.location = (2.87, 2.0, 1.95); p.rotation_euler = (0, 0, 0); continue
        p.location = (2.87 - 1.5 * age, 2.0 - 1.6 * age + 0.3 * math.sin(age * 6), 1.95 + 0.8 * age - 1.2 * age * age)
        p.rotation_euler = (age * 5, age * 3, age * 2)
        if age > 1.6: hide(p)
    look(cam, vlerp((0.6, -2.9, 1.55), (0.9, -2.4, 1.5), ease(t / D)), (1.7, 0.4, 1.25), lens=22)


PUNCH8 = 7.3
def shot8(t, D):
    # 31 Oct 1936, Knickerbocker Hotel roof, Hollywood: 300 guests, radio broadcast, searchlights; everyone waits...
    BES["root"].location = (4.1, 0, 0); face(BES, 0); pose_sit(BES); BES["body"].location.z = 0.92 * 0.9 - 0.42
    sh, el, _ = BES["arms"]["L"]; sh.rotation_euler = (0, -1.3, 0); el.rotation_euler = (0, -0.4, 0)
    sh, el, _ = BES["arms"]["R"]; sh.rotation_euler = (0, -1.3, 0); el.rotation_euler = (0, -0.4, 0)
    SAINT["root"].location = (6.0, 1.7, 0); face(SAINT, math.pi + 0.5); pose_stand(SAINT)
    sh, el, _ = SAINT["arms"]["R"]; sh.rotation_euler = (-2.0 - 0.3 * math.sin(t * 2), 0, 0); el.rotation_euler = (0, 0, 0)
    talk(SAINT, t, on=t < PUNCH8)
    flicker(C8, t, k=1.0)
    for i, w in enumerate(WAVES):
        age = (t * 0.8 + i * 0.25) % 1.0
        w.location = (6.4, -1.4, 1.2 + age * 1.6); w.scale = (0.4 + age * 2.0,) * 3; w.rotation_euler = (0, 0, 0)
    for i, a in enumerate(AUD):  # the audience leans in as the silence grows
        a.rotation_euler.x = (0.12 * ease((t - 5.0) / 2.0)) * (1 if a.location.y < 0 else -1)
    for i, b in enumerate(BEAMS):
        an = 0.35 * math.sin(t * 0.5 + i * 2.0) + (i - 0.5) * 0.8
        b.location = (120 + 60 * math.cos(an) * 0, (i - 0.5) * 100, 60)
        b.rotation_euler = (0.5 * math.sin(an), -0.5 + 0.2 * i, 0)
    k = ease(t / D)
    look(cam, vlerp((-9.0, 0.3, 7.5), (0.3, -1.4, 2.4), k), vlerp((4.0, 0, 0.6), (4.8, 0, 1.2), k), lens=lerp(18, 24, k))
    if PUNCH8 < t < PUNCH8 + 0.35: cam.location.z += 0.03 * math.sin(t * 70)


OUT9 = 3.4
def shot9(t, D):
    # payoff: nothing comes. Bess leans in and blows out the candle; smoke rises; pull back to the starry night
    BES["root"].location = (0.95, 0, 0); face(BES, 0); pose_sit(BES); BES["body"].location.z = 0.92 * 0.9 - 0.42
    lean = ease((t - 2.4) / 0.8) * (1 - ease((t - 4.2) / 0.8))
    BES["body"].rotation_euler = (0, 0.35 * lean, 0); mouth_open(BES, 0.8 * lean)
    sh, el, _ = BES["arms"]["L"]; sh.rotation_euler = (0.2, -1.3, 0); el.rotation_euler = (0, -0.7, 0)
    k = 1 - ease((t - OUT9) / 0.35)
    flicker(C7, t, k=max(k, 0.0))
    for i, s in enumerate(SMOKE):
        age = t - OUT9 - i * 0.18
        if age < 0 or age > 3: hide(s); continue
        s.location = (2.0 + 0.08 * math.sin(age * 3 + i), -0.18 + 0.05 * math.cos(age * 2), 1.1 + age * 0.45)
        s.scale = (0.02 + age * 0.02,) * 3
    for p in PAGES: hide(p)
    kk = ease((t - 5.5) / (D - 5.5))
    look(cam, vlerp((0.9, -2.4, 1.5), (-2.6, -0.4, 2.0), kk), vlerp((1.8, 0.0, 1.15), (14, 0, 5.0), kk), lens=lerp(26, 22, kk))


FN = {1: shot1, 2: shot2, 3: shot3, 4: shot4, 5: shot5, 6: shot6, 7: shot7, 8: shot8, 9: shot9}[SHOT]
cam.data.shift_y = 0.06
od = os.path.join(OUT, f"s{SHOT}"); os.makedirs(od, exist_ok=True)
nfr = int(round(DUR * FPS))
frames = range(nfr) if not PREVIEW else [0, nfr // 2, nfr - 1]
if PREVIEW and len(args) > 4: frames = [int(round(float(x) * FPS)) for x in args[4].split(",")]
T0 = time.time()
for fi in frames:
    path = os.path.join(od, f"{fi + 1:04d}.jpg")
    if os.path.exists(path) and not PREVIEW: continue
    FN(fi / FPS, DUR)
    bpy.context.view_layer.update()
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
print(f"SHOT {SHOT} done {len(frames)} frames in {time.time() - T0:.0f}s")
