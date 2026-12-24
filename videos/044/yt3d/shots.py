"""Render one shot of the 3D short 044: Gemini 6, 16 Dec 1965 - two NASA astronauts reported an "object" in polar orbit
and then played Jingle Bells on a smuggled-aboard harmonica and sleigh bells (first music played in space).
Toy-diorama look, Blender Cycles. Orbit above Earth: blue planet with clouds, glowing atmosphere limb (horizon),
starfield, sun.  usage: python3.11 shots.py -- SHOT OUTDIR [fps] [preview]"""
import sys, os, time, math, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector, Euler
from world import *

args = sys.argv[sys.argv.index("--") + 1:]
SHOT = int(args[0]); OUT = args[1]; FPS = int(args[2]) if len(args) > 2 else 10
PREVIEW = len(args) > 3 and args[3] == "preview"
DUR = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "durs.json")))[str(SHOT)]
PUNCH3 = 6.64; PUNCH4 = 4.88

bpy.ops.wm.read_factory_settings(use_empty=True)
cam, sun = setup_render(res=(432, 768), samples=8)
rng = random.Random(5)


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


# ------------------------------------------------------------------ space: stars, sun, Earth
def space_world():
    w = bpy.context.scene.world; N = w.node_tree.nodes; L = w.node_tree.links
    for n in list(N):
        if n.type not in ("BACKGROUND", "OUTPUT_WORLD"): N.remove(n)
    bg = N.get("Background")
    tc = N.new("ShaderNodeTexCoord")
    vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 160
    L.new(tc.outputs["Generated"], vo.inputs["Vector"])
    cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[0].color = (1, 1, 1, 1)
    cr.color_ramp.elements[1].position = 0.05; cr.color_ramp.elements[1].color = (0, 0, 0, 1)
    L.new(vo.outputs["Distance"], cr.inputs["Fac"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 18
    L.new(tc.outputs["Generated"], nz.inputs["Vector"])
    mx = N.new("ShaderNodeMath"); mx.operation = "MULTIPLY"
    L.new(cr.outputs["Color"], mx.inputs[0]); L.new(nz.outputs["Fac"], mx.inputs[1])
    ad = N.new("ShaderNodeMix"); ad.data_type = "RGBA"; ad.blend_type = "ADD"; ad.inputs["Factor"].default_value = 1.0
    ad.inputs[6].default_value = (0.0008, 0.0012, 0.004, 1)
    L.new(mx.outputs[0], ad.inputs[7])
    L.new(ad.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = 6.0


def earth_mat():
    m = bpy.data.materials.new("earth"); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; b = N.get("Principled BSDF")
    tc = N.new("ShaderNodeTexCoord")
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.6; nz.inputs["Detail"].default_value = 8; nz.inputs["Roughness"].default_value = 0.6
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    # object coords span +-1 on the unit sphere scaled up, so scale noise down
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (4.0, 4.0, 4.0)
    L.new(tc.outputs["Object"], mp.inputs["Vector"]); L.new(mp.outputs["Vector"], nz.inputs["Vector"])
    cr = N.new("ShaderNodeValToRGB"); E = cr.color_ramp.elements
    E[0].position = 0.5; E[0].color = (0.01, 0.05, 0.2, 1)
    e = E.new(0.53); e.color = (0.55, 0.48, 0.3, 1)
    e = E.new(0.58); e.color = (0.12, 0.28, 0.08, 1)
    E[-1].position = 0.75; E[-1].color = (0.32, 0.25, 0.14, 1)
    L.new(nz.outputs["Fac"], cr.inputs["Fac"]); L.new(cr.outputs["Color"], b.inputs["Base Color"])
    rr = N.new("ShaderNodeMapRange"); rr.inputs[1].default_value = 0.5; rr.inputs[2].default_value = 0.53; rr.inputs[3].default_value = 0.12; rr.inputs[4].default_value = 0.85
    L.new(nz.outputs["Fac"], rr.inputs[0]); L.new(rr.outputs[0], b.inputs["Roughness"])
    return m


def cloud_mat():
    m = bpy.data.materials.new("clouds"); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    out = N.get("Material Output"); b = N.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (1, 1, 1, 1); b.inputs["Roughness"].default_value = 0.9
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.name = "cmap"; mp.inputs["Scale"].default_value = (14.0, 14.0, 14.0)
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.5; nz.inputs["Detail"].default_value = 10
    L.new(tc.outputs["Object"], mp.inputs["Vector"]); L.new(mp.outputs["Vector"], nz.inputs["Vector"])
    cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = 0.52; cr.color_ramp.elements[1].position = 0.68
    L.new(nz.outputs["Fac"], cr.inputs["Fac"])
    tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader")
    L.new(cr.outputs["Color"], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(b.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs["Surface"])
    return m


def atmo_mat():
    m = bpy.data.materials.new("atmo"); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; out = N.get("Material Output")
    N.remove(N.get("Principled BSDF"))
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 2.2
    L.new(lw.outputs["Facing"], pw.inputs[0])
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.25, 0.55, 1.0, 1); em.inputs["Strength"].default_value = 3.0
    tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader")
    L.new(pw.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs["Surface"])
    return m


R_E = 200.0; EC = (60.0, 0.0, -R_E - 30.0) if SHOT not in (3, 4) else (100.0, 0.0, -R_E + 0.4)
def earth():
    e = ell("earth", EC, (R_E,) * 3, earth_mat(), seg=128)
    c = ell("clouds", EC, (R_E + 0.6,) * 3, cloud_mat(), seg=128)
    a = ell("atmo", EC, (R_E + 3.0,) * 3, atmo_mat(), seg=128)
    return e, c


space_world()
sun.rotation_euler = Euler((math.radians(70), 0, math.radians(-60))); sun.data.energy = 4.5; sun.data.color = (1.0, 0.95, 0.88); sun.data.angle = math.radians(1.0)
EARTH, CLOUDS = earth()
SUNDISC = ell("sundisc", (900, -600, 60), (14, 14, 14), glow("sung", (1.0, 0.92, 0.75), 30), seg=24)

BLACK = mat("capblack", (0.03, 0.03, 0.035), 0.35, spec=0.6)
WHITE = mat("capwhite", (0.9, 0.9, 0.88), 0.45)
SILVER = mat("silver", (0.85, 0.86, 0.9), 0.18, metal=1.0)
GOLD = mat("gold", (1.0, 0.72, 0.2), 0.22, metal=1.0)
GLASS = mat("glassdark", (0.02, 0.04, 0.07), 0.05, spec=1.0)
NOTEM = glow("noteg", (1.0, 0.62, 0.08), 1.6)
REDG = glow("redufo", (1.0, 0.08, 0.04), 4)


def cone(name, loc, r1, r2, depth, m, parent=None, rot=(0, 0, 0), verts=48):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth)
    o = bpy.context.object; o.name = name; bpy.ops.object.shade_smooth(); o.data.materials.append(m)
    if parent is not None: o.parent = parent
    o.location = loc; o.rotation_euler = rot
    return o


def capsule(name, loc):
    """Gemini-like two-seat spacecraft, nose toward +X."""
    R = empty(name, loc)
    Y = (0, math.pi / 2, 0)
    cone(name + "_cm", (0, 0, 0), 1.15, 0.52, 3.0, BLACK, R, Y)
    cone(name + "_ad", (-2.65, 0, 0), 1.52, 1.15, 2.3, WHITE, R, Y)
    cyl(name + "_nose", (1.85, 0, 0), 0.46, 0.75, BLACK, R, rot=Y, verts=32)
    cyl(name + "_tip", (2.3, 0, 0), 0.3, 0.2, SILVER, R, rot=Y, verts=24)
    for sd in (-1, 1):   # two windows on top
        box(name + f"_win{sd}", (0.55, sd * 0.33, 0.78), (0.55, 0.3, 0.06), GLASS, R, rot=(0, -0.2, 0), bevel=0.03)
        box(name + f"_wfr{sd}", (0.55, sd * 0.33, 0.765), (0.62, 0.37, 0.05), SILVER, R, rot=(0, -0.2, 0), bevel=0.02)
    torus(name + "_ring", (-1.5, 0, 0), 1.17, 0.05, SILVER, R, rot=Y)
    for i in range(3): torus(name + f"_band{i}", (-1.9 - i * 0.6, 0, 0), 1.24 + i * 0.13, 0.025, mat("adband", (0.6, 0.6, 0.6), 0.4), R, rot=Y)
    return R


def note(name, parent=None):
    R = empty(name, (0, 0, -50), parent)
    ell(name + "_h", (0, 0, 0), (0.14, 0.1, 0.1), NOTEM, R, rot=(0.4, 0, 0), seg=12)
    box(name + "_s", (0, 0.09, 0.28), (0.025, 0.025, 0.56), NOTEM, R, bevel=0)
    box(name + "_f", (0, 0.16, 0.5), (0.025, 0.14, 0.05), NOTEM, R, rot=(0.6, 0, 0), bevel=0)
    return R


def harmonica(name, loc, s=1.0, parent=None):
    R = empty(name, loc, parent)
    box(name + "_b", (0, 0, 0), (0.07 * s, 0.32 * s, 0.07 * s), SILVER, R, bevel=0.012 * s)
    box(name + "_c", (0.002 * s, 0, 0), (0.073 * s, 0.31 * s, 0.03 * s), mat("comb", (0.25, 0.12, 0.05), 0.5), R, bevel=0)
    for i in range(8):
        box(name + f"_h{i}", (0.037 * s, (-0.13 + i * 0.037) * s, 0), (0.005 * s, 0.02 * s, 0.018 * s), mat("hole", (0.02, 0.02, 0.02), 0.6), R, bevel=0)
    return R


def bells(name, loc, s=1.0, parent=None):
    R = empty(name, loc, parent)
    torus(name + "_strap", (0, 0, 0), 0.22 * s, 0.018 * s, mat("strap", (0.7, 0.08, 0.08), 0.6), R, rot=(math.pi / 2, 0, 0))
    for i in range(5):
        a = i / 5 * math.tau
        ell(name + f"_b{i}", (math.cos(a) * 0.22 * s, 0, math.sin(a) * 0.22 * s), (0.065 * s,) * 3, GOLD, R, seg=16)
    return R


def astronaut(name, height=0.62):
    f = figure(name, skin="light", shirt=(0.82, 0.82, 0.8), shorts=(0.78, 0.78, 0.76), hair=(0.25, 0.17, 0.1), height=height,
               moustache=False, hat=None, long_sleeves=True, long_pants=True, shoes=(0.3, 0.3, 0.32), slim=1.1)
    s = f["s"]
    ell(name + "_set", (0.0, 0, 0.17 * s), (0.05 * s, 0.23 * s, 0.04 * s), mat("headset", (0.1, 0.1, 0.1), 0.4), f["head"])
    for sd in (-1, 1): ell(name + f"_ep{sd}", (0, sd * 0.21 * s, 0.0), (0.06 * s, 0.04 * s, 0.07 * s), mat("headset", (0.1, 0.1, 0.1), 0.4), f["head"])
    torus(name + "_neck", (0, 0, -0.2 * s), 0.17 * s, 0.035 * s, SILVER, f["head"])
    box(name + "_patch", (0.2 * s, -0.12 * s, 0.5 * s), (0.02 * s, 0.07 * s, 0.05 * s), mat("patch", (0.1, 0.2, 0.55), 0.5), f["body"], bevel=0)
    return f


UFO = None; UFOL = None
def red_object(loc):
    global UFO, UFOL
    UFO = ell("ufo", loc, (0.9, 0.9, 0.9), REDG, seg=16)
    UFOL = point("ufol", loc, 0, (1, 0.15, 0.1), 1.0)


# ------------------------------------------------------------------ build per shot
NOTES = []
if SHOT in (1, 2, 5):
    CAP = capsule("gemini", (0, 0, 0))
    red_object((60, 22, 6) if SHOT == 1 else (60, 40, 8))
    point("capkey", (-4, -6, 4), 300, (1, 0.95, 0.9), 1.0)
    if SHOT == 5:
        NOTES = [note(f"n{i}") for i in range(14)]

if SHOT in (3, 4):
    # cutaway crew cabin (open toward -X so we can see in), Earth limb beyond the low back wall
    CAB = empty("cabin", (0, 0, 0))
    IW = mat("cabwall", (0.18, 0.19, 0.2), 0.6); PANEL = mat("panel", (0.1, 0.1, 0.11), 0.5)
    box("floor", (0, 0, -0.05), (1.8, 1.8, 0.1), IW, CAB)
    box("back", (0.85, 0, 0.55), (0.1, 1.8, 1.1), IW, CAB)
    for sd in (-1, 1):
        box(f"side{sd}", (0.1, sd * 0.9, 0.5), (1.6, 0.08, 1.0), IW, CAB)
        box(f"winpost{sd}", (0.85, sd * 0.88, 1.35), (0.08, 0.06, 0.6), SILVER, CAB, bevel=0.01)
    box("winsill", (0.85, 0, 1.12), (0.12, 1.8, 0.06), SILVER, CAB, bevel=0.01)
    box("wintop", (0.85, 0, 1.66), (0.12, 1.8, 0.06), SILVER, CAB, bevel=0.01)
    box("winmid", (0.85, 0, 1.39), (0.08, 0.06, 0.55), SILVER, CAB, bevel=0.01)
    for sd in (-1, 1):
        box(f"seat{sd}", (0.45, sd * 0.38, 0.32), (0.5, 0.5, 0.12), mat("seat", (0.35, 0.33, 0.3), 0.7), CAB)
        box(f"seatb{sd}", (0.72, sd * 0.38, 0.65), (0.1, 0.5, 0.7), mat("seat", (0.35, 0.33, 0.3), 0.7), CAB)
    box("console", (-0.6, 0, 0.2), (0.3, 1.4, 0.4), PANEL, CAB, rot=(0, -0.25, 0))
    for i in range(18):
        c = [(1, 0.2, 0.1), (0.2, 1, 0.3), (1, 0.8, 0.2), (0.3, 0.6, 1)][i % 4]
        box(f"btn{i}", (-0.52, -0.6 + (i % 9) * 0.15, 0.3 + (i // 9) * 0.1), (0.03, 0.05, 0.04), glow(f"btn{i % 4}", c, 3), CAB, rot=(0, -0.25, 0), bevel=0)
    for i in range(4):
        cyl(f"dial{i}", (-0.5, -0.45 + i * 0.3, 0.24), 0.05, 0.02, glow("dialg", (0.6, 1.0, 0.7), 1.5), CAB, rot=(0, math.pi / 2 - 0.25, 0), verts=16)
    SCH = astronaut("schirra"); STA = astronaut("stafford")
    for f, sd in ((SCH, 1), (STA, -1)):
        f["root"].location = (0.45, sd * 0.38, 0.1); f["root"].rotation_euler = (0, 0, math.pi)
    HARM = harmonica("harm", (0, 0, -50), 1.0)
    BELL = bells("bell", (0, 0, -50), 1.0)
    NOTES = [note(f"n{i}") for i in range(16)]
    red_object((70, -14, -2.5))
    point("cabkey", (-1.4, -0.6, 2.0), 90, (1, 0.92, 0.8), 0.5)
    point("cabfill", (-1.2, 0.8, 1.2), 30, (0.6, 0.75, 1.0), 0.5)
    for n in NOTES:
        for c in n.children: c.scale = tuple(v * 0.45 for v in c.scale)


def talk(f, t, on, ph=0.0):
    mouth_open(f, (0.5 + 0.5 * math.sin(t * 17 + ph)) * 0.8 if on else 0.0)


def blink_ufo(t, base=1.0):
    k = 0.5 + 0.5 * math.sin(t * 9)
    UFO.scale = (base * (0.8 + 0.3 * k),) * 3
    UFOL.data.energy = 2e4 * k * base


def fly_notes(t0, t, origin, spread=1.0, speed=1.0, size=1.0):
    for i, n in enumerate(NOTES):
        a = t - t0 - i * 0.12
        if a <= 0: n.location = (0, 0, -50); continue
        ang = i * 2.39
        r = speed * a
        n.location = (origin[0] + r * 0.6 * spread, origin[1] + math.cos(ang) * r * 0.8 * spread, origin[2] + math.sin(ang) * r * 0.5 * spread + 0.15 * a)
        sc = size * min(1, a / 0.3); n.scale = (max(sc, 0.001),) * 3
        n.rotation_euler = (0.3 * math.sin(a * 3 + i), 0, a * 1.5 + i)


def sit(f, t, ph):
    pose_sit(f); f["root"].location.z = 0.1
    f["head"].rotation_euler = (0, 0.05, 0.1 * math.sin(t * 1.2 + ph))
    for key in ("L", "R"):
        sh, el, _ = f["arms"][key]; sh.rotation_euler = (0, -0.9, 0); el.rotation_euler = (0, -0.8, 0)


# ------------------------------------------------------------------ shots
def shot1(t, D):
    # hook: the little capsule over the blue Earth; a red light blinks out in the dark
    CAP.rotation_euler = (0.05 * math.sin(t), 0, 0.02 * t)
    CLOUDS.rotation_euler = (0, 0.002 * t, 0)
    blink_ufo(t, 0.4 + 0.8 * ease(t / D))
    k = ease(t / D)
    look(cam, vlerp((-15.0, -10.5, 3.6), (-12.0, -8.0, 2.8), k), vlerp((-0.5, 0.0, -0.8), (2.5, 1.0, -0.4), k), lens=24)


def shot2(t, D):
    # December 1965: wide orbit view, the capsule glides past the Earth limb, sun just above the horizon
    CAP.location = (lerp(-2, 2, t / D), 0, 0); CAP.rotation_euler = (0.1 * t, 0, 0)
    CLOUDS.rotation_euler = (0, 0.003 * t, 0)
    UFO.location = (0, 0, -500); UFOL.data.energy = 0
    k = ease(t / D)
    look(cam, vlerp((-5.0, 11.0, 1.8), (-9.0, 9.0, 3.2), k), vlerp((CAP.location.x - 0.5, 0.0, -0.6), (CAP.location.x + 1.5, -1.0, -1.2), k), lens=24)


def shot3(t, D):
    # inside: Stafford talks on the radio, a red light blinks outside the window; at the punch Schirra pulls out the harmonica
    sit(SCH, t, 0.0); sit(STA, t, 1.3)
    a = t - PUNCH3
    talk(STA, t, t < PUNCH3 - 0.4)
    sh, el, _ = STA["arms"]["L"]; sh.rotation_euler = (0.4, -1.4, 0); el.rotation_euler = (0, -1.6, 0)   # hand on the headset
    if t < PUNCH3:
        STA["head"].rotation_euler = (0, -0.15, 0.25)   # looks out the window
        blink_ufo(t, 0.8)
        HARM.location = (0, 0, -50); BELL.location = (0, 0, -50)
    else:
        blink_ufo(t, 0.8 * max(0, 1 - a / 0.8))
        # Schirra plays the harmonica, Stafford shakes the bells
        HARM.parent = None; r = pop(a / 0.5)
        h = SCH["head"]; hp = h.matrix_world.translation
        HARM.location = (hp.x - 0.17, hp.y, hp.z - 0.07); HARM.rotation_euler = (0, 0, 0.1 * math.sin(a * 6)); HARM.scale = (max(r, 0.001),) * 3
        for key in ("L", "R"):
            sh, el, _ = SCH["arms"][key]; sh.rotation_euler = (0, -1.25, 0); el.rotation_euler = (0, -1.75, 0)
        sh, el, _ = STA["arms"]["R"]; sh.rotation_euler = (0.3 * math.sin(a * 14), -1.3, 0); el.rotation_euler = (0, -0.9, 0)
        hp2 = STA["arms"]["R"][2].matrix_world.translation
        BELL.location = (hp2.x - 0.05, hp2.y, hp2.z + 0.08); BELL.scale = (max(r, 0.001) * 0.6,) * 3; BELL.rotation_euler = (0.4 * math.sin(a * 14), 0, 0)
        SCH["head"].rotation_euler = (0, 0.1, 0.05 * math.sin(a * 5)); STA["head"].rotation_euler = (0, 0, 0.15 * math.sin(a * 4))
        fly_notes(PUNCH3, t, (hp.x - 0.2, hp.y, hp.z), spread=0.9, speed=0.9, size=1.0)
    k = ease(t / D)
    P0 = vlerp((-2.9, -1.3, 1.75), (-2.3, -0.9, 1.6), k)
    if a > 0:
        b = ease(a / 0.6); look(cam, vlerp(P0, (-1.7, -0.5, 1.45), b), vlerp((0.5, 0.0, 0.95), (0.4, 0.2, 1.0), b), lens=28)
    else:
        look(cam, P0, (0.5, 0.0, 0.95), lens=28)
    if 0 < a < 0.45:
        cam.location.z += 0.012 * math.sin(t * 60); cam.location.y += 0.01 * math.cos(t * 47)


def shot4(t, D):
    # close: harmonica and bells float in zero-g on a dental-floss string; at "first song in space" notes burst out
    sit(SCH, t, 0.0); sit(STA, t, 1.3)
    talk(SCH, t, False); talk(STA, t, False)
    HARM.location = (-0.5, 0.02, 1.16 + 0.04 * math.sin(t * 1.3)); HARM.rotation_euler = (0.3 * math.sin(t * 0.7), 0.2, 0.5 + 0.25 * t)
    HARM.scale = (0.85,) * 3
    BELL.location = (-0.5, 0.42, 1.34 + 0.05 * math.sin(t * 1.1 + 1)); BELL.rotation_euler = (0.3 * t, 0.2 * math.sin(t), 0.2); BELL.scale = (0.8,) * 3
    a = t - PUNCH4
    if a > 0:
        fly_notes(PUNCH4, t, (-0.45, -0.12, 1.25), spread=1.0, speed=1.2, size=0.8)
        for f in (SCH, STA):
            f["head"].rotation_euler = (0, -0.2, 0); mouth_open(f, 0.8)
            for key in ("L", "R"):
                sh, el, _ = f["arms"][key]; sh.rotation_euler = (0, -2.6, 0); el.rotation_euler = (0, -0.3, 0)
    else:
        fly_notes(99, t, (0, 0, 0))
    k = ease(t / D)
    look(cam, vlerp((-1.55, -0.55, 1.45), (-1.35, -0.3, 1.5), k), vlerp((-0.4, 0.05, 1.25), (0.2, 0.1, 1.3), k), lens=30, focus=1.1)
    if 0 < a < 0.45:
        cam.location.z += 0.01 * math.sin(t * 60); cam.location.y += 0.008 * math.cos(t * 47)


def shot5(t, D):
    # closing: golden notes stream out of the capsule above the Earth, camera rises toward the sunrise on the horizon
    CAP.rotation_euler = (0.08 * t, 0, 0)
    UFO.location = (0, 0, -500); UFOL.data.energy = 0
    fly_notes(-1.0, t, (0.6, 0, 0.9), spread=1.4, speed=1.6, size=2.2)
    k = ease(t / D)
    look(cam, vlerp((-12.0, -8.0, 2.4), (-16.0, -9.0, 5.0), k), vlerp((0.5, 0.0, -0.3), (6.0, -1.0, 0.5), k), lens=24)


FN = {1: shot1, 2: shot2, 3: shot3, 4: shot4, 5: shot5}[SHOT]
cam.data.shift_y = {1: 0.04, 2: 0.0, 3: -0.06, 4: 0.06, 5: 0.0}[SHOT]
cam.data.dof.aperture_fstop = {1: 8, 2: 16, 3: 4, 4: 2.8, 5: 12}[SHOT]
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
    FN(fi / FPS, DUR)   # second pass so world-space hand positions are current
    bpy.context.view_layer.update()
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
print(f"SHOT {SHOT} done {len(frames)} frames in {time.time() - T0:.0f}s")
