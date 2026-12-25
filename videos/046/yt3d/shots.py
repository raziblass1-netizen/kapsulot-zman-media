"""Render one shot of the 3D short 046: NORAD Santa tracker origin (Colorado Springs, 1955).
A newspaper ad printed a wrong phone number for Santa; a boy's call rang on the red hotline of Col. Harry Shoup
at CONAD (US air defense). Shoup played along ("ho ho ho") and on Christmas Eve told a radio station they were
tracking Santa's sleigh. Toy-diorama look, Blender Cycles, snowy night town + Rocky Mountains on the horizon.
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
PUNCH2 = 5.0; PUNCH3 = 5.0; PUNCH4 = 4.3
FONT = "/home/claude/kapsulot-zman-media/tools/fonts/LiberationSans-Bold.ttf"

bpy.ops.wm.read_factory_settings(use_empty=True)
cam, sun = setup_render(res=(432, 768), samples=8)
rng = random.Random(11)


def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def lerp(a, b, k): return a + (b - a) * k
def vlerp(a, b, k): return tuple(lerp(x, y, k) for x, y in zip(a, b))
def pop(x):
    x = min(1, max(0, x)); return 0 if x <= 0 else (1 + 0.25 * math.sin(x * math.pi) * (1 - x) * 2) * ease(x * 1.6)


def point(name, loc, energy, col=(1, 0.8, 0.55), r=0.2):
    bpy.ops.object.light_add(type="POINT", location=loc); L = bpy.context.object; L.name = name
    L.data.energy = energy; L.data.color = col; L.data.shadow_soft_size = r
    return L


def glow(name, col, strength=4.0):
    m = mat(name, col, 0.4, emit=col)
    m.node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"].default_value = strength
    return m


FONTD = None
def text3d(name, body, loc, size, m, parent=None, rot=(0, 0, 0), extrude=0.004):
    global FONTD
    if FONTD is None: FONTD = bpy.data.fonts.load(FONT)
    bpy.ops.object.text_add(location=(0, 0, 0)); o = bpy.context.object; o.name = name
    o.data.body = body; o.data.font = FONTD; o.data.size = size; o.data.extrude = extrude
    o.data.align_x = "CENTER"; o.data.align_y = "CENTER"
    o.data.materials.append(m)
    if parent is not None: o.parent = parent
    o.location = loc; o.rotation_euler = rot
    return o


def cone(name, loc, r1, r2, depth, m, parent=None, rot=(0, 0, 0), verts=24):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth)
    o = bpy.context.object; o.name = name; bpy.ops.object.shade_smooth(); o.data.materials.append(m)
    if parent is not None: o.parent = parent
    o.location = loc; o.rotation_euler = rot
    return o


# ------------------------------------------------------------------ night sky with stars + moon
def night_world():
    w = bpy.context.scene.world; N = w.node_tree.nodes; L = w.node_tree.links
    for n in list(N):
        if n.type not in ("BACKGROUND", "OUTPUT_WORLD"): N.remove(n)
    bg = N.get("Background")
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sep.inputs[0])
    grad = N.new("ShaderNodeMapRange"); grad.inputs[1].default_value = 0.45; grad.inputs[2].default_value = 0.75
    L.new(sep.outputs["Z"], grad.inputs[0])
    sky = N.new("ShaderNodeMix"); sky.data_type = "RGBA"
    sky.inputs[6].default_value = (0.05, 0.08, 0.2, 1); sky.inputs[7].default_value = (0.004, 0.007, 0.03, 1)
    L.new(grad.outputs[0], sky.inputs["Factor"])
    vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 220
    L.new(tc.outputs["Generated"], vo.inputs["Vector"])
    cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (1, 1, 1, 1)
    cr.color_ramp.elements[1].position = 0.035; cr.color_ramp.elements[1].color = (0, 0, 0, 1)
    L.new(vo.outputs["Distance"], cr.inputs["Fac"])
    mk = N.new("ShaderNodeMath"); mk.operation = "MULTIPLY"; L.new(cr.outputs["Color"], mk.inputs[0]); L.new(grad.outputs[0], mk.inputs[1])
    ad = N.new("ShaderNodeMix"); ad.data_type = "RGBA"; ad.blend_type = "ADD"; ad.inputs["Factor"].default_value = 1.0
    L.new(sky.outputs[2], ad.inputs[6]); L.new(mk.outputs[0], ad.inputs[7])
    L.new(ad.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = 1.6


SNOW = mat("snow", (0.82, 0.86, 0.95), 0.7)
PINE = mat("pine", (0.04, 0.16, 0.08), 0.85)
BARK = mat("bark", (0.25, 0.15, 0.08), 0.9)
WINLIT = glow("winlit", (1.0, 0.72, 0.35), 5)
ROCK = mat("rock", (0.22, 0.24, 0.3), 0.9)


def pine(name, loc, s=1.0, snow=True):
    R = empty(name, loc)
    cyl(name + "_t", (0, 0, 0.3 * s), 0.08 * s, 0.6 * s, BARK, R, verts=8)
    for i in range(3):
        cone(name + f"_c{i}", (0, 0, (0.75 + i * 0.55) * s), (0.75 - i * 0.2) * s, 0.0, 1.0 * s, PINE, R, verts=10)
        if snow: cone(name + f"_s{i}", (0, 0, (0.98 + i * 0.55) * s), (0.42 - i * 0.12) * s, 0.0, 0.5 * s, SNOW, R, verts=10)
    return R


def snowhouse(name, loc, rot=0.0, col=(0.6, 0.3, 0.22)):
    R = empty(name, loc); R.rotation_euler = (0, 0, rot)
    box(name + "_w", (0, 0, 1.2), (3.2, 2.6, 2.4), mat("hw%s" % str(col), col, 0.85), R, bevel=0.05)
    for sd in (-1, 1):
        box(name + f"_r{sd}", (0, 0.75 * sd, 2.95), (3.6, 1.75, 0.14), SNOW, R, rot=(0.72 * sd, 0, 0), bevel=0.03)
    box(name + "_g", (0, 0, 2.7), (3.15, 1.5, 0.8), mat("hw%s" % str(col), col, 0.85), R, bevel=0)
    for dy in (-0.75, 0.75):
        box(name + f"_win{dy}", (-1.61, dy, 1.4), (0.04, 0.55, 0.6), WINLIT, R, bevel=0)
    box(name + "_ch", (0.6, 0.6, 3.4), (0.35, 0.35, 0.9), mat("brick", (0.4, 0.15, 0.1), 0.9), R, bevel=0.02)
    return R


def landscape(x0=6.0, seed=4, mountains=True, town=True):
    """snow ground, a little town with lit windows, pine forest, the Rocky Mountains far away, a big moon."""
    rr = random.Random(seed)
    bpy.ops.mesh.primitive_plane_add(size=3000, location=(0, 0, -0.02)); g = bpy.context.object; g.name = "snowground"; g.data.materials.append(SNOW)
    if town:
        for i in range(9):
            snowhouse(f"h{i}", (x0 + 6 + rr.uniform(0, 26), rr.uniform(-22, 22), 0), rr.uniform(-0.5, 0.5) + math.pi,
                      rr.choice([(0.6, 0.3, 0.22), (0.75, 0.68, 0.55), (0.35, 0.42, 0.55), (0.55, 0.5, 0.42)]))
    for i in range(60):
        pine(f"p{i}", (x0 + rr.uniform(2, 80), rr.uniform(-45, 45), 0), rr.uniform(0.9, 2.2))
    if mountains:
        for i in range(9):
            x = 160 + rr.uniform(0, 80); y = -170 + i * 42 + rr.uniform(-10, 10); h = rr.uniform(45, 85)
            cone(f"mt{i}", (x, y, h / 2 - 2), rr.uniform(38, 55), 0, h, ROCK, verts=7, rot=(0, 0, rr.uniform(0, 1)))
            cone(f"mts{i}", (x, y, h - h * 0.17 - 2), rr.uniform(38, 55) * 0.34, 0, h * 0.34, SNOW, verts=7)
    ell("moon", (420, 60, 150), (16, 16, 16), glow("moonm", (0.95, 0.95, 0.85), 6), seg=24)


night_world()
sun.rotation_euler = Euler((math.radians(72), 0, math.radians(160))); sun.data.energy = 0.9; sun.data.color = (0.55, 0.65, 1.0)

RED = mat("phonered", (0.75, 0.04, 0.03), 0.3, spec=0.7)
BLACKP = mat("phoneblk", (0.03, 0.03, 0.035), 0.3, spec=0.6)
WOOD = mat("wood", (0.42, 0.24, 0.12), 0.55)
GOLD = mat("gold", (1.0, 0.72, 0.2), 0.25, metal=1.0)
PAPER = mat("paper", (0.93, 0.9, 0.8), 0.8)
INK = mat("ink", (0.08, 0.08, 0.08), 0.7)


def phone(name, loc, m, parent=None):
    """old desk phone: base, rotary dial, receiver on top. returns (root, receiver)."""
    R = empty(name, loc, parent)
    box(name + "_b", (0, 0, 0.05), (0.22, 0.2, 0.1), m, R, bevel=0.03)
    box(name + "_t", (0, 0, 0.12), (0.17, 0.17, 0.06), m, R, bevel=0.03)
    cyl(name + "_dial", (-0.09, 0, 0.09), 0.06, 0.01, mat("dialw", (0.9, 0.9, 0.88), 0.4), R, rot=(0, math.pi / 2 - 0.5, 0), verts=24)
    rcv = empty(name + "_rcv", (0, 0, 0.18), R)
    box(name + "_h", (0, 0, 0.0), (0.05, 0.22, 0.035), m, rcv, bevel=0.015)
    for sd in (-1, 1): ell(name + f"_cup{sd}", (0, sd * 0.11, -0.015), (0.045, 0.045, 0.03), m, rcv, seg=16)
    return R, rcv


def room(wallcol, win_y=(-0.9, 0.9), win_z=(0.9, 2.1), back=1.8, side=2.0, H=2.7, board=False):
    """cutaway room open toward -X; window in the back wall (+X)."""
    W = mat("wall", wallcol, 0.85)
    box("floor", (0, 0, -0.05), (2 * back + 0.4, 2 * side, 0.1), mat("floorm", (0.35, 0.22, 0.12), 0.6), bevel=0)
    y0, y1 = win_y; z0, z1 = win_z
    box("bw_l", (back, (-side + y0) / 2, H / 2), (0.12, y0 + side, H), W, bevel=0)
    box("bw_r", (back, (y1 + side) / 2, H / 2), (0.12, side - y1, H), W, bevel=0)
    box("bw_b", (back, (y0 + y1) / 2, z0 / 2), (0.12, y1 - y0, z0), W, bevel=0)
    box("bw_t", (back, (y0 + y1) / 2, (z1 + H) / 2), (0.12, y1 - y0, H - z1), W, bevel=0)
    fr = mat("frame", (0.92, 0.9, 0.85), 0.5)
    box("wf_s", (back - 0.05, (y0 + y1) / 2, z0), (0.16, y1 - y0 + 0.1, 0.07), fr, bevel=0.01)
    box("wf_t", (back - 0.05, (y0 + y1) / 2, z1), (0.16, y1 - y0 + 0.1, 0.07), fr, bevel=0.01)
    box("wf_m", (back - 0.05, (y0 + y1) / 2, (z0 + z1) / 2), (0.06, 0.05, z1 - z0), fr, bevel=0.01)
    box("wf_h", (back - 0.05, (y0 + y1) / 2, (z0 + z1) / 2), (0.06, y1 - y0, 0.05), fr, bevel=0.01)
    for sd in (-1, 1):
        box(f"sw{sd}", (0, sd * side, H / 2), (2 * back, 0.12, H), W, bevel=0)


def xmas_tree(loc, s=1.0):
    R = pine("xtree", loc, s, snow=False)
    cols = [(1, 0.2, 0.1), (1, 0.8, 0.2), (0.3, 0.6, 1), (0.3, 1, 0.4)]
    for i in range(26):
        z = rng.uniform(0.6, 2.0); r = (0.72 - (z - 0.5) * 0.33) * s
        a = rng.uniform(0, math.tau)
        ell(f"xl{i}", (loc[0] + math.cos(a) * r, loc[1] + math.sin(a) * r, loc[2] + z * s), (0.035 * s,) * 3, glow(f"xlg{i % 4}", cols[i % 4], 6), seg=8)
    text3d("xstar", "*", (loc[0], loc[1], loc[2] + 2.35 * s), 0.6 * s, glow("starg", (1, 0.85, 0.3), 8), rot=(math.pi / 2, 0, -math.pi / 2), extrude=0.03)
    return R


def colonel():
    f = figure("shoup", skin="light", shirt=(0.16, 0.24, 0.42), shorts=(0.14, 0.2, 0.36), hair=(0.35, 0.3, 0.26), height=0.95,
               moustache=False, long_sleeves=True, long_pants=True, shoes=(0.05, 0.05, 0.05), slim=1.05)
    s = f["s"]; head = f["head"]
    cm = mat("capblue", (0.12, 0.18, 0.34), 0.6)
    cyl("cap_c", (0, 0, 0.2 * s), 0.215 * s, 0.12 * s, cm, head, verts=24)
    cyl("cap_top", (-0.01 * s, 0, 0.27 * s), 0.24 * s, 0.03 * s, cm, head, verts=24)
    ell("cap_brim", (0.17 * s, 0, 0.14 * s), (0.11 * s, 0.17 * s, 0.02 * s), BLACKP, head, rot=(0, 0.25, 0))
    ell("cap_badge", (0.215 * s, 0, 0.21 * s), (0.015 * s, 0.04 * s, 0.035 * s), GOLD, head)
    for sd in (-1, 1):
        box(f"epl{sd}", (0, 0.2 * sd * s, 0.66 * s), (0.14 * s, 0.1 * s, 0.025 * s), GOLD, f["body"], bevel=0.005)
    box("ribbons", (0.19 * s, 0.1 * s, 0.5 * s), (0.02 * s, 0.09 * s, 0.05 * s), mat("rib", (0.8, 0.15, 0.15), 0.5), f["body"], bevel=0)
    box("ribbons2", (0.19 * s, 0.1 * s, 0.45 * s), (0.02 * s, 0.09 * s, 0.035 * s), mat("rib2", (0.2, 0.4, 0.8), 0.5), f["body"], bevel=0)
    return f


def sleigh(name, s=1.0, m_body=None, m_deer=None):
    R = empty(name, (0, 0, -50))
    mb = m_body or mat("sleighred", (0.75, 0.05, 0.04), 0.35, spec=0.7)
    md = m_deer or mat("deer", (0.42, 0.26, 0.14), 0.7)
    box(name + "_b", (0, 0, 0.25 * s), (1.1 * s, 0.6 * s, 0.4 * s), mb, R, bevel=0.08 * s)
    box(name + "_back", (-0.45 * s, 0, 0.5 * s), (0.25 * s, 0.6 * s, 0.45 * s), mb, R, bevel=0.08 * s)
    for sd in (-1, 1):
        box(name + f"_run{sd}", (0.05 * s, sd * 0.28 * s, 0.0), (1.4 * s, 0.05 * s, 0.05 * s), GOLD if m_body is None else mb, R, bevel=0.01 * s)
    ell(name + "_sack", (-0.15 * s, 0, 0.6 * s), (0.3 * s, 0.25 * s, 0.25 * s), mat("sack", (0.6, 0.45, 0.3), 0.9) if m_body is None else mb, R)
    for i in range(4):
        x = (1.3 + (i // 2) * 0.75) * s; y = (0.18 if i % 2 else -0.18) * s
        ell(name + f"_d{i}", (x, y, 0.35 * s), (0.28 * s, 0.11 * s, 0.13 * s), md, R)
        ell(name + f"_dh{i}", (x + 0.27 * s, y, 0.55 * s), (0.08 * s, 0.06 * s, 0.07 * s), md, R)
        for sd in (-1, 1):
            box(name + f"_ant{i}{sd}", (x + 0.24 * s, y + sd * 0.04 * s, 0.68 * s), (0.02 * s, 0.02 * s, 0.14 * s), md, R, rot=(0.4 * sd, 0, 0), bevel=0)
        for lx in (-0.15, 0.15):
            box(name + f"_leg{i}{lx}", (x + lx * s, y, 0.17 * s), (0.03 * s, 0.03 * s, 0.2 * s), md, R, rot=(0, 0.6, 0), bevel=0)
    return R


# ------------------------------------------------------------------ build per shot
if SHOT in (1, 2):
    landscape(x0=3)
    room((0.78, 0.62, 0.45))
    box("table", (0.3, 0.55, 0.36), (0.9, 0.7, 0.06), WOOD, bevel=0.02)
    for dx in (-0.38, 0.38):
        for dy in (-0.28, 0.28): box(f"tl{dx}{dy}", (0.3 + dx, 0.55 + dy, 0.17), (0.05, 0.05, 0.34), WOOD, bevel=0)
    PH, RCV = phone("ph", (0.42, 0.75, 0.39), BLACKP)
    xmas_tree((1.2, -0.8, 0), 0.7)
    lamp = point("lamp", (-0.6, 0.6, 2.0), 60, (1, 0.8, 0.55), 0.4)
    point("treeglow", (0.8, -1.1, 1.0), 25, (1, 0.6, 0.3), 0.3)
    if SHOT == 1:
        BOY = figure("boy", skin="light", shirt=(0.75, 0.15, 0.12), shorts=(0.15, 0.2, 0.4), hair=(0.4, 0.25, 0.12), height=0.52,
                     moustache=False, long_sleeves=True, long_pants=True, shoes=(0.9, 0.9, 0.9))
        BOY["root"].location = (-0.05, 0.15, 0); BOY["root"].rotation_euler = (0, 0, math.pi - 0.35)
    else:
        NP = empty("news", (0.25, 0.45, 0.395)); NP.rotation_euler = (0, 0, -0.2)
        box("np", (0, 0, 0), (0.62, 0.46, 0.006), PAPER, NP, bevel=0)
        for i in range(9):
            box(f"col{i}", (-0.22 + (i % 3) * 0.0, 0.17 - (i // 3) * 0.0, 0), (0.001, 0.001, 0.001), INK, NP, bevel=0)
        for i in range(14):   # grey text lines in the side column
            box(f"ln{i}", (-0.24 + i * 0.032, -0.17, 0.004), (0.012, 0.09, 0.001), mat("grey", (0.45, 0.45, 0.45), 0.8), NP, bevel=0)
        rotz = (0, 0, -math.pi / 2)
        text3d("tx_sears", "SEARS", (-0.25, 0.05, 0.004), 0.05, INK, NP, rot=rotz)
        text3d("tx_santa", "SANTA", (-0.15, 0.05, 0.004), 0.11, RED, NP, rot=rotz)
        text3d("tx_call", "CALL ME!", (-0.04, 0.05, 0.004), 0.06, INK, NP, rot=rotz)
        text3d("tx_tel", "TEL. • • • • • •", (0.06, 0.05, 0.004), 0.045, INK, NP, rot=rotz)
        text3d("tx_kid", "KIDDIES, DIAL THE CORRECT NUMBER", (0.13, 0.05, 0.004), 0.022, INK, NP, rot=rotz)
        # little Santa drawing
        ell("sf", (0.0, 0.2, 0.006), (0.05, 0.05, 0.004), mat("skin_light", (0.93, 0.70, 0.56), 0.45), NP)
        ell("sb", (0.04, 0.2, 0.006), (0.05, 0.055, 0.004), mat("beard", (0.97, 0.97, 0.97), 0.6), NP)
        cone("sh", (-0.06, 0.2, 0.006), 0.05, 0, 0.09, RED, NP, rot=(0, math.pi / 2, math.pi), verts=12)
        RING = torus("ring", (0.06, 0.05, 0.01), 0.16, 0.008, glow("ringred", (1, 0.05, 0.03), 3), NP)
        RING.scale = (0.35, 1.0, 1.0)

if SHOT in (3, 4):
    landscape(x0=3, town=False)
    room((0.5, 0.56, 0.5), win_y=(0.4, 1.8), win_z=(0.9, 2.1))
    # big plexiglass tracking board on the left part of the back wall
    BOARD = empty("board", (1.72, -0.85, 1.45))
    box("bframe", (0, 0, 0), (0.04, 1.9, 1.3), mat("bfr", (0.15, 0.15, 0.17), 0.4, metal=0.6), BOARD, bevel=0.01)
    box("bglass", (-0.025, 0, 0), (0.01, 1.8, 1.2), glow("bglassg", (0.02, 0.08, 0.2), 1.5), BOARD, bevel=0)
    LAND = glow("landg", (0.1, 0.75, 0.9), 2.2)
    for (y, z, sy, sz) in ((-0.15, 0.05, 0.55, 0.32), (0.25, 0.25, 0.4, 0.2), (-0.5, 0.3, 0.25, 0.2), (0.05, -0.3, 0.25, 0.22), (0.35, -0.38, 0.12, 0.14)):
        ell(f"land{y}", (-0.03, y, z), (0.004, sy, sz), LAND, BOARD, seg=16)
    GRID = glow("gridg", (0.1, 0.35, 0.5), 1.2)
    for i in range(7): box(f"gv{i}", (-0.032, -0.78 + i * 0.26, 0), (0.002, 0.006, 1.15), GRID, BOARD, bevel=0)
    for i in range(5): box(f"gh{i}", (-0.032, 0, -0.48 + i * 0.24), (0.002, 1.75, 0.006), GRID, BOARD, bevel=0)
    text3d("btitle", "CONAD", (-0.04, 0, 0.53), 0.09, glow("bt", (1, 0.85, 0.3), 3), BOARD, rot=(math.pi / 2, 0, -math.pi / 2))
    BL = [ell(f"blip{i}", (-0.04, -0.6 + i * 0.4, -0.1 + 0.2 * (i % 2)), (0.01, 0.025, 0.025), glow("blipg", (0.3, 1, 0.4), 5), BOARD, seg=8) for i in range(4)]
    SL = sleigh("bsleigh", 0.22, glow("sleighg", (1, 0.8, 0.25), 6), glow("sleighg", (1, 0.8, 0.25), 6))
    TRAIL = [ell(f"tr{i}", (0, 0, -50), (0.01, 0.028, 0.028), glow("trg", (1, 0.7, 0.2), 5), seg=8) for i in range(14)]
    # desk with phones
    box("desk", (0.35, 0.0, 0.42), (0.75, 1.5, 0.06), mat("deskm", (0.3, 0.32, 0.3), 0.5, metal=0.3), bevel=0.02)
    box("desk_b", (0.35, 0.0, 0.2), (0.7, 1.45, 0.4), mat("deskm2", (0.22, 0.24, 0.22), 0.6, metal=0.3), bevel=0.02)
    RPH, RRCV = phone("redph", (0.1, -0.35, 0.45), RED)
    phone("blkph", (0.2, 0.45, 0.45), BLACKP)
    MIC = empty("mic", (0.05, 0.12, 0.45))
    cyl("mic_b", (0, 0, 0.01), 0.06, 0.02, BLACKP, MIC); cyl("mic_s", (0, 0, 0.12), 0.01, 0.22, mat("chrome", (0.8, 0.8, 0.85), 0.2, metal=1), MIC)
    ell("mic_h", (0, 0, 0.26), (0.04, 0.05, 0.06), mat("chrome", (0.8, 0.8, 0.85), 0.2, metal=1), MIC)
    text3d("onair", "ON AIR", (1.73, 1.1, 2.35), 0.12, glow("onairg", (1, 0.15, 0.1), 0.2), rot=(math.pi / 2, 0, -math.pi / 2))
    COL = colonel(); COL["root"].location = (0.95, -0.15, 0); COL["root"].rotation_euler = (0, 0, math.pi)
    REDL = point("redl", (0.05, -0.35, 0.8), 0, (1, 0.1, 0.05), 0.2)
    point("ceil", (0.0, 0.0, 2.5), 70, (1, 0.92, 0.8), 0.6)
    point("boardglow", (1.3, -0.85, 1.4), 18, (0.3, 0.7, 1.0), 0.6)

if SHOT == 5:
    landscape(x0=-10)
    # radar dish on a hill in front of the mountains
    ell("hill", (30, -8, -6), (18, 14, 8), SNOW, seg=32)
    RAD = empty("radar", (30, -8, 1.8))
    cyl("rad_post", (0, 0, 0.6), 0.25, 1.6, mat("radw", (0.85, 0.85, 0.8), 0.5), RAD)
    DISH = empty("dish", (0, 0, 1.6), RAD)
    ell("dish_m", (0.2, 0, 0.8), (0.25, 1.6, 1.0), mat("radw", (0.85, 0.85, 0.8), 0.5), DISH, rot=(0, -0.3, 0))
    ell("radlight", (0, 0, 2.5), (0.15, 0.15, 0.15), glow("radl", (1, 0.1, 0.05), 6), RAD, seg=8)
    SL = sleigh("sleigh", 3.6)
    TRAIL = [ell(f"tr{i}", (0, 0, -50), (0.18, 0.18, 0.18), glow("trg", (1, 0.75, 0.3), 6), seg=8) for i in range(24)]
    for i in range(6): point(f"town{i}", (rng.uniform(5, 40), rng.uniform(-20, 20), 3), 300, (1, 0.7, 0.35), 1)


def talk(f, t, on, ph=0.0):
    mouth_open(f, (0.5 + 0.5 * math.sin(t * 17 + ph)) * 0.8 if on else 0.1)


def hold_receiver(f, rcv, arm="L"):
    """lift the receiver to the ear (arm L = figure's left = -Y when facing camera)."""
    sh, el, hand = f["arms"][arm]
    sg = 1 if arm == "L" else -1
    sh.rotation_euler = (0.2 * sg, -1.05, 0); el.rotation_euler = (0, -2.25, 0)
    bpy.context.view_layer.update()
    s = f["s"]; side = -1 if arm == "L" else 1
    hw = hand.matrix_world.translation; hp = f["head"].matrix_world.translation
    rcv.parent = None
    rcv.location = (lerp(hw.x, hp.x, 0.35) - 0.04 * s, lerp(hw.y, hp.y + side * 0.2 * s, 0.6), lerp(hw.z, hp.z, 0.5) + 0.02 * s)
    rcv.rotation_euler = (side * 1.3, 0, 0)
    rcv.scale = (0.8, 0.8, 0.8) if s < 0.7 else (1, 1, 1)


# ------------------------------------------------------------------ shots
def shot1(t, D):
    # hook: a little boy on the phone next to the Christmas tree, snowy town through the window
    pose_stand(BOY); BOY["body"].location.z += 0.01 * math.sin(t * 5)
    hold_receiver(BOY, RCV, "L")
    talk(BOY, t, True)
    BOY["head"].rotation_euler = (0.08 * math.sin(t * 2), -0.05, 0.1)
    k = ease(t / D)
    look(cam, vlerp((-2.6, -0.9, 1.05), (-1.55, -0.45, 0.85), k), vlerp((0.4, 0.05, 0.75), (0.2, 0.1, 0.72), k), lens=28)


def shot2(t, D):
    # the newspaper ad on the table; at the punch a red ring circles the phone number
    a = t - PUNCH2
    r = pop(a / 0.4) if a > 0 else 0
    RING.scale = (0.35 * max(r, 0.001), max(r, 0.001), 1.0)
    RING.location.z = 0.01 if a > 0 else -5
    k = ease(t / D)
    look(cam, vlerp((-0.45, 0.25, 1.15), (-0.2, 0.35, 0.95), k), vlerp((0.3, 0.45, 0.42), (0.28, 0.45, 0.4), k), lens=30, focus=None)
    if 0 < a < 0.4:
        cam.location.z += 0.006 * math.sin(t * 60)


def colonel_idle(t):
    pose_stand(COL)
    COL["head"].rotation_euler = (0, 0.05, 0.05 * math.sin(t * 1.3))


def shot3(t, D):
    # the red phone rings at CONAD; the colonel picks it up; punch: it's a little kid asking for Santa
    colonel_idle(t)
    ANS = 1.2
    if t < ANS:
        RPH.location.z = 0.45 + 0.012 * abs(math.sin(t * 40)); RPH.rotation_euler = (0.06 * math.sin(t * 45), 0, 0)
        REDL.data.energy = 40 * (0.5 + 0.5 * math.sin(t * 20))
        RRCV.parent = RPH; RRCV.location = (0, 0, 0.18); RRCV.rotation_euler = (0, 0, 0)
        COL["head"].rotation_euler = (0, 0.25, 0.3)
    else:
        RPH.location.z = 0.45; RPH.rotation_euler = (0, 0, 0); REDL.data.energy = 6
        hold_receiver(COL, RRCV, "L")
        talk(COL, t, ANS + 0.3 < t < 3.5)
    a = t - PUNCH3
    if a > 0:   # surprise: eyebrows up, eyes wide, head tilt back
        COL["head"].rotation_euler = (0.12, -0.12, 0.0)
        for n in ("shoup_brow1", "shoup_brow-1"): bpy.data.objects[n].location.z = 0.16 * COL["s"]
        for n in ("shoup_eye1", "shoup_eye-1"): bpy.data.objects[n].scale = (0.05 * COL["s"], 0.05 * COL["s"], 0.07 * COL["s"])
        mouth_open(COL, 0.9)
    for i, b in enumerate(BL):
        b.location.y = -0.6 + i * 0.4 + 0.05 * math.sin(t * 0.8 + i)
    k = ease(t / D)
    P0 = vlerp((-2.3, -0.9, 1.45), (-1.7, -0.6, 1.45), k)
    if a > 0:
        b = ease(a / 0.6); look(cam, vlerp(P0, (-0.65, -0.3, 1.62), b), vlerp((0.6, -0.2, 1.2), (0.95, -0.18, 1.62), b), lens=30)
    else:
        look(cam, P0, (0.6, -0.2, 1.2), lens=30)
    if 0 < a < 0.45:
        cam.location.z += 0.012 * math.sin(t * 60); cam.location.y += 0.01 * math.cos(t * 47)


def shot4(t, D):
    # "ho ho ho": the colonel laughs on the phone; punch: on Christmas Eve a glowing sleigh flies across the board, he speaks into the radio mic
    colonel_idle(t)
    a = t - PUNCH4
    if a < 0:
        hold_receiver(COL, RRCV, "L")
        lau = 0.5 + 0.5 * math.sin(t * 14)
        COL["body"].location.z += 0.012 * lau; COL["head"].rotation_euler = (0, -0.25 - 0.08 * lau, 0.05)
        mouth_open(COL, 0.4 + 0.5 * lau if 1.0 < t < 4.0 else 0.15)
        sh, el, _ = COL["arms"]["R"]; sh.rotation_euler = (0.3, -0.6, 0); el.rotation_euler = (0, -1.3, 0)   # hand on belly
        SL.location = (0, 0, -50)
    else:
        RRCV.parent = RPH; RRCV.location = (0, 0, 0.18); RRCV.rotation_euler = (0, 0, 0); RRCV.scale = (1, 1, 1)
        COL["head"].rotation_euler = (0, 0.2, 0.25); talk(COL, t, a < 4.5, 1.0)
        COL["body"].rotation_euler = (0, 0.25, 0)
        sh, el, _ = COL["arms"]["R"]; sh.rotation_euler = (2.2, 0.0, 0); el.rotation_euler = (0.3, -0.4, 0)   # points at the board
        bpy.data.objects["onair"].data.materials[0].node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"].default_value = 6
        u = min(1, a / 5.2)
        bp = BOARD.matrix_world
        y = lerp(0.75, -0.55, u); z = 0.35 * math.sin(u * math.pi) - 0.1
        SL.location = bp @ Vector((-0.06, y, z)); SL.rotation_euler = (math.pi / 2, 0, -math.pi / 2) ; SL.rotation_euler = (0, 0, -math.pi / 2)
        SL.scale = (max(pop(a / 0.4), 0.001),) * 3
        for i, tr in enumerate(TRAIL):
            uu = u - (i + 1) * 0.025
            if uu < 0: tr.location = (0, 0, -50); continue
            tr.location = bp @ Vector((-0.045, lerp(0.75, -0.55, uu) + 0.05, 0.35 * math.sin(uu * math.pi) - 0.1))
    k = ease(t / D)
    if a < 0:
        look(cam, vlerp((-1.6, -0.25, 1.55), (-1.35, -0.4, 1.5), k), (0.95, -0.15, 1.5), lens=30)
    else:
        b = ease(a / 0.8)
        look(cam, vlerp((-1.35, -0.4, 1.5), (-0.35, -1.05, 1.45), b), vlerp((0.95, -0.15, 1.5), (1.7, -0.8, 1.42), b), lens=26)
    if 0 < a < 0.45:
        cam.location.z += 0.01 * math.sin(t * 60); cam.location.y += 0.008 * math.cos(t * 47)


def shot5(t, D):
    # closing: Santa's sleigh crosses the moon over the snowy town while the radar dish turns
    DISH.rotation_euler = (0, 0, 0.6 * t)
    u = t / D
    p = Vector((lerp(40, 50, u), lerp(-30, 40, u), lerp(14, 22, u) + 1.5 * math.sin(t * 2)))
    SL.location = p; SL.rotation_euler = (0, -0.1, math.radians(78))
    for i, tr in enumerate(TRAIL):
        uu = u - (i + 1) * 0.012
        if uu < 0: tr.location = (0, 0, -50); continue
        tr.location = (lerp(40, 50, uu) - 1.5, lerp(-30, 40, uu), lerp(14, 22, uu) + 1.5 * math.sin((uu * D) * 2) + 0.3)
        tr.scale = (0.25 * (1 - i / 24),) * 3
    k = ease(u)
    look(cam, vlerp((-28, 6, 4.0), (-24, 2, 9.0), k), vlerp((45, 4, 13), (55, 10, 18), k), lens=26)


FN = {1: shot1, 2: shot2, 3: shot3, 4: shot4, 5: shot5}[SHOT]
cam.data.dof.aperture_fstop = {1: 4, 2: 2.8, 3: 4, 4: 4, 5: 16}[SHOT]
cam.data.shift_y = {1: 0.0, 2: 0.0, 3: -0.04, 4: -0.04, 5: 0.0}[SHOT]
cam.data.clip_end = 3000
od = os.path.join(OUT, f"s{SHOT}"); os.makedirs(od, exist_ok=True)
nfr = int(round(DUR * FPS))
frames = range(nfr) if not PREVIEW else sorted(set([0, nfr // 3, 2 * nfr // 3, nfr - 1] + ([int((PUNCH2 if SHOT == 2 else PUNCH3 if SHOT == 3 else PUNCH4) * FPS) + 3] if SHOT in (2, 3, 4) else [])))
T0 = time.time()
for fi in frames:
    path = os.path.join(od, f"{fi + 1:04d}.jpg")
    if os.path.exists(path) and not PREVIEW: continue
    FN(fi / FPS, DUR)
    bpy.context.view_layer.update()
    FN(fi / FPS, DUR)
    bpy.context.view_layer.update()
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
print(f"SHOT {SHOT} done {len(frames)} frames in {time.time() - T0:.0f}s")
