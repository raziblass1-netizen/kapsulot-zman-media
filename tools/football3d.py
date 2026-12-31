"""football3d - real 3D football shots for the Reels (prototype, 2026-12-28).
Software renderer (numpy + numba + cv2): no GPU, no Blender. One world (pitch, goal, stands, crowd) and a free camera, so
every scene can have its own angle; players are smooth 3D bodies with joints, lit by a key light, a rim light and shadows.

    import football3d as f3
    cam = f3.Cam((x, y, z), look=(x, y, z), fov=40)
    im  = f3.render(cam, players=[f3.Player((0, 0, 12), yaw=3.1, pose=f3.run(t), shirt=(..), num="10")], ball=(0, .11, 11))
Metres. Goal line is z=0, goal centre x=0, pitch runs to z=105, y is up. yaw 0 = faces +z, pi = faces the goal.
Returns a 1080x1920 PIL RGB image, i.e. a drop-in for v050.stadium() inside scene(k, lt, dur, t)."""
import os, sys, math
import numpy as np, cv2
from numba import njit, prange
from PIL import Image, ImageDraw, ImageFont
ROOT = os.environ.get("KAPSULOT_ROOT", os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import W, H, FB, ease
import atmosphere
V = lambda *a: np.array(a, np.float64)
nrm = lambda v: v / (np.linalg.norm(v) + 1e-9)
def rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])

class Cam:
    """fov = vertical, degrees. blur = background blur (px), focus handled by blur only."""
    def __init__(s, pos, look, fov=40, roll=0.0, blur=0.0, at=(420, 850)):
        s.o = V(*pos); s.f = g = nrm(V(*look) - s.o); s.k = H / 2 / math.tan(math.radians(fov) / 2)
        for _ in range(6):   # aim so that `look` lands on pixel `at` (left of Doctor Roni, above the subtitle)
            s.r = nrm(np.cross(s.f, V(0, 1, 0))); s.u = np.cross(s.r, s.f); z = g @ s.f; s.f = nrm(s.f - s.r * ((at[0] - W / 2) / s.k - g @ s.r / z) + s.u * ((at[1] - H / 2) / s.k + g @ s.u / z))
        s.r = nrm(np.cross(s.f, V(0, 1, 0))); s.u = np.cross(s.r, s.f)
        if roll: c, n = math.cos(roll), math.sin(roll); s.r, s.u = s.r * c + s.u * n, s.u * c - s.r * n
        s.blur = blur
    def proj(s, P):
        q = np.atleast_2d(P) - s.o; z = q @ s.f; zz = np.maximum(z, 0.05)
        return np.stack([W / 2 + s.k * (q @ s.r) / zz, H / 2 - s.k * (q @ s.u) / zz], 1), z

# ------------------------------------------------------------------ poses (angles in radians; L = character's left)
REST = dict(hL=.05, hR=-.05, aL=.10, aR=.10, kL=.08, kR=.08, sL=.05, sR=.05, bL=.28, bR=.28, eL=.35, eR=.35, lean=.03, twist=0., roll=0., pitch=0.,
            up=0., nod=0., turn=0., fL=0., fR=0.)
def P(**k): d = dict(REST); d.update(k); return d
def mix(a, b, q): return {k: a[k] + (b[k] - a[k]) * q for k in a}
def keys(kf, t):
    if t <= kf[0][0]: return kf[0][1]
    for (t0, a), (t1, b) in zip(kf, kf[1:]):
        if t <= t1: return mix(a, b, ease((t - t0) / (t1 - t0)))
    return kf[-1][1]
def run(t, speed=6.0, phase=0.0):
    """Run cycle; the leg frequency follows the speed (m/s) so the feet do not skate much."""
    w = 4 + speed * 1.25; p = t * w + phase; s, c = math.sin(p), math.cos(p); A = .45 + .06 * speed
    return P(hL=.22 + A * s, hR=.22 - A * s, kL=.25 + 1.35 * max(0, c), kR=.25 + 1.35 * max(0, -c), sL=-.95 * s, sR=.95 * s, eL=1.45, eR=1.45,
             bL=.22, bR=.22, lean=.10 + .025 * speed, twist=-.28 * s, up=.07 * abs(s), nod=-.12, fL=-.3 * max(0, -s), fR=-.3 * max(0, s))
KICK_T = .30  # the ball leaves the right boot this long after kick() starts
def kick(t):
    return keys([(0, P(hL=.75, kL=.3, hR=-.75, kR=1.0, sL=-.9, bL=.5, sR=.8, eL=.7, eR=1.1, lean=.1, twist=.3)),
                 (.17, P(hL=.35, kL=.45, hR=-.85, kR=1.75, sL=-.5, bL=1.35, sR=.6, bR=.5, eL=.3, eR=.8, lean=-.05, twist=.45, fR=-.5)),
                 (.30, P(hL=.02, kL=.30, hR=.50, kR=.12, sL=.5, bL=1.1, sR=-.6, bR=.6, eL=.4, eR=.6, lean=.02, twist=-.2, fR=-.6)),
                 (.45, P(hL=-.15, kL=.10, hR=1.35, kR=.15, sL=1.2, bL=.7, sR=-1.0, bR=.8, eL=.6, eR=.4, lean=-.12, twist=-.5, up=.05, fR=-.5)),
                 (.80, P(hL=.1, kL=.2, hR=.5, kR=.5, sL=.4, bL=.5, sR=-.3, bR=.5, lean=.1))], t)
def cheer(t):
    j = abs(math.sin(t * 6)); return P(sL=2.75, sR=2.75, bL=.35, bR=.35, eL=.25 + .2 * j, eR=.25 + .2 * j, kL=.15 + .9 * j, kR=.15 + .7 * j, hL=.1 + .5 * j, hR=.05, up=.28 * j, lean=-.08, nod=-.15)
def ready(t):
    s = math.sin(t * 7); return P(hL=.55, hR=.55, kL=.95 + .08 * s, kR=.95 - .08 * s, aL=.28, aR=.28, sL=.6, sR=.6, bL=.75, bR=.75, eL=.6, eR=.6, lean=.32, nod=-.3)
def dive(t, side=1):
    """Keeper dive to his left (side=1) or right (-1)."""
    a = ready(0); b = P(hL=.2, hR=.5, kL=.25, kR=1.1, aL=.25, aR=.15, sL=2.7, sR=2.6, bL=.2, bR=.2, eL=.15, eR=.25, roll=-1.15 * side, up=.75, lean=-.05)
    if side < 0: b.update(hL=.5, hR=.2, kL=1.1, kR=.25)
    return mix(a, b, ease(t / .38))
def card(t): return P(sR=2.6 + .06 * math.sin(t * 9), bR=.15, eR=.2, bL=.45, eL=1.5, sL=-.2, lean=-.05)

# ------------------------------------------------------------------ player = joints -> smooth primitives
SKINM, SHIRT, SHORTS, SOCK, BOOT, HAIR, FACE, GLOVE, TRIM = range(9)
class Player:
    def __init__(s, pos, yaw=0., pose=None, shirt=(245, 248, 255), shorts=(30, 60, 160), socks=None, trim=(30, 80, 200), num="10", ncol=(30, 80, 200),
                 skin=(238, 176, 142), hair=(56, 42, 34), hairstyle="short", face="smile", scale=1.0, gloves=None, blink=0., gaze=(0., 0.), boots=(25, 25, 32), beard=0.):
        s.pos, s.yaw, s.pose, s.num, s.face, s.scale, s.blink, s.gaze, s.hs, s.gl, s.beard = pos, yaw, pose or REST, num, face, scale, blink, gaze, hairstyle, gloves, beard
        s.cols = np.array([skin, shirt, shorts, socks or shirt, boots, hair, skin, gloves or skin, trim, ncol], np.float64) / 255; s.cols = s.cols ** 2.2
        s.build()
    def build(s):
        p = s.pose; R0 = ry(s.yaw) @ rz(p["roll"]) @ rx(p["pitch"]); pr = []; S = s.scale
        def cone(m, g, a, b, ra, rb, k=.03, cut=0): pr.append([0 if not cut else 2, m, g, *a, *b, ra, rb, k] + [0.] * 9 + [0, 0, 0, 0])
        def ell(m, g, c, r, R, k=.03, cut=None): pr.append([1 if cut is None else 3, m, g, *c, *r, 0, 0, k, *R.T.flatten(), *(cut or (0, 0, 0, 0))])
        hip = V(0, 0, 0); Rt = R0 @ ry(p["twist"]) @ rx(p["lean"])
        low = []
        for sd, L in ((1, "L"), (-1, "R")):
            Rh = R0 @ rx(-p["h" + L]) @ rz(sd * p["a" + L]); a = hip + R0 @ V(sd * .095, -.02, 0); kn = a + Rh @ V(0, -.33, 0)
            Rk = Rh @ rx(p["k" + L]); an = kn + Rk @ V(0, -.33, 0); Rf = Rk @ rx(-p["f" + L] * -1); toe = an + Rf @ V(sd * .015, -.045, .135); heel = an + Rf @ V(0, -.04, -.035)
            g = 10 + (sd > 0) * 10
            cone(SHORTS, 2, a, a + (kn - a) * .66, .108, .118, .05, cut=1)
            cone(SKINM, g, a + (kn - a) * .5, kn, .078, .062, .04); cone(SKINM, g, kn, kn + (an - kn) * .3, .060, .064, .03)
            cone(SOCK, g + 1, kn + (an - kn) * .20, kn + (an - kn) * .55, .070, .070, .03); cone(SOCK, g + 1, kn + (an - kn) * .55, an, .068, .047, .03)
            cone(BOOT, g + 2, heel, toe, .054, .050, .03); cone(BOOT, g + 2, an, an + Rf @ V(0, -.03, .02), .054, .052, .03)
            low += [heel[1] - .055, toe[1] - .052]
        ell(SHORTS, 2, hip + R0 @ V(0, .02, 0), (.175, .12, .135), R0, .05)
        T = lambda x, y, z: hip + Rt @ V(x, y, z)
        # shirt: hem hangs over the shorts, chest a little wider
        ell(SHIRT, 3, T(0, .10, 0), (.178, .135, .140), Rt, .07); ell(SHIRT, 3, T(0, .30, .005), (.190, .165, .135), Rt, .07); cone(SHIRT, 3, T(-.12, .385, -.005), T(.12, .385, -.005), .078, .078, .06)
        for sd, L in ((1, "L"), (-1, "R")):
            sh = T(sd * .185, .385, -.005); Ra = Rt @ rx(-p["s" + L]) @ rz(sd * p["b" + L]); el = sh + Ra @ V(0, -.215, 0); Re = Ra @ rx(-p["e" + L]); wr = el + Re @ V(0, -.19, 0)
            cone(SHIRT, 3, sh, sh + (el - sh) * .72, .074, .080, .05, cut=1)
            g = 30 + (sd > 0) * 10
            cone(SKINM, g, sh, el, .052, .046, .03); cone(SKINM, g, el, wr, .046, .036, .03)
            m = GLOVE; hc = wr + Re @ V(0, -.045, .0); gs = 1.35 if s.gl else 1.0
            ell(m, g + 1, hc, (.034 * gs, .055 * gs, .046 * gs), Re, .02); cone(m, g + 1, hc + Re @ V(0, .01, .03 * gs), hc + Re @ V(0, -.03, .058 * gs), .017 * gs, .014 * gs, .02)
            for q in (-.026, 0, .026): cone(m, g + 1, hc + Re @ V(0, -.03, q * gs), hc + Re @ V(0, -.075 * gs, q * 1.15 * gs), .0165 * gs, .0135 * gs, .010)
            if L == "R": s.handR = hc + Re @ V(0, -.09, 0)
        nk = T(0, .43, 0); Rn = Rt @ rx(p["nod"] - p["lean"] * .6) @ ry(p["turn"] - p["twist"] * .7)
        cone(TRIM, 4, nk + Rt @ V(0, .012, .004), nk + Rt @ V(0, .035, .006), .080, .070, .02)
        cone(SKINM, 5, nk, nk + Rn @ V(0, .13, .01), .062, .062, .02)
        hc = nk + Rn @ V(0, .262, .022); s.head = hc; X = lambda x, y, z: hc + Rn @ V(x, y, z)
        ell(FACE, 6, hc, (.178, .192, .176), Rn, .05); ell(FACE, 6, X(0, -.082, .022), (.138, .108, .138), Rn, .06)
        ell(FACE, 6, X(0, -.030, .178), (.026, .024, .026), Rn, .022)
        for sd in (1, -1): ell(FACE, 6, X(sd * .180, -.02, -.012), (.022, .044, .034), Rn, .015)
        if s.hs != "bald":
            ell(HAIR, 7, X(0, .022, -.014), (.197, .204, .194), Rn, .03, cut=(0., -.60, .80, .040))      # cap, cut in front of the forehead
            if s.hs == "short":
                for i, x in enumerate((-.13, -.075, -.015, .05, .11)): cone(HAIR, 7, X(x, .165 - abs(x) * .35, .060), X(x + .055, .228 - abs(x) * .55, .150 - abs(x) * .3), .056, .006, .045)
            if s.hs == "curly":
                rn = np.random.RandomState(3)
                for i in range(18):
                    a = rn.uniform(0, 6.28); e = rn.uniform(.25, 1.4); c = V(math.cos(a) * math.cos(e) * .185, .03 + math.sin(e) * .19, -.02 + math.sin(a) * math.cos(e) * .17)
                    if c[2] < .10 or c[1] > .13: ell(HAIR, 7, X(*c), (.062, .062, .062), Rn, .018)
            if s.hs == "long": cone(HAIR, 7, X(0, .02, -.12), X(0, -.20, -.13), .13, .085, .05)
        a = np.array(pr); a[:, [3, 4, 5]] *= S; e = np.isin(a[:, 0], (0, 2)); a[:, 6:9] *= S; a[:, 9:12] *= S; a[:, 24] *= S
        off = V(*s.pos); off[1] += p["up"] * S - min(low) * S if p["roll"] == 0 else (.50 + p["up"]) * S
        a[:, 3:6] += off; a[e, 6:9] += off
        c = np.where(e[:, None], (a[:, 3:6] + a[:, 6:9]) / 2, a[:, 3:6]); rad = np.where(e, np.linalg.norm(a[:, 3:6] - a[:, 6:9], axis=1) / 2 + np.maximum(a[:, 9], a[:, 10]), a[:, 6:9].max(1))
        a = np.column_stack([a, c, rad]); s.prims = a[np.argsort(a[:, 2], kind="stable")]; s.head = s.head * S + off; s.Rn, s.Rt = Rn, Rt; s.tc = T(0, .24, 0) * S + off
        s.handR = s.handR * S + off; s.bc = T(0, .03, 0) * S + off; s.br = 1.12 * S

@njit(fastmath=True, cache=True)
def _sdf(pr, x, y, z):
    best = 1e9; bi = 0; gd = 1e9; gi = 0; cg = -1.0
    for i in range(pr.shape[0]):
        q = pr[i]
        if q[2] != cg:
            if gd < best: best = gd; bi = gi
            gd = 1e9; cg = q[2]
        px = x - q[25]; py = y - q[26]; pz = z - q[27]; d = min(best, gd) + q[28] + q[11]
        if d < 1e3 and px * px + py * py + pz * pz > d * d: continue
        px = x - q[3]; py = y - q[4]; pz = z - q[5]
        if q[0] == 0 or q[0] == 2:
            bx = q[6] - q[3]; by = q[7] - q[4]; bz = q[8] - q[5]; bb = bx * bx + by * by + bz * bz + 1e-9; h = (px * bx + py * by + pz * bz) / bb
            hc = min(1., max(0., h)); ex = px - bx * hc; ey = py - by * hc; ez = pz - bz * hc
            d = math.sqrt(ex * ex + ey * ey + ez * ez) - (q[9] + (q[10] - q[9]) * hc)
            if q[0] == 2: d = max(d, (h - 1) * math.sqrt(bb) - .004)
        else:
            lx = q[12] * px + q[13] * py + q[14] * pz; ly = q[15] * px + q[16] * py + q[17] * pz; lz = q[18] * px + q[19] * py + q[20] * pz
            a = lx / q[6]; b = ly / q[7]; c = lz / q[8]; k0 = math.sqrt(a * a + b * b + c * c); a /= q[6]; b /= q[7]; c /= q[8]; k1 = math.sqrt(a * a + b * b + c * c) + 1e-9
            d = k0 * (k0 - 1) / k1
            if q[0] == 3:
                e = lx * q[21] + ly * q[22] + lz * q[23] - q[24]; kk = .012; hh = max(kk - abs(d - e), 0.) / kk; d = max(d, e) + hh * hh * kk * .25
        k = q[11]
        if gd > 1e8: gd = d; gi = i
        else:
            hh = max(k - abs(gd - d), 0.) / k
            if d < gd: gi = i
            gd = min(gd, d) - hh * hh * k * .25
    if gd < best: best = gd; bi = gi
    return best, bi

@njit(fastmath=True, cache=True)
def _ss(a, b, x): x = min(1., max(0., (x - a) / (b - a))); return x * x * (3 - 2 * x)

@njit(fastmath=True, cache=True)
def _ggx(nl, nv, nh, vh, ro, f0):
    """Cook-Torrance specular x n.l"""
    if nl <= 0: return 0.
    a2 = ro ** 4; d = a2 / (math.pi * (nh * nh * (a2 - 1) + 1) ** 2); k = (ro + 1) ** 2 / 8; g = 1 / ((nl * (1 - k) + k) * (nv * (1 - k) + k)); return min(8., d * g * .25 * nl * math.pi) * (f0 + (1 - f0) * (1 - vh) ** 5)

@njit(fastmath=True, cache=True)
def _seg(x, y, x0, y0, x1, y1):
    bx = x1 - x0; by = y1 - y0; h = min(1., max(0., ((x - x0) * bx + (y - y0) * by) / (bx * bx + by * by))); return math.hypot(x - x0 - bx * h, y - y0 - by * h)

@njit(fastmath=True, cache=True)
def _face(x, y, w, fc, blink, gx, gy, beard, c, hair):
    """Paint eyes, brows and mouth. x,y = head-local metres (scale 1); w = anti-alias width. Edits c in place, returns gloss."""
    gloss = 0.
    if beard > 0:
        b = _ss(-.035, -.075, y - .25 * abs(x) * 0) * beard * _ss(.05, .035, math.hypot(x, (y + .098) * 1.4) * -1 + .085)
        for i in range(3): c[i] = c[i] * (1 - b) + hair[i] * b
    for i in range(3): pass
    ck = math.exp(-((abs(x) - .098) ** 2 + (y + .055) ** 2) / .0011) * .35; c[1] *= 1 - ck * .55; c[2] *= 1 - ck * .5   # cheeks
    ax = abs(x); sgn = 1. if x > 0 else -1.
    wide = 1.18 if fc == 1 else (.80 if fc == 3 else 1.)
    ry = .043 * wide * (1 - blink) + .002; ex = (ax - .066) / .034; ey = (y - .018) / ry; r = math.sqrt(ex * ex + ey * ey)
    ol = _ss(1.17 + w / .034, 1.17, r)
    for i in range(3): c[i] *= 1 - .80 * ol
    a = _ss(1.0 + w / .034, 1.0, r)
    if a > 0:
        ix = x - sgn * .062 - gx * .012; iy = y - .016 - gy * .014; rr = math.hypot(ix, iy)
        e0 = .93; e1 = .94; e2 = .96
        k = _ss(.0262 + w, .0262, rr); br = .5 + 9 * max(0., -iy); e0 += k * (.20 * br - e0); e1 += k * (.085 * br - e1); e2 += k * (.03 * br - e2)
        k = _ss(.0150 + w, .0150, rr); e0 *= 1 - k; e1 *= 1 - k; e2 *= 1 - k
        k = max(_ss(.0075 + w, .0075, math.hypot(ix + .009, iy - .011)), .6 * _ss(.004 + w, .004, math.hypot(ix - .009, iy + .010))); e0 += k * (1 - e0); e1 += k * (1 - e1); e2 += k * (1 - e2)
        sh = 1 - .35 * _ss(.3, 1., ey); c[0] += a * (e0 * sh - c[0]); c[1] += a * (e1 * sh - c[1]); c[2] += a * (e2 * sh - c[2]); gloss = a
    # brows: 0 smile, 1 wow, 2 shout/joy, 3 focused, 4 sad
    yi = .079; yo = .082
    if fc == 1: yi = .098; yo = .092
    if fc == 3: yi = .055; yo = .082
    if fc == 4: yi = .092; yo = .070
    d = min(_seg(ax, y, .034, yi, .068, (yi + yo) / 2 + .010), _seg(ax, y, .068, (yi + yo) / 2 + .010, .104, yo - .006)); k = _ss(.0095 + w, .0095, d)
    for i in range(3): c[i] += k * (hair[i] * .8 - c[i])
    # mouth
    my = -.092
    if fc == 0 or fc == 3 or fc == 4:
        cv = 5.5 if fc == 0 else (-5. if fc == 4 else -1.0); hw = .048 if fc == 0 else .034
        yy = my + cv * (x * x - hw * hw * .5); d = max(abs(y - yy) / math.sqrt(1 + (2 * cv * x) ** 2), ax - hw); k = _ss(.0045 + w, .0045, d)
        c[0] += k * (.12 - c[0]); c[1] += k * (.02 - c[1]); c[2] += k * (.02 - c[2])
    else:
        if fc == 1: mx = x / .026; mv = (y - my) / .034; r = math.sqrt(mx * mx + mv * mv); wn = w / .03; top = 9.
        else: mx = x / .062; mv = (y - my - .022); r = max(math.sqrt(mx * mx + (mv / .060) ** 2), 1 + (mv - 2.6 * x * x) / .04); wn = w / .05; top = mv - 2.6 * x * x
        k = _ss(1.12 + wn, 1.10, r); c[0] += k * (.30 - c[0]); c[1] += k * (.06 - c[1]); c[2] += k * (.06 - c[2])
        k = _ss(1. + wn, 1., r); m0 = .10; m1 = .008; m2 = .012
        if fc == 2:
            tt = _ss(-.0145 - w, -.0145, top); m0 += tt * (.9 - m0); m1 += tt * (.88 - m1); m2 += tt * (.84 - m2)
            tg = _ss(1.0, .8, math.hypot(x / .04, (mv + .052) / .022)); m0 += tg * (.62 - m0); m1 += tg * (.11 - m1); m2 += tg * (.12 - m2)
        c[0] += k * (m0 - c[0]); c[1] += k * (m1 - c[1]); c[2] += k * (m2 - c[2])
    return gloss

@njit(fastmath=True, cache=True, parallel=True)
def _trace(pr, cols, bc, br, O, F, R, U, K, x0, y0, x1, y1, W_, H_, KEY, RIM, amb, kc, rc, fc, blink, gaze, beard, hd, Rn, tc, Rt, num, S):
    out = np.zeros((y1 - y0, x1 - x0, 4), np.float32)
    TS = 24; ny_ = (y1 - y0 + TS - 1) // TS; nx_ = (x1 - x0 + TS - 1) // TS
    for tile in prange(ny_ * nx_):
      c = np.zeros(3); tj = (tile // nx_) * TS; ti = (tile % nx_) * TS
      sx = (ti + TS / 2 + x0 - W_ / 2) / K; sy = (H_ / 2 - tj - TS / 2 - y0) / K; ax = F[0] + R[0] * sx + U[0] * sy; ay = F[1] + R[1] * sx + U[1] * sy; az = F[2] + R[2] * sx + U[2] * sy; L = math.sqrt(ax * ax + ay * ay + az * az); ax /= L; ay /= L; az /= L
      idx = np.zeros(pr.shape[0], np.int64); cn = 0
      for q0 in range(pr.shape[0]):
        ex = pr[q0, 25] - O[0]; ey = pr[q0, 26] - O[1]; ez = pr[q0, 27] - O[2]; h = ex * ax + ey * ay + ez * az; d2 = ex * ex + ey * ey + ez * ez - h * h; rr = pr[q0, 28] + pr[q0, 11] + max(h, 0.) * (TS * .75 + 2) / K
        if h > -pr[q0, 28] and d2 < rr * rr: idx[cn] = q0; cn += 1
      if cn == 0: continue
      pc = pr[idx[:cn]]
      for j in range(tj, min(tj + TS, y1 - y0)):
        for i in range(ti, min(ti + TS, x1 - x0)):
            sx = (i + x0 + .5 - W_ / 2) / K; sy = (H_ / 2 - j - y0 - .5) / K
            dx = F[0] + R[0] * sx + U[0] * sy; dy = F[1] + R[1] * sx + U[1] * sy; dz = F[2] + R[2] * sx + U[2] * sy; L = math.sqrt(dx * dx + dy * dy + dz * dz); dx /= L; dy /= L; dz /= L
            ox = O[0] - bc[0]; oy = O[1] - bc[1]; oz = O[2] - bc[2]; b = ox * dx + oy * dy + oz * dz; disc = b * b - (ox * ox + oy * oy + oz * oz - br * br)
            if disc <= 0: continue
            disc = math.sqrt(disc); t = max(.05, -b - disc); te = -b + disc; px = 1. / (K * L) ; mn = 1e9; tm = t; d = 0.; hit = False
            for _ in range(56):
                d, m = _sdf(pc, O[0] + dx * t, O[1] + dy * t, O[2] + dz * t); q = d / (t * px)
                if q < mn: mn = q; tm = t
                if q < .3: hit = True; break
                t += d * .92
                if t > te: break
            al = 1.
            if not hit:
                if mn > 1.3: continue
                al = 1.3 - mn; al = min(1., al); t = tm
            X = O[0] + dx * t; Y = O[1] + dy * t; Z = O[2] + dz * t
            d, m = _sdf(pc, X, Y, Z); e = max(.0012, px * t * .6)
            a1, _m = _sdf(pc, X + e, Y - e, Z - e); a2, _m = _sdf(pc, X - e, Y - e, Z + e); a3, _m = _sdf(pc, X - e, Y + e, Z - e); a4, _m = _sdf(pc, X + e, Y + e, Z + e)
            nx = a1 - a2 - a3 + a4; ny = -a1 - a2 + a3 + a4; nz = -a1 + a2 - a3 + a4; L = math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-9; nx /= L; ny /= L; nz /= L
            mat = int(pc[m, 1]); c[:] = cols[mat]; gloss = 0.; w = px * t / S * 1.2
            sheen = .10; pw = 18.
            if mat == 6:
                gx = X - hd[0]; gy = Y - hd[1]; gz = Z - hd[2]; lx = (Rn[0, 0] * gx + Rn[1, 0] * gy + Rn[2, 0] * gz) / S; ly = (Rn[0, 1] * gx + Rn[1, 1] * gy + Rn[2, 1] * gz) / S; lz = (Rn[0, 2] * gx + Rn[1, 2] * gy + Rn[2, 2] * gz) / S
                if lz > .03 and abs(lx) < .16: gloss = _face(lx, ly, w, fc, blink, gaze[0], gaze[1], beard, c, cols[5])
                sheen = .13 * (1 - gloss); pw = 26.
            elif mat == 1 or mat == 2:
                gx = X - tc[0]; gy = Y - tc[1]; gz = Z - tc[2]; lx = (Rt[0, 0] * gx + Rt[1, 0] * gy + Rt[2, 0] * gz) / S; ly = (Rt[0, 1] * gx + Rt[1, 1] * gy + Rt[2, 1] * gz) / S; lz = (Rt[0, 2] * gx + Rt[1, 2] * gy + Rt[2, 2] * gz) / S
                f = math.sin(ly * 46 + lx * 30 + 3 * math.sin(lx * 17 + ly * 9)) * math.sin(lx * 21 - ly * 13 + 1.) * (.16 if mat == 1 else .22)   # cloth folds
                nx += f * Rt[0, 1] + .6 * f * Rt[0, 0]; ny += f * Rt[1, 1] + .6 * f * Rt[1, 0]; nz += f * Rt[2, 1] + .6 * f * Rt[2, 0]; L = math.sqrt(nx * nx + ny * ny + nz * nz); nx /= L; ny /= L; nz /= L
                if mat == 1 and pc[m, 0] == 2:   # sleeve cuff
                    q = pc[m]; bx = q[6] - q[3]; by = q[7] - q[4]; bz = q[8] - q[5]; h = ((X - q[3]) * bx + (Y - q[4]) * by + (Z - q[5]) * bz) / (bx * bx + by * by + bz * bz)
                    if h > .84: c[:] = cols[8]
                elif mat == 1:
                    sz = .115 if lz > 0 else .150; u = (lx if lz > 0 else -lx) / sz; v = (-ly + (.045 if lz > 0 else .0)) / sz
                    if abs(u) < 1 and abs(v) < 1:
                        fu = (u + 1) * .5 * (num.shape[1] - 1.01); fv = (v + 1) * .5 * (num.shape[0] - 1.01); iu = int(fu); iv = int(fv); fu -= iu; fv -= iv
                        a = (num[iv, iu] * (1 - fu) + num[iv, iu + 1] * fu) * (1 - fv) + (num[iv + 1, iu] * (1 - fu) + num[iv + 1, iu + 1] * fu) * fv
                        for q_ in range(3): c[q_] += a * (cols[9][q_] - c[q_])
                sheen = .05; pw = 8.
            elif mat == 5:
                gx = X - hd[0]; gy = Y - hd[1]; gz = Z - hd[2]; lx = (Rn[0, 0] * gx + Rn[1, 0] * gy + Rn[2, 0] * gz) / S; lz = (Rn[0, 2] * gx + Rn[1, 2] * gy + Rn[2, 2] * gz) / S; f = math.sin(lx * 120 + 1.5 * math.sin(lz * 14)) * .10 * min(1., .004 / w); nx += f; ny += f * .5; sheen = .22; pw = 14.
            elif mat == 4: sheen = .5; pw = 40.
            # light: key (with self shadow), rim from behind, sky/grass ambient, AO
            kd = nx * KEY[0] + ny * KEY[1] + nz * KEY[2]; sh = 1.
            if kd > 0:
                s = .02
                for _ in range(9):
                    q, _m = _sdf(pr, X + nx * .008 + KEY[0] * s, Y + ny * .008 + KEY[1] * s, Z + nz * .008 + KEY[2] * s); sh = min(sh, .5 + .5 * 9 * q / s)
                    if sh < .02: sh = 0.; break
                    s += max(.02, q)
                    if s > .8: break
            sh = max(0., sh); sh = sh * sh * (3 - 2 * sh)
            wr = .22 if (mat == 0 or mat == 6 or mat == 7) else .08; df = max(0., (kd + wr) / (1 + wr)) * (sh if kd > 0 else 1.)
            q1, _m = _sdf(pr, X + nx * .05, Y + ny * .05, Z + nz * .05); q2, _m = _sdf(pr, X + nx * .13, Y + ny * .13, Z + nz * .13); ao = min(1., max(0., 1 - 5.5 * (.05 - q1) - 1.9 * (.13 - q2))); ao = .25 + .75 * ao
            nv = max(0., -(nx * dx + ny * dy + nz * dz)); fr = (1 - nv) ** 3; rd = max(0., nx * RIM[0] + ny * RIM[1] + nz * RIM[2])
            hx = KEY[0] - dx; hy = KEY[1] - dy; hz = KEY[2] - dz; L = math.sqrt(hx * hx + hy * hy + hz * hz); sp = max(0., (nx * hx + ny * hy + nz * hz) / L); ro = .16 if gloss > .4 else (.30 if mat == 4 else (.42 if mat == 5 else (.50 if mat == 0 or mat == 6 or mat == 7 else .72))); sp1 = _ggx(max(0., kd), max(.05, nv), sp, max(0., (KEY[0] * hx + KEY[1] * hy + KEY[2] * hz) / L), ro, .04) * sh
            up = .5 + .5 * ny
            for q_ in range(3):
                gr = (.05, .16, .05)[q_]; A = amb[q_] * (.35 + .65 * up) * 1. + gr * (1 - up) * .9
                ss = (.13, .02, .01)[q_] * wr * 4 * max(0., 1 - abs(kd) * 2.5) if wr > .2 else 0.
                out[j, i, q_] = c[q_] * (kc[q_] * df + A * ao + ss) + rc[q_] * (rd * (.25 * c[q_] + .10) + fr * rd * .9 + fr * .05) * ao + sp1 * kc[q_] * .9
            out[j, i, 3] = al
    return out

# ------------------------------------------------------------------ stadium
def _crowd_tex(cols, seed=5):
    """28 m wide x 26 m deep stand, 40 px per metre, people in rows with heads and shoulders."""
    rn = np.random.RandomState(seed); pm = 40; im = np.zeros((26 * pm, 28 * pm, 3), np.float32); im[:] = (.02, .024, .035)
    skin = [(.55, .33, .2), (.42, .24, .14), (.62, .4, .27), (.25, .13, .08)]
    for r in range(31, -1, -1):
        s = r * .82 * pm + 8; y = 26 * pm - 1 - int(s)
        cv2.rectangle(im, (0, y - 1), (28 * pm, y + 5), (.045, .05, .07), -1)
        for k in range(50):
            x = int((k + .5) * .56 * pm + rn.randint(-3, 4))
            if k % 25 in (0, 1): cv2.rectangle(im, (x - 12, y - 30), (x + 12, y + 4), (.10, .10, .11), -1); continue
            if rn.rand() < .06: continue
            c = np.array(cols[rn.randint(len(cols))]) / 255.; c = (c ** 2.2) * rn.uniform(.45, 1.); sk = np.array(skin[rn.randint(4)]) * rn.uniform(.7, 1.1); yo = y + rn.randint(-3, 3)
            cv2.ellipse(im, (x, yo), (10, 21), 0, 180, 360, c.tolist(), -1, cv2.LINE_AA)
            if rn.rand() < .22:
                for q in (-1, 1): cv2.line(im, (x + q * 7, yo - 14), (x + q * 9, yo - 40), sk.tolist(), 4, cv2.LINE_AA)
            cv2.ellipse(im, (x, yo - 25), (6, 9), 0, 0, 360, sk.tolist(), -1, cv2.LINE_AA); cv2.ellipse(im, (x, yo - 28), (6, 7), 0, 180, 360, (.02, .013, .01), -1, cv2.LINE_AA)
    # mips stacked: every level resized back to full size keeps sampling simple
    return np.stack([im] + [cv2.GaussianBlur(im, (0, 0), s, borderType=cv2.BORDER_WRAP if 0 else cv2.BORDER_REFLECT) for s in (3, 8)])
_T = {}
def _noise():
    if "n" not in _T:
        rn = np.random.RandomState(1); a = np.zeros((512, 512), np.float32)
        for s, w in ((1, .5), (3, .9), (12, 1.6), (40, 2.6)): n = rn.normal(size=(512, 512)).astype(np.float32); n = cv2.GaussianBlur(np.tile(n, (3, 3)), (0, 0), s)[512:1024, 512:1024]; a += w * n / n.std()
        _T["n"] = a / a.std()
    return _T["n"]

@njit(fastmath=True, cache=True)
def _ln(d, hw, aa): return min(1., max(0., (hw - d) / aa + .5))

@njit(fastmath=True, cache=True)
def _noi(n, u, v):
    u = u % 512; v = v % 512; iu = int(u); iv = int(v); fu = u - iu; fv = v - iv; a = (iu + 1) & 511; b = (iv + 1) & 511; iu &= 511; iv &= 511
    return (n[iv, iu] * (1 - fu) + n[iv, a] * fu) * (1 - fv) + (n[b, iu] * (1 - fu) + n[b, a] * fu) * fv

@njit(fastmath=True, cache=True, parallel=True)
def _bg(O, F, R, U, K, W_, H_, tex, nz, day, sky0, sky1, grass, KEY, blobs, step, t, jump):
    h = H_ // step; w = W_ // step; out = np.zeros((h, w, 3), np.float32); dep = np.zeros((h, w), np.float32)
    fw = np.array([[1., 0, 40.], [-1., 0, 40.], [0, -1., 9.], [0, 1., 114.]])
    for j in prange(h):
        for i in range(w):
            sx = ((i + .5) * step - W_ / 2) / K; sy = (H_ / 2 - (j + .5) * step) / K
            dx = F[0] + R[0] * sx + U[0] * sy; dy = F[1] + R[1] * sx + U[1] * sy; dz = F[2] + R[2] * sx + U[2] * sy; L = math.sqrt(dx * dx + dy * dy + dz * dz); dx /= L; dy /= L; dz /= L
            q = min(1., max(0., dy * 1.6)) ** .7; r = sky0[0] * (1 - q) + sky1[0] * q; g = sky0[1] * (1 - q) + sky1[1] * q; b = sky0[2] * (1 - q) + sky1[2] * q; T = 1e5
            if dy < -1e-4:
                t0 = -O[1] / dy; X = O[0] + dx * t0; Z = O[2] + dz * t0
                if abs(X) < 40.05 and Z > -9.05 and Z < 114:
                    T = t0; aa = max(.004, t0 * step / K); az = aa / max(.02, -dy)
                    st = math.sin(Z * math.pi / 5.25) * 40; st = min(1., max(-1., st)) * min(1., 3. / az); f = 1 + .13 * st
                    n = _noi(nz, X * 9, Z * 9); f *= 1 + .10 * n
                    fd = min(1., 6. / (t0 + .01)); n = _noi(nz, X * 170, Z * 55) * fd * .6 + _noi(nz, X * 60 + 9, Z * 28) * min(1., 14. / t0) * .4; f *= 1 + .30 * n
                    r = grass[0] * f; g = grass[1] * f; b = grass[2] * f
                    ax = abs(X); l = 0.; ax2 = aa * 1.2
                    if ax < 34.06 and Z > -.06: l = max(l, _ln(abs(Z), .06, az)); l = max(l, _ln(abs(ax - 34), .06, ax2)); l = max(l, _ln(abs(Z - 52.5), .06, az))
                    if Z > -.06 and Z < 16.56 and ax < 20.22: l = max(l, _ln(abs(Z - 16.5), .06, az), _ln(abs(ax - 20.16), .06, ax2))
                    if Z > -.06 and Z < 5.56 and ax < 9.22: l = max(l, _ln(abs(Z - 5.5), .06, az), _ln(abs(ax - 9.16), .06, ax2))
                    rr = math.hypot(X, Z - 11); l = max(l, _ln(rr, .12, az))
                    if Z > 16.5: l = max(l, _ln(abs(rr - 9.15), .06, az))
                    l = max(l, _ln(abs(math.hypot(X, Z - 52.5) - 9.15), .06, az))
                    l *= .82 + .08 * n; r += l * (.62 - r); g += l * (.66 - g); b += l * (.62 - b)
                    for k in range(blobs.shape[0]):      # contact shadows
                        e = ((X - blobs[k, 0]) ** 2 + (Z - blobs[k, 1]) ** 2) / (blobs[k, 2] ** 2)
                        if e < 6: m = 1 - blobs[k, 3] * math.exp(-e * 1.4); r *= m; g *= m; b *= m
                    pool = .62 + .38 * math.exp(-((X / 34) ** 2 + ((Z - 14) / 40) ** 2)); r *= pool; g *= pool; b *= pool
            for k in range(4):
                nd = fw[k, 0] * dx + fw[k, 1] * dz; no = fw[k, 0] * O[0] + fw[k, 1] * O[2] - fw[k, 2]
                if nd <= 1e-5: continue
                t1 = -no / nd; Y = O[1] + dy * t1; uu = (O[2] + dz * t1) if k < 2 else (O[0] + dx * t1)
                if t1 < T and t1 > 0 and Y >= 0 and Y < 1.35:
                    T = t1
                    if Y < 1.0 and Y > .06:   # LED boards, plain colours (no logos)
                        s = (uu / 6.5 + t * .12) % 3; c = int(s); fr = s - c; m = .55 if day < .5 else .5
                        a = (.02, .75, .85)[c]; e = (.10, .48, .85)[c]; f = (.50, .06, .90)[c]; p = .5 + .5 * math.cos(fr * 6.283 * 4 + Y * 7); p = .55 + .45 * p; r = a * m * p; g = e * m * p; b = f * m * p
                    else: r = .03; g = .035; b = .045
                de = nd * .62 - dy
                if abs(de) > 1e-6:
                    t2 = (O[1] - 1.35 - .62 * no) / de; s = no + nd * t2
                    if t2 > 0 and t2 < T and s > 0 and s < 26:
                        T = t2; uu = (O[2] + dz * t2) if k < 2 else (O[0] + dx * t2); fp = t2 * step / K * 40; fu = (uu % 28) * 40; se = math.floor(uu / .56); rw = math.floor(s / .82); hq = math.sin(se * 12.9898 + rw * 78.233 + k * 37.7) * 43758.5453; hq -= math.floor(hq); fv = (26 - s) * 40 - 1 + (9. * jump * max(0., math.sin(t * (6.5 + 2 * hq) + hq * 6.28)) if hq > .35 else 1.5 * math.sin(t * 2 + hq * 6.28)); iu = min(1119, int(fu)); iv = min(1039, max(0, int(fv)))
                        lv = min(1.999, max(0., (math.log(max(fp, 1.)) / math.log(2.)) * .75)); l0 = int(lv); fr = lv - l0; l1 = min(2, l0 + 1); sh = (1.15 - .028 * s) * (1. if abs(s - 12.5) > .5 else .3)
                        r = (tex[l0, iv, iu, 0] * (1 - fr) + tex[l1, iv, iu, 0] * fr) * sh; g = (tex[l0, iv, iu, 1] * (1 - fr) + tex[l1, iv, iu, 1] * fr) * sh; b = (tex[l0, iv, iu, 2] * (1 - fr) + tex[l1, iv, iu, 2] * fr) * sh
                        cu = int(uu / 1.12) * 37 + int(s / .82) * 911 + k * 77 + int(t * 9) * 5113; hsh = math.sin(cu * 12.9898) * 43758.5453; hsh -= math.floor(hsh)
                        if hsh > .9985 and day < .5: r += 3; g += 3.2; b += 3.6      # camera flashes
                # roof: underside, fascia and a row of lamps
                if dy > 1e-5:
                    t3 = (21. - O[1]) / dy; s = no + nd * t3
                    if t3 > 0 and t3 < T and s > 10 and s < 32:
                        T = t3; uu = (O[2] + dz * t3) if k < 2 else (O[0] + dx * t3); m = .5 if abs((uu / 7) % 1 - .5) > .46 else 1.; r = .020 * m; g = .024 * m; b = .034 * m
                        if day > .5: r *= 4; g *= 4; b *= 4
                    t4 = -(no - 10) / nd; Y = O[1] + dy * t4
                    if t4 > 0 and t4 < T and Y > 20.4 and Y < 23:
                        T = t4; uu = (O[2] + dz * t4) if k < 2 else (O[0] + dx * t4); r = .035; g = .042; b = .06
                        if day > .5: r = .55; g = .58; b = .62
                        lu = (uu / 2.4) % 1; lb = (uu / 24) % 1
                        if Y > 21.2 and Y < 22.5 and lu > .15 and lu < .85 and lb < .72 and day < .7: r = 4.2; g = 4.5; b = 5.
            hz = 1 - math.exp(-T / (900. if day > .5 else 330.)) if T < 1e4 else 0.; r += hz * (sky0[0] * 1.6 - r); g += hz * (sky0[1] * 1.6 - g); b += hz * (sky0[2] * 1.6 - b)
            out[j, i, 0] = r; out[j, i, 1] = g; out[j, i, 2] = b; dep[j, i] = T
    return out, dep

@njit(fastmath=True, cache=True, parallel=True)
def _gshadow(img, pr, bc, br, O, F, R, U, K, W_, H_, x0, y0, x1, y1, KEY, st):
    """Soft cast shadow of one player on the grass."""
    m = np.ones(((y1 - y0) // 2 + 1, (x1 - x0) // 2 + 1), np.float32)
    for j in prange(m.shape[0]):
        for i in range(m.shape[1]):
            sx = (i * 2 + x0 + 1 - W_ / 2) / K; sy = (H_ / 2 - j * 2 - y0 - 1) / K; dy = F[1] + R[1] * sx + U[1] * sy
            if dy > -1e-3: continue
            t = -O[1] / dy; X = O[0] + (F[0] + R[0] * sx + U[0] * sy) * t; Z = O[2] + (F[2] + R[2] * sx + U[2] * sy) * t
            ox = X - bc[0]; oy = -bc[1]; oz = Z - bc[2]; b = ox * KEY[0] + oy * KEY[1] + oz * KEY[2]; di = b * b - (ox * ox + oy * oy + oz * oz - br * br)
            if di <= 0: continue
            di = math.sqrt(di); s = max(.01, -b - di); e = -b + di; sh = 1.
            for _ in range(22):
                q, _m = _sdf(pr, X + KEY[0] * s, KEY[1] * s, Z + KEY[2] * s); sh = min(sh, .5 + 8 * q / (s + .15))
                if sh < .02: sh = 0.; break
                s += max(.015, q)
                if s > e: break
            sh = max(0., min(1., sh)); m[j, i] = 1 - st * (1 - sh * sh * (3 - 2 * sh))
    return m

# ------------------------------------------------------------------ ball
_g = (1 + 5 ** .5) / 2
_I = np.array([(0, a, b * _g) for a in (1, -1) for b in (1, -1)] + [(a, b * _g, 0) for a in (1, -1) for b in (1, -1)] + [(b * _g, 0, a) for a in (1, -1) for b in (1, -1)]); _I = _I / np.linalg.norm(_I[0])
_Dv = np.array([(a, b, c) for a in (1, -1) for b in (1, -1) for c in (1, -1)] + [(0, a / _g, b * _g) for a in (1, -1) for b in (1, -1)] + [(a / _g, b * _g, 0) for a in (1, -1) for b in (1, -1)] + [(b * _g, 0, a / _g) for a in (1, -1) for b in (1, -1)]); _Dv = _Dv / 3 ** .5
def _ball(lin, cam, c, r, spin, KEY, RIM, kc, amb, blur=0.):
    (p,), z = cam.proj(c); z = z[0]; R = cam.k * r / z
    if z < .1 or R < .6: return
    x0, y0 = int(p[0] - R - 2), int(p[1] - R - 2); n = int(2 * R + 5); yy, xx = np.mgrid[0:n, 0:n]; u = (xx + x0 + .5 - p[0]) / R; v = -(yy + y0 + .5 - p[1]) / R; q = u * u + v * v; al = np.clip((1 - np.sqrt(q)) * R + .5, 0, 1); w = np.sqrt(np.clip(1 - q, 0, 1))
    N = u[..., None] * cam.r + v[..., None] * cam.u - w[..., None] * cam.f; M = N @ (rx(spin[0]) @ ry(spin[1]) @ rz(spin[2])); a = (M @ _I.T).max(-1); hx = np.sort(M @ _Dv.T, -1); aa = max(.012, 1.2 / R)
    a = a * .974   # weight -> truncated icosahedron
    pent = np.clip((a - hx[..., -1]) / aa + .5, 0, 1); seam = np.clip(1.2 - np.minimum(np.abs(a - hx[..., -1]), np.abs(hx[..., -1] - hx[..., -2]) + (pent > .5)) / .018, 0, 1) * min(1, R / 25)
    base = (.86 * (1 - pent) + .018 * pent) * (1 - .6 * seam * (1 - pent)); kd = np.clip((N @ KEY + .1) / 1.1, 0, 1); up = .5 + .5 * N[..., 1]; fr = (1 - w) ** 3; h_ = nrm(KEY - cam.f); sp = np.clip(N @ h_, 0, 1) ** 40 * .35
    col = base[..., None] * (kd[..., None] * kc + (amb * (.3 + .7 * up[..., None]) + (1 - up[..., None]) * np.array([.05, .16, .05]) * .8)) + (sp + fr * np.clip(N @ RIM, 0, 1) * .8)[..., None]
    lay = np.dstack([col * al[..., None], al]).astype(np.float32); _over(lin, lay, x0, y0)
def _over(lin, lay, x0, y0):
    """Premultiplied RGBA layer over the linear frame, clipped."""
    h, w = lay.shape[:2]; a, b, c, d = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if a >= c or b >= d: return
    L = lay[b - y0:d - y0, a - x0:c - x0]; lin[b:d, a:c] = lin[b:d, a:c] * (1 - L[..., 3:]) + L[..., :3]

# ------------------------------------------------------------------ goal with a moving net
def _goal(lin, cam, hit=None, bulge=0., blur=0., front=False):
    """hit = (x, y) where the ball meets the back net, bulge = metres."""
    k = 8; msk = np.zeros((H, W), np.uint8); st = .24
    def nets(A, B, C, D_, nu, nv):
        A, B, C, D_ = (V(*q) for q in (A, B, C, D_)); u = np.linspace(0, 1, nu)[None, :, None]; v = np.linspace(0, 1, nv)[:, None, None]; return (A * (1 - u) + B * u) * (1 - v) + (D_ * (1 - u) + C * u) * v
    g = 3.66; back = nets((-g, 2.44, -.9), (g, 2.44, -.9), (g, 0, -2.0), (-g, 0, -2.0), 45, 17)
    if hit is not None and bulge: e = np.exp(-((back[..., 0] - hit[0]) ** 2 + (back[..., 1] - hit[1]) ** 2) / .55); back[..., 2] -= bulge * e
    grids = [back, nets((-g, 2.44, 0), (g, 2.44, 0), (g, 2.44, -.9), (-g, 2.44, -.9), 45, 6)] + [nets((s * g, 2.44, 0), (s * g, 2.44, -.9), (s * g, 0, -2.), (s * g, 0, 0), 10, 17) for s in (-1, 1)]
    for G in grids:
        for L in list(G) + list(G.transpose(1, 0, 2)):
            z = (L - cam.o) @ cam.f
            if (z < .12).any(): L = L[z > .12]
            if len(L) < 2: continue
            p, z = cam.proj(L); th = max(1, int(round(cam.k * .013 / np.median(z))))
            cv2.polylines(msk, [np.int32(np.clip(p, -4000, 6000) * k)], False, 255, th, cv2.LINE_AA, 3)
    a = msk.astype(np.float32)[..., None] / 255
    if blur: a = cv2.GaussianBlur(a, (0, 0), blur)[..., None]
    lin[:] = lin * (1 - a * .62) + a * .62 * np.array([.72, .76, .80], np.float32)
def _posts(lin, cam, blur=0.):
    g = 3.66
    for A, B in (((-g, 0, 0), (-g, 2.5, 0)), ((g, 0, 0), (g, 2.5, 0)), ((-g - .06, 2.44, 0), (g + .06, 2.44, 0))):
        n = 24; q = np.linspace(0, 1, n)[:, None]; L = V(*A) * (1 - q) + V(*B) * q; z = (L - cam.o) @ cam.f; L = L[z > .15]
        if len(L) < 2: continue
        p, z = cam.proj(L); r = cam.k * .06 / z; d = p[-1] - p[0]; nn = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-6)
        if nn[1] > 0 or (abs(nn[1]) < .3 and nn[0] > 0): nn = -nn        # shade from the upper left
        for f0, f1, c in ((-1, 1, .30), (-.75, 1, .55), (-.35, 1, .82), (.15, .75, 1.05)):
            poly = np.vstack([p + nn * r[:, None] * f1, (p + nn * r[:, None] * f0)[::-1]]); m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.int32(np.clip(poly, -4000, 6000) * 8)], 255, cv2.LINE_AA, 3)
            x, y, w, h = cv2.boundingRect(np.int32(np.clip(poly, -10, 2000))); x, y = max(0, x - 2), max(0, y - 2); a = m[y:y + h + 5, x:x + w + 5, None].astype(np.float32) / 255; s = lin[y:y + h + 5, x:x + w + 5]; s[:] = s * (1 - a) + a * c * np.array([.95, 1., 1.05], np.float32)

# ------------------------------------------------------------------ the shot
LOOKS = {  # sky low, sky high, grass, ambient, key colour, rim colour, day
    "night": ((.012, .020, .045), (.003, .005, .014), (.030, .135, .022), (.20, .25, .36), (1.35, 1.24, 1.05), (.75, .95, 1.35), 0.),
    "sunset": ((.62, .27, .15), (.06, .07, .20), (.035, .150, .022), (.27, .25, .36), (1.75, 1.12, .62), (1.5, .75, .35), .6),
    "day": ((.42, .62, .85), (.09, .26, .66), (.060, .215, .025), (.40, .46, .55), (1.65, 1.52, 1.28), (.55, .62, .75), 1.),
}
SKY = {"sunset": dict(tint=(1.25, .80, .62), k=.75), "day": dict(tint=(.92, .98, 1.08), k=1.0)}
FACES = dict(smile=0, wow=1, joy=2, focus=3, sad=4)
CROWD = ((220, 60, 50), (240, 240, 245), (40, 90, 200), (235, 190, 60), (30, 35, 50), (90, 95, 110))
def _num(s):
    im = Image.new("L", (160, 160), 0); d = ImageDraw.Draw(im); d.text((80, 80), s, font=ImageFont.truetype(FB, 128 if len(s) < 3 else 90), fill=255, anchor="mm"); return np.array(im, np.float32) / 255
def render(cam, players=(), ball=None, spin=(0, 0, 0), look="night", goal=True, hit=None, bulge=0., net_blur=0., crowd=CROWD, t=0., key_side=-1, ball_trail=(), extra=None, jump=.6, sun=.4):
    """extra(img_rgb_float_linear, cam) is called after the players, for props (cards, trophy...)."""
    s0, s1, gr, amb, kc, rc, day = (np.array(q, np.float64) if isinstance(q, tuple) else q for q in LOOKS[look])
    if crowd not in _T: _T[crowd] = _crowd_tex(crowd)
    fl = nrm(cam.f * V(1, 0, 1)); KEY = nrm(cam.r * .62 * key_side + V(0, 1.0, 0) - fl * .70); RIM = nrm(-cam.r * .75 * key_side + V(0, .55, 0) + fl * .85)
    bl = [(p.prims[p.prims[:, 1] == BOOT][q, 3], p.prims[p.prims[:, 1] == BOOT][q, 5], .20 * p.scale, .75 * max(0., 1 - 2.2 * (p.prims[p.prims[:, 1] == BOOT][q, 4] - .05))) for p in players for q in (0, 2)]
    if ball is not None: bl.append((ball[0], ball[2], .13, .8 * max(0, 1 - ball[1] / 1.2)))
    lin, dep = _bg(cam.o, cam.f, cam.r, cam.u, cam.k, W, H, _T[crowd], _noise(), day, s0, s1, gr, KEY, np.array(bl or [(0, 0, 1, 0)], np.float64), 1, t, float(jump))
    if day > .4:      # real sky behind the stands: scattering + volumetric clouds
        sky = dep > 9e4
        if sky.any(): bg = atmosphere.background(cam, W, H, t, turn=sun, **SKY[look]); lin = np.where(sky[..., None], bg, lin)
    if cam.blur:
        foc = min([(p.bc - cam.o) @ cam.f for p in players] or [10.]); m = np.clip((dep - foc * 1.5) / (foc * 2.5 + 4), 0, 1)[..., None]
        sm = cv2.resize(lin, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); sm = cv2.resize(cv2.GaussianBlur(np.minimum(sm, 5), (0, 0), cam.blur / 2), (W, H)); lin = lin * (1 - m) + sm * m
    lin = lin.astype(np.float32); boxes = []
    for p in players:
        z = (p.bc - cam.o) @ cam.f
        if z < .15: continue
        if cam.o[1] > .1:    # cast shadow: project the shadow footprint
            q = [p.bc + V(a, 0, b) * p.br - KEY * h_ for a in (-1, 1) for b in (-1, 1) for h_ in (p.bc[1] / KEY[1], (p.bc[1] + .9) / KEY[1])]; q = np.array(q); q[:, 1] = 0; uv, zz = cam.proj(q)
            if (zz > .3).all(): x0, y0 = np.maximum(uv.min(0), 0).astype(int); x1, y1 = np.minimum(uv.max(0) + 1, (W, H)).astype(int)
            else: x0, y0, x1, y1 = 0, 0, W, H
            y0 = max(y0, 0)
            if x1 - x0 > 3 and y1 - y0 > 3:
                m = _gshadow(lin, p.prims, p.bc, p.br, cam.o, cam.f, cam.r, cam.u, cam.k, W, H, x0, y0, x1, y1, KEY, .66); m = cv2.resize(m, None, fx=2, fy=2, interpolation=cv2.INTER_LINEAR)[:y1 - y0, :x1 - x0]
                m = np.where(dep[y0:y1, x0:x1] > 1e4, 1, m); m = np.where((dep[y0:y1, x0:x1] < 1e4), m, 1); lin[y0:y1, x0:x1] *= m[..., None]
        uv, zz = cam.proj(np.concatenate([p.prims[:, 3:6], p.prims[np.isin(p.prims[:, 0], (0, 2))][:, 6:9]])); pad = .26 * p.scale * cam.k / np.maximum(zz, .3); lo = (uv - pad[:, None]).min(0); hi = (uv + pad[:, None]).max(0)
        x0, y0 = np.clip(lo, 0, (W, H)).astype(int); x1, y1 = np.clip(hi + 1, 0, (W, H)).astype(int)
        if x1 > x0 and y1 > y0: boxes.append((z, p, x0, y0, x1, y1))
    items = [(b[0], "p", b) for b in boxes]
    if ball is not None: items.append(((V(*ball) - cam.o) @ cam.f, "b", None))
    behind = cam.o[2] < -.5      # camera behind the net: goal drawn last
    if goal and not behind: items += [(((V(0, 1, -1.)) - cam.o) @ cam.f, "g", None), (((V(0, 1, 0.)) - cam.o) @ cam.f, "f", None)]
    for z, kind, b in sorted(items, key=lambda q: -q[0]):
        if kind == "b":
            for a, q in ball_trail: pass
            _ball(lin, cam, V(*ball), .115, spin, KEY, RIM, kc, amb)
        elif kind == "g": _goal(lin, cam, hit, bulge)
        elif kind == "f": _posts(lin, cam)
        else:
            _, p, x0, y0, x1, y1 = b
            lay = _trace(p.prims, p.cols, p.bc, p.br, cam.o, cam.f, cam.r, cam.u, cam.k, x0, y0, x1, y1, W, H, KEY, RIM, amb, kc, rc, FACES[p.face], p.blink, np.array(p.gaze, np.float64), p.beard, p.head, p.Rn, p.tc, p.Rt, _num(p.num), p.scale)
            lay[..., :3] *= lay[..., 3:]; _over(lin, lay, x0, y0)
    if goal and behind: _posts(lin, cam); _goal(lin, cam, hit, bulge, blur=net_blur)
    if extra: extra(lin, cam)
    # bloom, filmic curve, vignette
    s = cv2.resize(lin, (W // 8, H // 8), interpolation=cv2.INTER_AREA); s = np.clip(s - .9, 0, 4); lin += cv2.resize(cv2.GaussianBlur(s, (0, 0), 5) * .55 + cv2.GaussianBlur(s, (0, 0), 22) * .5, (W, H))
    if "v" not in _T: yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); _T["v"] = np.clip(1.06 - .42 * (((xx / W - .5) * 1.5) ** 2 + ((yy / H - .47) * 1.25) ** 2), .4, 1)[..., None]
    x = np.maximum(lin * _T["v"] * 1.25, 0); x = x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14)
    return Image.fromarray((cv2.pow(np.clip(x, 0, 1).astype(np.float32), 1 / 2.2) * 255 + .5).astype(np.uint8))
