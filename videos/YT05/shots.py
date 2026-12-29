"""YT05 – "מה היה קורה אם" in real 3D (Blender Cycles, toy-diorama look): Doctor Roni jumps into a hole through the Earth.
Same script/facts/audio as YT04 (see videos/YT04/make_video.py). usage: python3 shots.py -- SHOT OUTDIR [fps] [preview]"""
import sys, os, time, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector, Euler
from world import *

args = sys.argv[sys.argv.index("--") + 1:]
SHOT = int(args[0]); OUT = args[1]; FPS = int(args[2]) if len(args) > 2 else 8
PREVIEW = len(args) > 3 and args[3] == "preview"
ST = [0.0, 4.06, 9.24, 15.25, 20.28, 26.14]; TOTAL = 34.43
DUR = (ST[SHOT] if SHOT < 6 else TOTAL) - ST[SHOT - 1]

bpy.ops.wm.read_factory_settings(use_empty=True)
cam, sun = setup_render(res=(540, 960), samples=6)
cam.data.dof.aperture_fstop = 5.0; cam.data.clip_end = 5000
rng = random.Random(7)


def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def lerp(a, b, k): return a + (b - a) * k
def vlerp(a, b, k): return tuple(lerp(x, y, k) for x, y in zip(a, b))


def set_sun(elev, rot, energy=4.0, col=(1.0, 0.9, 0.8), sky_strength=0.14):
    sun.rotation_euler = Euler((math.radians(90 - elev), 0, math.radians(rot)))
    sun.data.energy = energy; sun.data.color = col
    for n in bpy.context.scene.world.node_tree.nodes:
        if n.type == "TEX_SKY":
            n.sun_elevation = math.radians(max(elev, 1)); n.sun_rotation = math.radians(rot + 90)
        if n.type == "BACKGROUND": n.inputs[1].default_value = sky_strength


def area(name, loc, target, energy, size=4, col=(1, 0.95, 0.85)):
    bpy.ops.object.light_add(type="AREA", location=loc); L = bpy.context.object; L.name = name
    L.data.energy = energy; L.data.size = size; L.data.color = col
    d = Vector(target) - Vector(loc); L.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return L


WMAT = None
def water_mat():
    global WMAT
    m = bpy.data.materials.new("water"); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = N.get("Principled BSDF"); b.inputs["Roughness"].default_value = 0.06
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.name = "wmap"
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.35; nz.inputs["Detail"].default_value = 6
    L.new(tc.outputs["Object"], mp.inputs["Vector"]); L.new(mp.outputs["Vector"], nz.inputs["Vector"])
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.35
    L.new(nz.outputs["Fac"], bump.inputs["Height"]); L.new(bump.outputs["Normal"], b.inputs["Normal"])
    WMAT = m; return m


def world_update(t, wave=0.35):
    if WMAT is not None:
        WMAT.node_tree.nodes.get("wmap").inputs["Location"].default_value = (t * wave, t * wave * 0.6, t * 0.12)


def glow(name, col, strength=4.0):
    m = mat(name, col, 0.4, emit=col)
    m.node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"].default_value = strength
    return m


def joined(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join(); o = bpy.context.object; o.name = name
    return o


def linked(name, src, loc, s=1.0, rz=0.0):
    o = bpy.data.objects.new(name, src.data); bpy.context.collection.objects.link(o)
    o.location = loc; o.scale = (s, s, s); o.rotation_euler = (0, 0, rz)
    return o


def rock_mat(name, c1, c2, scale=1.2, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = N.get("Principled BSDF"); b.inputs["Roughness"].default_value = 0.9
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 8
    cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*c1, 1); cr.color_ramp.elements[1].color = (*c2, 1)
    L.new(nz.outputs["Fac"], cr.inputs["Fac"]); L.new(cr.outputs["Color"], b.inputs["Base Color"])
    if emit:
        L.new(cr.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.7
    L.new(nz.outputs["Fac"], bump.inputs["Height"]); L.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


# ------------------------------------------------------------------ Doctor Roni as a 3D figurine
def doctor(name="roni", s=1.0):
    f = figure(name, skin="light", shirt=(0.95, 0.95, 0.97), shorts=(0.15, 0.2, 0.35), hair=(0.85, 0.85, 0.88), height=s,
               moustache=False, long_sleeves=True, long_pants=True, shoes=(0.12, 0.12, 0.14), goggles=True)
    hm = mat(name + "_hair", (0.85, 0.85, 0.88), 0.6)
    for k, (x, y, z, r) in enumerate(((-0.05, 0.17, 0.12, 0.09), (-0.05, -0.17, 0.12, 0.09), (-0.12, 0.1, 0.2, 0.1), (-0.12, -0.1, 0.2, 0.1),
                                      (-0.02, 0, 0.24, 0.11), (-0.16, 0, 0.1, 0.1))):
        ell(f"{name}_tuft{k}", (x * s, y * s, z * s), (r * s, r * s, r * s * 0.9), hm, f["head"], seg=12)
    tm = mat(name + "_tie", (0.1, 0.65, 0.6), 0.5)
    ell(name + "_tie", (0.19 * s, 0, 0.48 * s), (0.03 * s, 0.07 * s, 0.1 * s), tm, f["body"])
    return f


def pose_fall(f, t, spin=True):
    """Arms and legs flailing; the caller rotates the root."""
    s = f["s"]; f["body"].location.z = 0.92 * s
    for key, sg in (("L", 1), ("R", -1)):
        sh, el, _ = f["arms"][key]; sh.rotation_euler = ((2.3 + 0.5 * math.sin(t * 11 + sg)) * sg, 0.3 * math.sin(t * 9), 0)
        el.rotation_euler = (0.6 * math.sin(t * 13) * sg, 0, 0)
        hp, kn = f["legs"][key]; hp.rotation_euler = (0.25 * sg, -0.5 * math.sin(t * 10 + (0 if sg > 0 else 3)), 0); kn.rotation_euler = (0, 0.7 + 0.4 * math.sin(t * 12), 0)
    mouth_open(f, 1.0); f["head"].rotation_euler = (0, -0.3, 0.2 * math.sin(t * 6))


# ------------------------------------------------------------------ scenes
def tunnel(z_top=0.0, depth=600.0, r=4.0):
    """Vertical rock tunnel from z_top down: soil -> rock -> red mantle -> glowing core band near the centre."""
    layers = [(0, 30, rock_mat("soil", (0.30, 0.18, 0.09), (0.45, 0.30, 0.15), 2.0)),
              (30, 150, rock_mat("rock", (0.35, 0.32, 0.30), (0.55, 0.50, 0.45), 1.0)),
              (150, 380, rock_mat("mantle", (0.55, 0.12, 0.04), (0.95, 0.35, 0.08), 0.6, emit=0.15)),
              (380, depth, rock_mat("core", (0.9, 0.4, 0.05), (1.0, 0.8, 0.3), 0.5, emit=0.9))]
    for a, b, m in layers:
        bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=r, depth=b - a, location=(0, 0, z_top - (a + b) / 2), end_fill_type="NOTHING")
        o = bpy.context.object; o.data.materials.append(m); bpy.ops.object.shade_smooth()
        md = o.modifiers.new("sol", "SOLIDIFY"); md.thickness = 1.5
        for k in range(10 if b - a > 40 else 3):  # ring bands for speed reference
            z = z_top - a - (b - a) * (k + 0.5) / (10 if b - a > 40 else 3)
            bpy.ops.mesh.primitive_torus_add(major_radius=r - 0.05, minor_radius=0.12, location=(0, 0, z)); rr = bpy.context.object
            rr.data.materials.append(glow(f"band{a}{k}", (1.0, 0.75, 0.3) if a >= 150 else (0.9, 0.8, 0.6), 1.2 if a >= 150 else 0.3))
    for i in range(40):  # crystals/stones sticking out of the walls
        z = z_top - rng.uniform(3, depth - 5); a = rng.uniform(0, math.tau)
        ell(f"stone{i}", (math.cos(a) * (r - 0.1), math.sin(a) * (r - 0.1), z), (0.5, 0.5, 0.4),
            glow("lava", (1, 0.45, 0.1), 2) if z < z_top - 150 else mat("pebble", (0.5, 0.45, 0.4), 0.8), seg=10)


def surface_israel():
    ground(); tree_tpl = []
    for i in range(36):
        a = rng.uniform(0, math.tau); d = rng.uniform(14, 90)
        tree(f"tree{i}", (math.cos(a) * d, math.sin(a) * d, 0), rng.uniform(0.9, 1.6), rng=rng)
    for i, (x, y, r, c) in enumerate(((22, 14, 0.4, (0.95, 0.9, 0.8)), (-18, 26, 2.4, (0.9, 0.8, 0.65)), (30, -20, 1.0, (0.92, 0.9, 0.82)), (-35, -12, 0.2, (0.95, 0.85, 0.7)))):
        house(f"house{i}", (x, y, 0), r, c)
    hm = mat("hill", (0.42, 0.45, 0.2), 0.95)
    for i in range(12):
        a = rng.uniform(0, math.tau); ell(f"hill{i}", (math.cos(a) * 260, math.sin(a) * 260, -12), (rng.uniform(50, 90), rng.uniform(50, 80), rng.uniform(20, 35)), hm, seg=32)
    # hole rim: dark disk + dirt ring + warning sign
    cyl("hole", (0, 0, 0.02), 4.0, 0.06, mat("holeblack", (0.01, 0.01, 0.012), 0.9))
    torus("rim", (0, 0, 0.1), 4.3, 0.45, rock_mat("rimdirt", (0.3, 0.2, 0.1), (0.45, 0.3, 0.17), 3.0))
    post = mat("post", (0.45, 0.32, 0.2), 0.9)
    box("signpost", (5.5, 3.2, 1.0), (0.15, 0.15, 2.0), post, bevel=0.02)
    box("signboard", (5.5, 3.2, 2.1), (0.08, 1.6, 0.9), mat("signyel", (0.95, 0.75, 0.1), 0.5), bevel=0.04)
    for i in range(6):
        a = rng.uniform(0, math.tau); ell(f"rock{i}", (math.cos(a) * 6, math.sin(a) * 6, 0.1), (0.4, 0.35, 0.25), mat("pebble", (0.5, 0.47, 0.42), 0.85), seg=10)


def ocean_scene():
    bpy.ops.mesh.primitive_plane_add(size=3000); sea = bpy.context.object; sea.name = "sea"
    wm = water_mat(); sea.data.materials.append(wm)
    b = wm.node_tree.nodes.get("Principled BSDF"); b.inputs["Base Color"].default_value = (0.02, 0.18, 0.35, 1)
    sand = mat("sand", (0.86, 0.76, 0.52), 0.9)
    ell("island", (22, 18, -1.5), (10, 8, 3), sand, seg=32)
    palm("palm1", (22, 18, 1.0), 0.8, 0.3); palm("palm2", (25, 15, 0.8), 0.6, 1.4)
    for i, (x, y, sx) in enumerate(((-120, 400, 70), (150, 520, 90), (-300, 700, 120))):  # far islands on the horizon
        ell(f"farisl{i}", (x, y, -4), (sx, sx * 0.4, 18), mat("farisland", (0.2, 0.35, 0.18), 0.9), seg=24)
    return wm


def palm(name, loc, s=1.0, rz=0.0):
    parts = []
    for k in range(6):
        parts.append(cyl(f"{name}_pt{k}", (0.06 * k * k * 0.1, 0, 0.5 + k * 1.0), 0.22 - k * 0.015, 1.05, mat("palmbark", (0.42, 0.32, 0.2), 0.9), rot=(0, 0.05 * k, 0), verts=8))
    lm = mat("palmleaf", (0.18, 0.38, 0.1), 0.8)
    for k in range(9):
        a = k * math.tau / 9
        parts.append(box(f"{name}_pl{k}", (0.35 + math.cos(a) * 1.3, math.sin(a) * 1.3, 5.7), (2.8, 0.45, 0.05), lm, rot=(0, 0.45, a), bevel=0))
    o = joined(parts, name); o.location = loc; o.scale = (s, s, s); o.rotation_euler = (0, 0, rz)
    return o


def cutaway_earth():
    """Nested spheres with the front quarter cut away + a thin glass tube along the vertical axis."""
    cols = [(1.0, (0.12, 0.35, 0.7)), (0.97, (0.42, 0.28, 0.16)), (0.9, (0.75, 0.18, 0.05)), (0.62, (0.95, 0.45, 0.08)), (0.45, (1.0, 0.75, 0.2)), (0.22, (1.0, 0.95, 0.7))]
    import bmesh
    R = 20
    for i, (rr, c) in enumerate(cols):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=R * rr); o = bpy.context.object; o.name = f"layer{i}"
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().x < 0 and f.calc_center_median().y < 0], context="FACES")
        bm.to_mesh(o.data); bm.free(); bpy.ops.object.shade_smooth()
        if i == 0: m = rock_mat("planet", (0.1, 0.3, 0.65), (0.2, 0.5, 0.2), 1.5)
        elif i == 1: m = mat("lay1", c, 0.8)
        else: m = glow(f"lay{i}", c, (0.25, 0.4, 0.8, 1.5)[i - 2])
        o.data.materials.append(m)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.6, depth=2 * R + 2); tube = bpy.context.object
    tube.data.materials.append(mat("tubeglass", (0.7, 0.9, 1.0), 0.05)); tube.data.materials[0].node_tree.nodes.get("Principled BSDF").inputs["Alpha"].default_value = 0.35


# ------------------------------------------------------------------ shots
DOC = doctor()
DR = DOC["root"]


def shot1(t, D):  # at the edge of the hole, wobbling, then jumps
    k = t / D
    if k < 0.72:
        DR.location = (-4.6, 0, 0.1); DR.rotation_euler = (0, 0.25 * math.sin(t * 7) + 0.25 * k, 0)
        pose_stand(DOC, wave="L" if k > 0.35 else None, t=t); mouth_open(DOC, 0.6 + 0.4 * math.sin(t * 9))
    else:
        q = (k - 0.72) / 0.28
        DR.location = (lerp(-4.6, 0, q), 0, 0.1 + 2.5 * math.sin(q * math.pi * 0.7) - 6 * q * q); DR.rotation_euler = (0, q * 2.5, 0)
        pose_fall(DOC, t)
    look(cam, vlerp((0.5, -9.0, 1.9), (2.0, -8.0, 3.6), ease(k)), (DR.location.x, 0, max(0.3, DR.location.z + 1.2)), lens=lerp(40, 32, k))


def shot2(t, D):  # falling down the tunnel, camera falls with him from above
    k = t / D; z = -8 - 360 * (k ** 1.7)
    DR.location = (0.4 * math.sin(t * 2), 0.3 * math.cos(t * 1.7), z); DR.rotation_euler = (math.pi + 0.4 * math.sin(t * 3), t * 2.2, t * 1.3)
    pose_fall(DOC, t)
    look(cam, (0.6, -0.4, z + 7.5 - 1.5 * k), (0, 0, z - 2), lens=18, roll=t * 0.6)


def shot3(t, D):  # the glowing core, top speed
    k = t / D; z = -380 - 220 * k
    DR.location = (0.6 * math.sin(t * 3), 0.4 * math.cos(t * 2), z); DR.rotation_euler = (t * 5, t * 3, 0); pose_fall(DOC, t * 1.6)
    look(cam, (0.5, -0.3, z + 6.5), (0, 0, z - 3), lens=17, roll=t * 1.2)
    LAVA_L.location = (0, 0, z - 6); LAVA_L2.location = (0, 0, z + 10)


def shot4(t, D):  # whole planet cutaway: rising up the other side, slowing
    k = ease(t / D)
    DR.location = (0, 0, lerp(0, -17, k)); DR.rotation_euler = (math.pi, 0, t * 0.8); DR.scale = (3.0, 3.0, 3.0); pose_fall(DOC, t * 0.6)
    look(cam, vlerp((-62, -62, 18), (-48, -48, -4), k), (0, 0, lerp(0, -6, k)), lens=lerp(40, 46, k))


SPLASH = []
def shot5(t, D):  # pop out of the Pacific: splash!
    k = t / D; q = min(1, k * 2.2)
    world_update(t, 0.6)
    DR.location = (0, 0, -2 + 5.5 * math.sin(q * math.pi * 0.85)); DR.rotation_euler = (0, 0, t * 2); DR.scale = (1, 1, 1)
    pose_stand(DOC, wave="R", t=t) if q > 0.5 else pose_fall(DOC, t); mouth_open(DOC, 1.0)
    for i, (o, a, sp) in enumerate(SPLASH):
        r = sp * q * 6; h = 7 * math.sin(min(1, q * 1.3) * math.pi) * (0.6 + 0.4 * (i % 3) / 2)
        o.location = (math.cos(a) * r, math.sin(a) * r, h - 1); o.scale = [max(0.08, 0.55 * (1 - q * 0.5))] * 3
    look(cam, vlerp((-6, -7, 2.0), (-8, -9, 4.0), ease(k)), (0, 0, lerp(1.2, 2.6, k)), lens=30)


def shot6(t, D):  # ping-pong forever through the cutaway planet
    DR.location = (0, 0, 15 * math.cos(t * 2.4)); DR.rotation_euler = (math.pi * (math.sin(t * 2.4) > 0), 0, t); DR.scale = (3.0, 3.0, 3.0); pose_fall(DOC, t)
    look(cam, (-58 - 4 * math.sin(t * 0.4), -58, 12), (0, 0, 0), lens=36)


if SHOT == 1:
    surface_israel(); tunnel(0, 60)
    set_sun(35, 140, 4.5); area("fill", (-10, -12, 8), (0, 0, 0), 300)
elif SHOT in (2, 3):
    tunnel(-1, 640)
    bpy.context.scene.world.node_tree.nodes.get("Background").inputs[1].default_value = 0.0
    sun.data.energy = 0
    bpy.ops.object.light_add(type="POINT", location=(0, 0, -300)); LAVA_L = bpy.context.object; LAVA_L.data.energy = 2500; LAVA_L.data.color = (1, 0.6, 0.25)
    bpy.ops.object.light_add(type="POINT", location=(0, 0, -100)); LAVA_L2 = bpy.context.object; LAVA_L2.data.energy = 1200; LAVA_L2.data.color = (1, 0.85, 0.6)
    if SHOT == 2:
        def _follow(t, D):
            k = t / D; z = -8 - 360 * (k ** 1.7); LAVA_L.location = (0, 0, z - 30); LAVA_L2.location = (0, 0, z + 4)
        _s2 = shot2
        def shot2(t, D): _follow(t, D); _s2(t, D)
elif SHOT in (4, 6):
    cutaway_earth(); set_sun(30, 200, 3.0)
    bpy.context.scene.world.node_tree.nodes.get("Background").inputs[1].default_value = 0.02
    area("key", (-40, -50, 40), (0, 0, 0), 8000, size=20)
    sm = glow("starw", (1, 1, 1), 8)
    for i in range(200):
        a = rng.uniform(0, math.tau); el = rng.uniform(-0.5, 1.2); Dd = 900
        ell(f"st{i}", (900 * math.cos(el) * math.cos(a) + 600, 900 * math.cos(el) * math.sin(a) + 600, 900 * math.sin(el)), (1.2, 1.2, 1.2), sm, seg=6)
elif SHOT == 5:
    ocean_scene(); set_sun(40, 120, 5.0)
    fm = mat("drop", (0.85, 0.93, 1.0), 0.05)
    for i in range(40):
        o = ell(f"drop{i}", (0, 0, -5), (0.4, 0.4, 0.4), fm, seg=10); SPLASH.append((o, rng.uniform(0, math.tau), rng.uniform(0.4, 1.2)))
    for i in range(8):  # seagulls for life
        g = ell(f"gull{i}", (rng.uniform(-30, 40), rng.uniform(20, 80), rng.uniform(10, 20)), (0.6, 0.2, 0.15), mat("gull", (0.95, 0.95, 0.95), 0.5), seg=8)

for o in bpy.data.objects:
    if o.type == "LIGHT" and o.data.type != "SUN":
        o.visible_camera = False; o.visible_glossy = False
FN = {1: shot1, 2: shot2, 3: shot3, 4: shot4, 5: shot5, 6: shot6}[SHOT]
od = os.path.join(OUT, f"s{SHOT}"); os.makedirs(od, exist_ok=True)
nfr = int(round(DUR * FPS))
frames = range(nfr) if not PREVIEW else [0, nfr // 2, nfr - 1]
T0 = time.time()
for fi in frames:
    path = os.path.join(od, f"{fi + 1:04d}.jpg")
    if os.path.exists(path) and not PREVIEW: continue
    FN(fi / FPS, DUR); bpy.context.view_layer.update()
    bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)
print(f"SHOT {SHOT} done {len(frames)} frames in {time.time() - T0:.0f}s")
