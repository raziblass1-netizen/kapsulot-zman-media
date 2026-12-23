"""Toy-diorama 3D world for the 1904 marathon Short (Blender bpy, Cycles).
Everything is built from soft primitives (ellipsoids, beveled boxes) for a premium miniature-figurine look."""
import bpy, math, random
from mathutils import Vector, Euler

MATS = {}


def mat(name, col, rough=0.55, metal=0.0, emit=None, spec=0.4):
    key = (name, tuple(col), rough, metal)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new(name)
    try: m.use_nodes = True
    except Exception: pass
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in b.inputs: b.inputs["Specular IOR Level"].default_value = spec
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = 6
    MATS[key] = m
    return m


def _link(o, parent=None):
    if parent is not None:
        o.parent = parent
    return o


def ell(name, loc, scale, m, parent=None, rot=(0, 0, 0), seg=24, smooth=True):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=1)
    o = bpy.context.object; o.name = name
    if smooth: bpy.ops.object.shade_smooth()
    o.data.materials.append(m)
    _link(o, parent); o.location = loc; o.scale = scale; o.rotation_euler = rot
    return o


def box(name, loc, size, m, parent=None, rot=(0, 0, 0), bevel=0.04):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object; o.name = name
    o.data.materials.append(m)
    _link(o, parent); o.location = loc; o.scale = size; o.rotation_euler = rot
    if bevel:
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        md = o.modifiers.new("bev", "BEVEL"); md.width = bevel; md.segments = 3
        bpy.ops.object.shade_smooth()
    return o


def cyl(name, loc, r, depth, m, parent=None, rot=(0, 0, 0), verts=32, smooth=True):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth)
    o = bpy.context.object; o.name = name
    if smooth: bpy.ops.object.shade_smooth()
    o.data.materials.append(m)
    _link(o, parent); o.location = loc; o.rotation_euler = rot
    return o


def torus(name, loc, R, r, m, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=32, minor_segments=12)
    o = bpy.context.object; o.name = name; bpy.ops.object.shade_smooth()
    o.data.materials.append(m)
    _link(o, parent); o.location = loc; o.rotation_euler = rot
    return o


def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(o)
    _link(o, parent); o.location = loc
    return o


# ---------------------------------------------------------------- figures
SKIN = {"light": (0.93, 0.70, 0.56), "tan": (0.72, 0.48, 0.32), "pale": (0.95, 0.76, 0.66), "dark": (0.42, 0.26, 0.17)}


def figure(name, skin="light", shirt=(0.80, 0.80, 0.77), shorts=(0.10, 0.12, 0.22), hair=(0.12, 0.08, 0.05),
           height=1.0, moustache=True, hat=None, long_sleeves=False, long_pants=False, socks=(0.08, 0.08, 0.08),
           shoes=(0.25, 0.14, 0.07), dress=False, goggles=False, slim=1.0):
    """A soft figurine facing +X. Returns dict of pivots. Root origin = between the feet on the ground."""
    R = empty(name)
    sk = mat("skin_" + skin, SKIN[skin], 0.45)
    msh = mat(name + "_shirt", shirt, 0.7); msho = mat(name + "_shorts", shorts, 0.75)
    mh = mat(name + "_hair", hair, 0.6); mso = mat(name + "_socks", socks, 0.8); msh2 = mat(name + "_shoes", shoes, 0.4)
    s = height
    body = empty(name + "_body", (0, 0, 0.92 * s), R)           # pelvis pivot (bob/lean)
    torso = ell(name + "_torso", (0, 0, 0.34 * s), (0.20 * s * slim, 0.25 * s * slim, 0.36 * s), msh, body)
    if dress:
        ell(name + "_skirt", (0, 0, -0.38 * s), (0.36 * s, 0.40 * s, 0.55 * s), msh, body)
    else:
        ell(name + "_pants", (0, 0, 0.02 * s), (0.19 * s * slim, 0.24 * s * slim, 0.16 * s), msho, body)
    head = empty(name + "_head", (0.02 * s, 0, 0.86 * s), body)
    ell(name + "_skull", (0, 0, 0), (0.21 * s, 0.20 * s, 0.23 * s), sk, head)
    ell(name + "_nose", (0.20 * s, 0, -0.02 * s), (0.05 * s, 0.045 * s, 0.05 * s), sk, head)
    wm = mat("eye_white", (0.97, 0.97, 0.97), 0.2); bm = mat("eye_black", (0.02, 0.02, 0.03), 0.15)
    for side in (-1, 1):
        ell(name + f"_eye{side}", (0.165 * s, 0.075 * side * s, 0.05 * s), (0.045 * s, 0.045 * s, 0.055 * s), wm, head)
        ell(name + f"_pup{side}", (0.20 * s, 0.077 * side * s, 0.05 * s), (0.022 * s, 0.025 * s, 0.03 * s), bm, head)
        ell(name + f"_brow{side}", (0.19 * s, 0.08 * side * s, 0.125 * s), (0.018 * s, 0.05 * s, 0.013 * s), mh, head, rot=(0.15 * side, 0, 0))
        ell(name + f"_ear{side}", (0.0, 0.2 * side * s, 0.0), (0.05 * s, 0.03 * s, 0.07 * s), sk, head)
    mouth = ell(name + "_mouth", (0.185 * s, 0, -0.105 * s), (0.02 * s, 0.065 * s, 0.018 * s), mat("mouth", (0.35, 0.06, 0.06), 0.5), head)
    if moustache:
        for side in (-1, 1):
            ell(name + f"_mst{side}", (0.205 * s, 0.045 * side * s, -0.065 * s), (0.03 * s, 0.06 * s, 0.022 * s), mh, head, rot=(0.35 * side, 0, 0))
    # hair cap
    ell(name + "_hair", (-0.02 * s, 0, 0.07 * s), (0.205 * s, 0.205 * s, 0.19 * s), mh, head)
    if hat == "beret":
        ell(name + "_beret", (-0.01 * s, 0.02 * s, 0.19 * s), (0.22 * s, 0.22 * s, 0.07 * s), mat("beret", (0.08, 0.08, 0.1), 0.8), head, rot=(0.15, 0, 0))
    elif hat == "flatcap":
        ell(name + "_cap", (0.0, 0, 0.17 * s), (0.22 * s, 0.21 * s, 0.08 * s), mat("cap", (0.35, 0.3, 0.25), 0.9), head)
        ell(name + "_brim", (0.15 * s, 0, 0.14 * s), (0.11 * s, 0.16 * s, 0.025 * s), mat("cap", (0.35, 0.3, 0.25), 0.9), head)
    elif hat == "bowler":
        bm2 = mat("bowler", (0.06, 0.06, 0.07), 0.45)
        ell(name + "_bowl", (0, 0, 0.2 * s), (0.18 * s, 0.18 * s, 0.13 * s), bm2, head)
        cyl(name + "_bbrim", (0, 0, 0.14 * s), 0.27 * s, 0.025 * s, bm2, head)
    elif hat == "ladyhat":
        hm = mat("ladyhat", (0.96, 0.93, 0.88), 0.6)
        cyl(name + "_lbrim", (0, 0, 0.17 * s), 0.42 * s, 0.03 * s, hm, head)
        ell(name + "_lcrown", (0, 0, 0.22 * s), (0.2 * s, 0.2 * s, 0.1 * s), hm, head)
        ell(name + "_flower", (0.05 * s, 0.25 * s, 0.22 * s), (0.07 * s, 0.07 * s, 0.06 * s), mat("flower", (0.85, 0.25, 0.35), 0.5), head)
    elif hat == "straw":
        hm = mat("straw", (0.85, 0.72, 0.42), 0.8)
        cyl(name + "_sbrim", (0, 0, 0.16 * s), 0.33 * s, 0.025 * s, hm, head)
        cyl(name + "_scrown", (0, 0, 0.23 * s), 0.19 * s, 0.13 * s, hm, head)
        cyl(name + "_sband", (0, 0, 0.19 * s), 0.195 * s, 0.04 * s, mat("band", (0.15, 0.15, 0.3), 0.6), head)
    if goggles:
        gm = mat("goggle", (0.55, 0.4, 0.2), 0.3, metal=0.8)
        for side in (-1, 1):
            torus(name + f"_gog{side}", (0.2 * s, 0.075 * side * s, 0.06 * s), 0.05 * s, 0.014 * s, gm, head, rot=(0, math.pi / 2, 0))
    # arms
    arms = {}
    for side, key in ((1, "L"), (-1, "R")):
        sh = empty(name + "_sh" + key, (0, 0.25 * side * s * slim, 0.58 * s), body)
        sleeve = msh if long_sleeves else sk
        ell(name + "_ua" + key, (0, 0.03 * side * s, -0.17 * s), (0.075 * s, 0.075 * s, 0.19 * s), msh if long_sleeves else sk, sh)
        if not long_sleeves:  # short vest: skin arm, small shirt cap at the shoulder
            ell(name + "_cap" + key, (0, 0.01 * side * s, -0.02 * s), (0.09 * s, 0.08 * s, 0.07 * s), msh, sh)
        el = empty(name + "_el" + key, (0, 0.03 * side * s, -0.33 * s), sh)
        ell(name + "_fa" + key, (0, 0, -0.14 * s), (0.065 * s, 0.065 * s, 0.17 * s), sleeve if long_sleeves else sk, el)
        hand = ell(name + "_hand" + key, (0, 0, -0.31 * s), (0.07 * s, 0.06 * s, 0.075 * s), sk, el)
        arms[key] = (sh, el, hand)
    legs = {}
    for side, key in ((1, "L"), (-1, "R")):
        hp = empty(name + "_hip" + key, (0, 0.11 * side * s, 0.0), body)
        thigh_m = msho if (long_pants or dress) else sk
        if not dress:
            ell(name + "_th" + key, (0, 0, -0.2 * s), (0.09 * s, 0.09 * s, 0.22 * s), thigh_m, hp)
        kn = empty(name + "_kn" + key, (0, 0, -0.42 * s), hp)
        ell(name + "_sh" + key + "_shin", (0, 0, -0.2 * s), (0.075 * s, 0.075 * s, 0.22 * s), mso if not dress else mat("stock", (0.9, 0.9, 0.9), 0.6), kn)
        ell(name + "_shoe" + key, (0.05 * s, 0, -0.42 * s), (0.14 * s, 0.08 * s, 0.07 * s), msh2, kn)
        legs[key] = (hp, kn)
    return dict(root=R, body=body, head=head, arms=arms, legs=legs, mouth=mouth, s=s, name=name)


def pose_run(f, ph, amp=1.0, speed_lean=0.18, bob=0.05):
    """Run cycle at phase ph (radians)."""
    s = f["s"]; a = amp
    f["body"].location.z = 0.92 * s + abs(math.sin(ph)) * bob * s * a
    f["body"].rotation_euler = (0, speed_lean * a, 0)
    for key, sg in (("L", 1), ("R", -1)):
        hp, kn = f["legs"][key]
        sw = math.sin(ph + (0 if sg > 0 else math.pi))
        hp.rotation_euler = (0, -0.6 * a * sw, 0)
        kn.rotation_euler = (0, max(0.0, 1.1 * a * math.sin(ph + (0 if sg > 0 else math.pi) - 1.2)), 0)
        sh, el, _ = f["arms"][key]
        sh.rotation_euler = (0.08 * sg, 0.8 * a * sw, 0)
        el.rotation_euler = (0, -1.3 * a, 0)
    f["head"].rotation_euler = (0, -speed_lean * a * 0.6, 0)


def pose_stand(f, wave=None, t=0.0):
    s = f["s"]
    f["body"].location.z = 0.92 * s; f["body"].rotation_euler = (0, 0, 0); f["head"].rotation_euler = (0, 0, 0)
    for key, sg in (("L", 1), ("R", -1)):
        hp, kn = f["legs"][key]; hp.rotation_euler = (0, 0, 0); kn.rotation_euler = (0, 0, 0)
        sh, el, _ = f["arms"][key]; sh.rotation_euler = (0.12 * sg, 0, 0); el.rotation_euler = (0, -0.15, 0)
    if wave:
        sh, el, _ = f["arms"][wave]; sg = 1 if wave == "L" else -1
        sh.rotation_euler = (2.6 * sg, 0, 0); el.rotation_euler = (0.5 * math.sin(t * 14) * sg, 0, 0)


def pose_sit(f, t=0.0, wave=None, lounge=False):
    s = f["s"]
    f["body"].location.z = 0.92 * s; f["body"].rotation_euler = (0, -0.12 if lounge else 0, 0)
    f["head"].rotation_euler = (0, 0, 0)
    for key, sg in (("L", 1), ("R", -1)):
        hp, kn = f["legs"][key]; hp.rotation_euler = (0, -1.5, 0); kn.rotation_euler = (0, 1.45, 0)
        sh, el, _ = f["arms"][key]
        if lounge:  # hands behind the head
            sh.rotation_euler = (2.5 * sg, -0.6, 0); el.rotation_euler = (2.3 * sg, -0.3, 0)
        else:
            sh.rotation_euler = (0.1 * sg, -0.5, 0); el.rotation_euler = (0, -0.9, 0)
    if wave:
        sh, el, _ = f["arms"][wave]; sg = 1 if wave == "L" else -1
        sh.rotation_euler = (2.7 * sg, 0.2, 0); el.rotation_euler = (0.6 * math.sin(t * 13) * sg, 0, 0)


def mouth_open(f, k):
    """k=0 smile-line, 1 = wide open O."""
    s = f["s"]; f["mouth"].scale = (0.02 * s, (0.065 - 0.02 * k) * s, (0.018 + 0.045 * k) * s)


# ---------------------------------------------------------------- props
def car(name="car"):
    R = empty(name)
    red = mat("car_red", (0.62, 0.03, 0.03), 0.25, spec=0.8)
    blk = mat("leather", (0.05, 0.04, 0.035), 0.5)
    brass = mat("brass", (0.95, 0.7, 0.3), 0.25, metal=1.0)
    wood = mat("wood_wheel", (0.55, 0.34, 0.16), 0.5)
    tire = mat("tire", (0.03, 0.03, 0.03), 0.8)
    box("car_body", (0, 0, 0.75), (2.6, 1.25, 0.55), red, R, bevel=0.12)
    box("car_hood", (1.55, 0, 0.78), (0.9, 1.0, 0.5), red, R, bevel=0.12)
    box("car_rad", (2.02, 0, 0.82), (0.1, 0.9, 0.62), brass, R, bevel=0.03)
    box("car_seatF", (0.35, 0, 1.15), (0.55, 1.15, 0.35), blk, R, bevel=0.1)
    box("car_seatB", (0.12, 0, 1.45), (0.18, 1.15, 0.75), blk, R, bevel=0.08)
    box("car_floor", (0.6, 0, 0.98), (1.1, 1.1, 0.1), blk, R, bevel=0.03)
    for side in (-1, 1):
        box(f"car_fender_f{side}", (1.35, 0.68 * side, 0.72), (0.9, 0.28, 0.12), blk, R, rot=(0, -0.25, 0), bevel=0.04)
        box(f"car_fender_b{side}", (-0.85, 0.68 * side, 0.72), (0.9, 0.28, 0.12), blk, R, rot=(0, 0.25, 0), bevel=0.04)
        cyl(f"car_lamp{side}", (2.12, 0.45 * side, 1.12), 0.13, 0.22, brass, R, rot=(0, math.pi / 2, 0))
        ell(f"car_lens{side}", (2.24, 0.45 * side, 1.12), (0.03, 0.1, 0.1), mat("lens", (1, 0.95, 0.8), 0.05, emit=(1, 0.9, 0.6)), R)
    sc = empty("car_steer", (0.95, 0.3, 1.25), R)
    cyl("car_column", (0, 0, 0.15), 0.03, 0.55, blk, sc, rot=(0, -0.5, 0))
    torus("car_wheel", (-0.13, 0, 0.4), 0.2, 0.025, wood, sc, rot=(0, -0.9, 0))
    cyl("car_horn", (1.2, -0.55, 1.25), 0.04, 0.4, brass, R, rot=(0, math.pi / 2, 0))
    ell("car_hornbulb", (1.0, -0.55, 1.25), (0.08, 0.08, 0.08), blk, R)
    wheels = []
    for i, (x, y) in enumerate(((1.25, 0.72), (1.25, -0.72), (-0.95, 0.72), (-0.95, -0.72))):
        w = empty(f"car_w{i}", (x, y, 0.45), R)
        torus(f"car_tire{i}", (0, 0, 0), 0.4, 0.07, tire, w, rot=(math.pi / 2, 0, 0))
        cyl(f"car_hub{i}", (0, 0, 0), 0.09, 0.14, brass, w, rot=(math.pi / 2, 0, 0))
        for k in range(10):
            a = k * math.pi / 5
            box(f"car_spoke{i}_{k}", (math.cos(a) * 0.2, 0, math.sin(a) * 0.2), (0.4, 0.03, 0.035), wood, w, rot=(0, -a, 0), bevel=0)
        wheels.append(w)
    return dict(root=R, wheels=wheels)


def tree(name, loc, s=1.0, apples=False, rng=random):
    R = empty(name, loc)
    cyl(name + "_trunk", (0, 0, 1.0 * s), 0.18 * s, 2.0 * s, mat("bark", (0.32, 0.2, 0.11), 0.9), R, verts=10)
    leaf = mat("leaf%d" % rng.randint(0, 2), [(0.22, 0.38, 0.1), (0.3, 0.42, 0.12), (0.2, 0.33, 0.12)][rng.randint(0, 2)], 0.8)
    for k in range(4):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1)
        o = bpy.context.object; o.name = f"{name}_leaf{k}"; o.data.materials.append(leaf)
        o.parent = R
        o.location = (rng.uniform(-0.6, 0.6) * s, rng.uniform(-0.6, 0.6) * s, (2.4 + rng.uniform(0, 1.0)) * s)
        r = rng.uniform(0.9, 1.3) * s; o.scale = (r, r, r * 0.85)
        if apples:
            am = mat("apple", (0.75, 0.05, 0.04), 0.35)
            for j in range(6):
                th = rng.uniform(0, 6.28); ph = rng.uniform(-0.6, 0.9)
                ell(f"{name}_ap{k}_{j}", (o.location.x + math.cos(th) * math.cos(ph) * r * 0.98, o.location.y + math.sin(th) * math.cos(ph) * r * 0.98,
                                          o.location.z + math.sin(ph) * r * 0.85), (0.11 * s, 0.11 * s, 0.11 * s), am, R, seg=12)
    return R


def house(name, loc, rot=0.0, col=(0.85, 0.8, 0.7)):
    R = empty(name, loc); R.rotation_euler = (0, 0, rot)
    box(name + "_walls", (0, 0, 1.4), (4, 3, 2.8), mat("wall%s" % str(col), col, 0.85), R, bevel=0.05)
    roof = mat("roof", (0.45, 0.15, 0.1), 0.8)
    for side in (-1, 1):
        box(name + f"_roof{side}", (0, 0.85 * side, 3.4), (4.4, 2.0, 0.12), roof, R, rot=(0.75 * side, 0, 0), bevel=0.02)
    box(name + "_gable", (0, 0, 3.15), (3.95, 1.8, 0.9), mat("wall%s" % str(col), col, 0.85), R, rot=(0, 0, 0), bevel=0)
    box(name + "_door", (2.01, 0, 0.8), (0.05, 0.7, 1.6), mat("door", (0.35, 0.2, 0.1), 0.6), R, bevel=0)
    for dy in (-0.9, 0.9):
        box(name + f"_win{dy}", (2.01, dy, 1.7), (0.05, 0.55, 0.6), mat("win", (0.25, 0.35, 0.45), 0.1), R, bevel=0)
    return R


def _io(socks, name, typ="RGBA"):
    return [x for x in socks if x.name == name and x.type == typ][0]


def ground(size=6000):
    bpy.ops.mesh.primitive_plane_add(size=size)
    g = bpy.context.object; g.name = "ground"
    m = bpy.data.materials.new("ground_mat")
    try: m.use_nodes = True
    except Exception: pass
    nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N.get("Principled BSDF")
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    ab = N.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; L.new(sep.outputs["Y"], ab.inputs[0])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.6; L.new(tc.outputs["Object"], nz.inputs["Vector"])
    wob = N.new("ShaderNodeMath"); wob.operation = "MULTIPLY_ADD"; wob.inputs[1].default_value = 0.8; wob.inputs[2].default_value = -0.4
    L.new(nz.outputs["Fac"], wob.inputs[0])
    add = N.new("ShaderNodeMath"); add.operation = "ADD"; L.new(ab.outputs[0], add.inputs[0]); L.new(wob.outputs[0], add.inputs[1])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 2.1; mr.inputs["From Max"].default_value = 2.9
    L.new(add.outputs[0], mr.inputs["Value"])
    nz2 = N.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 3.0; nz2.inputs["Detail"].default_value = 8
    L.new(tc.outputs["Object"], nz2.inputs["Vector"])
    road = N.new("ShaderNodeMix"); road.data_type = "RGBA"; _io(road.inputs, "A").default_value = (0.21, 0.13, 0.065, 1); _io(road.inputs, "B").default_value = (0.31, 0.20, 0.10, 1)
    L.new(nz2.outputs["Fac"], road.inputs["Factor"])
    nz3 = N.new("ShaderNodeTexNoise"); nz3.inputs["Scale"].default_value = 0.35; L.new(tc.outputs["Object"], nz3.inputs["Vector"])
    grass = N.new("ShaderNodeMix"); grass.data_type = "RGBA"; _io(grass.inputs, "A").default_value = (0.075, 0.16, 0.03, 1); _io(grass.inputs, "B").default_value = (0.18, 0.23, 0.05, 1)
    L.new(nz3.outputs["Fac"], grass.inputs["Factor"])
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"
    L.new(mr.outputs["Result"], mix.inputs["Factor"]); L.new(_io(road.outputs, "Result"), _io(mix.inputs, "A")); L.new(_io(grass.outputs, "Result"), _io(mix.inputs, "B"))
    L.new(_io(mix.outputs, "Result"), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.25; L.new(nz2.outputs["Fac"], bump.inputs["Height"]); L.new(bump.outputs["Normal"], b.inputs["Normal"])
    g.data.materials.append(m)
    return g


def countryside(seed=3, x0=-120, x1=260):
    rng = random.Random(seed)
    post = mat("post", (0.45, 0.32, 0.2), 0.9)
    for side in (-1, 1):
        for x in range(x0, x1, 4):
            box(f"post{side}_{x}", (x, 3.1 * side, 0.55), (0.14, 0.14, 1.1), post, bevel=0.02)
        box(f"rail{side}", ((x0 + x1) / 2, 3.1 * side, 0.85), (x1 - x0, 0.06, 0.1), post, bevel=0)
        box(f"rail2{side}", ((x0 + x1) / 2, 3.1 * side, 0.45), (x1 - x0, 0.06, 0.1), post, bevel=0)
    for i in range(70):
        side = rng.choice((-1, 1)); x = rng.uniform(x0, x1); y = side * rng.uniform(7, 70)
        tree(f"tree{i}", (x, y, 0), rng.uniform(0.9, 1.6), rng=rng)
    for i, (x, y, r, c) in enumerate(((30, 26, 0.4, (0.9, 0.85, 0.75)), (95, -30, 2.4, (0.8, 0.35, 0.25)), (160, 34, 1.0, (0.92, 0.9, 0.82)), (-40, -24, 0.2, (0.85, 0.8, 0.7)))):
        house(f"house{i}", (x, y, 0), r, c)
    hm = mat("hill", (0.38, 0.42, 0.18), 0.95)
    for i in range(14):
        ell(f"hill{i}", (rng.uniform(x0, x1), rng.choice((-1, 1)) * rng.uniform(120, 220), -10), (rng.uniform(40, 90), rng.uniform(40, 70), rng.uniform(18, 30)), hm, seg=32)


def water_stand(loc):
    R = empty("water", loc)
    wood = mat("barrelwood", (0.5, 0.3, 0.15), 0.8)
    box("tbl", (0, 0, 0.6), (1.2, 0.7, 0.08), wood, R)
    for dx in (-0.5, 0.5):
        for dy in (-0.28, 0.28):
            box(f"leg{dx}{dy}", (dx, dy, 0.3), (0.07, 0.07, 0.6), wood, R, bevel=0)
    cyl("barrel", (0, 0, 1.05), 0.33, 0.8, wood, R)
    for z in (0.75, 1.35): torus(f"hoop{z}", (0, 0, z), 0.335, 0.02, mat("iron", (0.2, 0.2, 0.2), 0.4, metal=0.8), R)
    cyl("cup", (0.45, 0.15, 0.72), 0.06, 0.14, mat("tin", (0.7, 0.7, 0.72), 0.3, metal=1), R)
    return R


def setup_render(res=(576, 1024), samples=16):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    try: sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception: pass
    sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 2
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
    sc.render.use_persistent_data = True
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "AgX"
    for lk in ("AgX - Punchy", "Punchy", "AgX - Medium High Contrast"):
        try: sc.view_settings.look = lk; break
        except Exception: pass
    sc.view_settings.exposure = -0.3
    sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 93
    w = bpy.data.worlds.new("sky"); sc.world = w
    try: w.use_nodes = True
    except Exception: pass
    N = w.node_tree.nodes; L = w.node_tree.links
    bg = N.get("Background")
    try:
        sky = N.new("ShaderNodeTexSky")
        try: sky.sky_type = "MULTIPLE_SCATTERING"
        except Exception: pass
        sky.sun_elevation = math.radians(32); sky.sun_rotation = math.radians(140)
        try: sky.air_density = 1.4; sky.dust_density = 3.0
        except Exception: pass
        L.new(sky.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 0.12
    except Exception as e:
        print("sky fallback", e); bg.inputs[0].default_value = (0.55, 0.7, 0.95, 1)
    bpy.ops.object.light_add(type="SUN"); sun = bpy.context.object; sun.name = "sun"
    sun.data.energy = 5.5; sun.data.color = (1.0, 0.88, 0.7); sun.data.angle = math.radians(2.5)
    sun.rotation_euler = Euler((math.radians(55), 0, math.radians(-130)))
    bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
    cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.2; cam.data.sensor_width = 24
    return cam, sun


def look(cam, pos, target, lens=35, focus=None, roll=0.0):
    cam.location = pos
    d = Vector(target) - Vector(pos)
    q = d.to_track_quat("-Z", "Y"); cam.rotation_euler = q.to_euler()
    cam.rotation_euler.rotate_axis("Z", roll)
    cam.data.lens = lens
    cam.data.dof.focus_distance = (focus if focus else d.length)
