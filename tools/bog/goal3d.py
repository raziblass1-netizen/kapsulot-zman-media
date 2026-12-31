"""3D goal shot, seen from behind the net. Real Blender (pip package bpy), Cycles on the CPU, no cost.
usage: python goal3d.py OUT_DIR [--frames 0,30,42] [--size 540x960] [--samples 24] [--part i/n]
Neutral on purpose: no players, no club colours, no logos."""
import bpy, numpy as np, math, sys, os, argparse
from mathutils import Vector
A = argparse.ArgumentParser(); A.add_argument("out"); A.add_argument("--frames"); A.add_argument("--size", default="540x960"); A.add_argument("--samples", type=int, default=24); A.add_argument("--part", default="0/1")
a = A.parse_args(); W, H = map(int, a.size.split("x")); N = 75; HIT = 30          # 30 fps, ball meets the net at frame 30
R = .11; NET_Y = 1.7; HX, HZ = .55, 1.62; rng = np.random.default_rng(7)
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; C = S.collection

def mat(name, col, rough=.5, emit=0., attr=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    if emit: b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    if attr:
        n = m.node_tree.nodes.new("ShaderNodeVertexColor"); n.layer_name = "Col"; m.node_tree.links.new(n.outputs[0], b.inputs["Base Color"])
        if emit: m.node_tree.links.new(n.outputs[0], b.inputs["Emission Color"])
    return m
def mesh(name, v, f, m=None, cols=None, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, p)) for p in v], [], [tuple(map(int, q)) for q in f]); me.update()
    if cols is not None: me.color_attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.c_[cols, np.ones(len(cols))].astype(np.float32).ravel())
    if smooth: me.shade_smooth()
    o = bpy.data.objects.new(name, me); C.objects.link(o)
    if m: me.materials.append(m)
    return o

# --- ball: classic 32 panels, real seams
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=7, radius=1); ball = bpy.context.object; me = ball.data
v = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); v /= np.linalg.norm(v, axis=1, keepdims=True)
g = (1+5**.5)/2; P = np.array([p for s in (-1, 1) for t in (-g, g) for p in ((0, s, t), (s, t, 0), (t, 0, s))], float); P /= np.linalg.norm(P[0])
K = np.array([[i, j, k] for i in range(12) for j in range(i) for k in range(j) if min(P[i]@P[j], P[j]@P[k], P[i]@P[k]) > .4]); Hx = P[K].sum(1); Hx /= np.linalg.norm(Hx, axis=1, keepdims=True)
d = np.sort(np.c_[v@P.T/.9393, v@Hx.T/.9106*.985], axis=1); pent = (v@P.T/.9393).max(1) > (v@Hx.T/.9106*.985).max(1); seam = np.exp(-((d[:, -1]-d[:, -2])/.012)**2)
v *= (R*(1-.022*seam))[:, None]; me.vertices.foreach_set("co", v.ravel()); col = np.where(pent[:, None], .015, .86)*(1-.75*seam[:, None])*np.ones(3)
me.color_attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.c_[col, np.ones(len(col))].astype(np.float32).ravel()); me.shade_smooth(); me.materials.append(mat("ball", (1, 1, 1), .32, attr=True))

# --- where the ball is at frame f (metres, y grows towards the camera)
def pos(f):
    u = f/HIT
    if u <= 1: y = -15+(15+NET_Y)*u; return np.array([HX-2.4*(1-u)**1.5, y, R+.02+(HZ-R)*(u*1.25-.25*u*u) + .55*math.sin(math.pi*u)*.5])
    s = (f-HIT)/30; dep = .78*(1-math.exp(-7*s))*math.exp(-1.1*s)+.10*(1-math.exp(-3*s))
    return np.array([HX+.05*s, NET_Y+dep-R*.6, max(R, HZ-.5*5.2*max(0, s-.16)**2)])
# --- net: strands that bulge with the ball, ripple, and settle
def grid(o, ux, uy, nu, nv): return np.array([o+ux*i/nu+uy*j/nv for j in range(nv+1) for i in range(nu+1)], float), nu, nv
X, Y, Z = np.eye(3); T = 2.44; wd = 7.32
SH = [grid(np.array([-wd/2, NET_Y, 0]), X*wd, Z*(T-.1), 60, 20), grid(np.array([-wd/2, 0, T]), X*wd, Y*NET_Y-Z*.1, 60, 14), grid(np.array([-wd/2, 0, 0]), Y*NET_Y, Z*T, 14, 20), grid(np.array([wd/2, 0, 0]), Y*NET_Y, Z*T, 14, 20)]
netm = mat("net", (.82, .84, .88), .7); nets = []
for k, (q, nu, nv) in enumerate(SH):
    f = [(j*(nu+1)+i, j*(nu+1)+i+1, (j+1)*(nu+1)+i+1, (j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]
    o = mesh(f"net{k}", q, f, netm); w = o.modifiers.new("w", "WIREFRAME"); w.thickness = .0085; w.use_even_offset = False; w.use_boundary = True; nets.append(o)
q0 = SH[0][0]; jit = rng.normal(0, .006, q0.shape)
def net_at(f):
    q = q0+jit; s = (f-HIT)/30; q[:, 1] += .10*np.sin(math.pi*q0[:, 2]/T)*(1+.12*np.sin(q0[:, 0]*3))
    if s > -.03:
        p = pos(f); r = np.hypot(q0[:, 0]-p[0], q0[:, 2]-HZ-(p[2]-HZ)*.55); dep = max(0, p[1]+R*1.75-NET_Y)
        edge = np.clip(q0[:, 2]/.5, 0, 1)*np.clip((T-q0[:, 2])/.35, .12, 1); q[:, 1] += (dep*(.72*np.exp(-(r/.27)**2.6)+.28*np.exp(-(r/.85)**1.4))+.07*np.exp(-2.2*max(s, 0))*np.sin(9*r-26*s)*np.exp(-r/1.6)*(s > 0))*edge
        pull = .22*dep*np.exp(-(r/.8)**2); q[:, 0] += (p[0]-q0[:, 0])*pull; q[:, 2] += (HZ-q0[:, 2])*pull*edge
    return q.astype(np.float32)

# --- frame, pitch, grass
white = mat("post", (.9, .9, .9), .25)
def bar(p, r, L, rot=(0, 0, 0)): bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=L, location=p, rotation=rot, vertices=40); bpy.context.object.data.materials.append(white); bpy.context.object.data.shade_smooth()
for s in (-1, 1): bar((s*wd/2, 0, T/2), .06, T); bar((s*wd/2, NET_Y, T/2-.05), .02, T-.1)
bar((0, 0, T), .06, wd+.12, (0, math.pi/2, 0))
def stripe(y): return np.where(np.floor(y/2.6) % 2 == 0, 1., .68)
n = 130; gx, gy = np.meshgrid(np.linspace(-45, 45, n), np.linspace(-70, 9, n*4)); gv = np.c_[gx.ravel(), gy.ravel(), np.zeros(gx.size)]
mesh("pitch", gv, [(j*n+i, j*n+i+1, (j+1)*n+i+1, (j+1)*n+i) for j in range(n*4-1) for i in range(n-1)], mat("pitch", (1, 1, 1), .9, attr=True), np.array([.022, .085, .018])*stripe(gv[:, 1])[:, None])
B = 230000; by = 3.6-13*rng.random(B)**1.5; bx = rng.uniform(-1, 1, B)*(1.6+.62*(5-by)); th = rng.uniform(0, 2*math.pi, B); h = rng.uniform(.022, .05, B); ln = rng.normal(0, .014, (B, 2))
c = np.c_[bx, by, np.zeros(B)]; dx = np.c_[np.cos(th), np.sin(th), np.zeros(B)]*.0032*(1+np.clip(-by, 0, 9)*.25)[:, None]; tip = c+np.c_[ln, h]
line = (np.abs(by) < .06) & (np.abs(bx) < 9); gc = np.where(line[:, None], [.75, .77, .75], np.array([.045, .17, .03])*(stripe(by)*rng.uniform(.6, 1.35, B))[:, None])
mesh("grass", np.stack([c-dx, c+dx, tip], 1).reshape(-1, 3), np.arange(3*B).reshape(-1, 3), mat("grass", (1, 1, 1), .55, attr=True), np.repeat(gc, 3, 0))
# --- stands: thousands of small neutral dots of light and cloth, far out of focus
M = 15000; cx = rng.uniform(-60, 60, M); row = rng.integers(0, 40, M); cv = np.c_[cx, -62-row*.8, 2.2+row*.52+rng.normal(0, .1, M)]; pal = np.array([[.5, .48, .45], [.12, .12, .14], [.32, .3, .3], [.62, .6, .56], [.2, .17, .15], [.38, .28, .2]])
cc = pal[rng.integers(0, 6, M)]*rng.uniform(.25, 1, M)[:, None]; fl = rng.random(M) < .012; cc[fl] = 14
qd = np.array([[-.26, 0, -.36], [.26, 0, -.36], [.26, 0, .36], [-.26, 0, .36]]); mesh("crowd", (cv[:, None]+qd).reshape(-1, 3), np.arange(4*M).reshape(-1, 4), mat("crowd", (1, 1, 1), 1, .28, True), np.repeat(cc, 4, 0))
mesh("board", [(-60, -58, 0), (60, -58, 0), (60, -58, 1.1), (-60, -58, 1.1)], [(0, 1, 2, 3)], mat("board", (.10, .16, .30), .5, 1.1))
lamp = mat("lamp", (1, .96, .88), .5, 90.)
for sx in (-40, -19, 7.5, 34):
    for i in range(6):
        for j in range(3): bpy.ops.mesh.primitive_circle_add(radius=.42, fill_type="NGON", location=(sx+(i-2.5)*1.15, -90, 27+j*1.15), rotation=(math.pi/2, 0, 0)); bpy.context.object.data.materials.append(lamp)
def area(p, t, e, s, c): l = bpy.data.lights.new("a", "AREA"); l.energy = e; l.size = s; l.color = c; o = bpy.data.objects.new("a", l); C.objects.link(o); o.location = p; o.rotation_euler = (Vector(t)-Vector(p)).to_track_quat("-Z", "Y").to_euler()
area((-16, -22, 17), (0, 0, 1), 15000, 3, (1, .95, .86)); area((17, -20, 16), (0, 0, 1), 13000, 3, (.86, .93, 1)); area((-5, 9, 7), (0, 0, 1.2), 900, 4, (1, .93, .84))
wo = bpy.data.worlds.new("w"); S.world = wo; wo.use_nodes = True; wo.node_tree.nodes["Background"].inputs[0].default_value = (.006, .011, .026, 1); wo.node_tree.nodes["Background"].inputs[1].default_value = 1

cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); C.objects.link(cam); S.camera = cam; cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36; cd.lens = 50; cd.dof.use_dof = True; cd.dof.aperture_fstop = .9
def setup(f):
    p = pos(f); ball.location = p; w = min(f, HIT)*.42+(1-math.exp(-max(0, f-HIT)/9))*1.6; ball.rotation_euler = (-w, .35*w, .2)
    s = max(0, f-HIT)/30; k = math.exp(-5*s)*(f >= HIT); cam.location = (.95+.018*k*math.sin(61*s), 4.7-.0085*f+.02*k*math.cos(47*s), .82+.02*k*math.sin(83*s)); t = Vector((.38, -2, 1.62+.02*k*math.sin(52*s))); cam.rotation_euler = (t-cam.location).to_track_quat("-Z", "Y").to_euler("XYZ", cam.rotation_euler)   # stay close to the last angle: a jump of 360 degrees smears the frame
    cd.dof.focus_distance = cam.location.y-NET_Y-.25 if f > HIT-9 else 4.75-NET_Y+max(0, (HIT-9-f))*.09
for f in range(-1, N+2):                                                       # keys give true motion blur on the ball
    setup(f)
    for o, ks in ((ball, ("location", "rotation_euler")), (cam, ("location", "rotation_euler"))):
        for k in ks: o.keyframe_insert(k, frame=f)
    cd.dof.keyframe_insert("focus_distance", frame=f)
S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = a.samples; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .04; S.cycles.use_denoising = True; S.cycles.denoiser = "OPENIMAGEDENOISE"; S.cycles.max_bounces = 4; S.cycles.sample_clamp_indirect = 3
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = W, H, 100; S.render.fps = 30; S.render.use_motion_blur = True; S.render.motion_blur_shutter = .5; S.render.use_persistent_data = True
S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"; S.view_settings.exposure = .35; S.render.image_settings.file_format = "PNG"
os.makedirs(a.out, exist_ok=True); i, m = map(int, a.part.split("/")); L = list(map(int, a.frames.split(","))) if a.frames else list(range(N))[i::m]
for f in L:
    S.frame_set(f); nets[0].data.vertices.foreach_set("co", net_at(f).ravel()); nets[0].data.update(); S.render.filepath = os.path.join(os.path.abspath(a.out), f"{f:04d}.png"); bpy.ops.render.render(write_still=True)
