"""Sky for football3d: Rayleigh/Mie atmospheric scattering + ray-marched volumetric clouds. CPU (numba), no assets."""
import math
import numpy as np, cv2
from numba import njit, prange
CZ0, CZ1 = 300.0, 560.0                                    # cloud layer
SUN = np.array([-0.55, 0.80, 0.27]); SUN /= np.linalg.norm(SUN)
SX, SY, SZ = map(float, SUN)
BR = (5.8e-6, 13.5e-6, 33.1e-6); BM = 14e-6                # Rayleigh / Mie per metre (slightly hazy city air)
FM = dict(fastmath=True, cache=True, error_model="numpy")


@njit(inline="always", **FM)
def h1(a, b, c=0):
    n = (int(a) * 374761393 + int(b) * 668265263 + int(c) * 1274126177) & 0x7fffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0x7fffffff
    return ((n ^ (n >> 16)) & 0xffffff) / 16777216.0


# ------------------------------------------------------------------ atmosphere
@njit(**FM)
def _sky_one(mu, cosg):
    """single scattering, spherical planet; mu = sin(view elevation), cosg = cos(angle to sun)"""
    R, T = 6.36e6, 6.42e6; y0 = R + 200.0; mu = max(mu, 0.004)
    L = -y0 * mu + math.sqrt(y0 * y0 * mu * mu + T * T - y0 * y0)
    n = 24; ds = L / n; odr = odm = 0.0; r = g = b = 0.0; mr = mg = mb = 0.0
    for i in range(n):
        s = (i + .5) * ds; hh = math.sqrt(y0 * y0 + s * s + 2 * y0 * s * mu) - R
        dr = math.exp(-hh / 8000.) * ds; dm = math.exp(-hh / 1200.) * ds; odr += dr; odm += dm
        yy = R + hh; Ls = -yy * SZ + math.sqrt(yy * yy * SZ * SZ + T * T - yy * yy); lr = lm = 0.0
        for j in range(6):
            q = (j + .5) * Ls / 6; h2 = math.sqrt(yy * yy + q * q + 2 * yy * q * SZ) - R
            lr += math.exp(-h2 / 8000.) * Ls / 6; lm += math.exp(-h2 / 1200.) * Ls / 6
        tm = BM * 1.1 * .45 * (odm + lm)
        a, c, d = math.exp(-BR[0] * (odr + lr) - tm), math.exp(-BR[1] * (odr + lr) - tm), math.exp(-BR[2] * (odr + lr) - tm)
        r += a * dr; g += c * dr; b += d * dr; mr += a * dm; mg += c * dm; mb += d * dm
    pr = .0597 * (1 + cosg * cosg); G = .76
    pm = .1194 * ((1 - G * G) * (1 + cosg * cosg)) / ((2 + G * G) * (1 + G * G - 2 * G * cosg) ** 1.5)
    k = 22.0; q = BM * .45 * pm
    return k * (r * BR[0] * pr + mr * q), k * (g * BR[1] * pr + mg * q), k * (b * BR[2] * pr + mb * q)


@njit(parallel=True, **FM)
def sky_lut(ne=96, na=192):
    o = np.zeros((ne, na, 3), np.float32)
    for i in prange(ne):
        mu = (i / (ne - 1)) ** 2
        for j in range(na):
            r, g, b = _sky_one(mu, -1 + 2 * (1 - (1 - j / (na - 1)) ** 2)); k = math.exp(-mu * 7)      # ozone removes the green cast near the horizon
            o[i, j, 0] = r * (1 + .04 * k); o[i, j, 1] = g * (1 - .13 * k - .03); o[i, j, 2] = b * (1 + .16 * k)
    return o


@njit(**FM)
def sky(L, dx, dy, dz):
    c = dx * SX + dy * SY + dz * SZ
    u = math.sqrt(max(0., dz)) * (L.shape[0] - 1.001); v = (1 - math.sqrt(max(0., min(1., (1 - c) / 2)))) * (L.shape[1] - 1.001)
    i = int(u); j = int(v); a = u - i; b = v - j
    r = (1 - a) * (1 - b); s = (1 - a) * b; t = a * (1 - b); w = a * b
    return (r * L[i, j, 0] + s * L[i, j + 1, 0] + t * L[i + 1, j, 0] + w * L[i + 1, j + 1, 0],
            r * L[i, j, 1] + s * L[i, j + 1, 1] + t * L[i + 1, j, 1] + w * L[i + 1, j + 1, 1],
            r * L[i, j, 2] + s * L[i, j + 1, 2] + t * L[i + 1, j, 2] + w * L[i + 1, j + 1, 2])


@njit(**FM)
def aerial(L, r, g, b, d, dx, dy, dz):
    """aerial perspective: distance removes blue first, and adds in-scattered light from the sky model"""
    s = 11.0 * d * .55; sr, sg, sb = sky(L, dx, dy, .02)
    a, c, e = math.exp(-(BR[0] + BM * .5) * s), math.exp(-(BR[1] + BM * .5) * s), math.exp(-(BR[2] + BM * .5) * s)
    return r * a + sr * (1 - a) * .8, g * c + sg * (1 - c) * .8, b * e + sb * (1 - e) * .8


# ------------------------------------------------------------------ clouds
@njit(parallel=True, **FM)
def _worley(n, c, pts):
    o = np.zeros((n, n, n), np.float32)
    for z in prange(n):
        for y in range(n):
            for x in range(n):
                fx, fy, fz = x * c / n, y * c / n, z * c / n; m = 9.
                for i in range(-1, 2):
                    for j in range(-1, 2):
                        for k in range(-1, 2):
                            a, b, e = int(fx) + i, int(fy) + j, int(fz) + k; p = pts[e % c, b % c, a % c]
                            m = min(m, (a + p[0] - fx) ** 2 + (b + p[1] - fy) ** 2 + (e + p[2] - fz) ** 2)
                o[z, y, x] = 1 - min(1., math.sqrt(m))
    return o


def cloud_noise(n=80, seed=3):
    r = np.random.default_rng(seed)
    w = sum(a * _worley(n, c, r.random((c, c, c, 3)).astype(np.float32)) for a, c in ((.6, 4), (.27, 8), (.13, 16)))
    k = np.fft.fftfreq(n) * n; kk = np.sqrt(k[:, None, None] ** 2 + k[None, :, None] ** 2 + k[None, None] ** 2)
    g = np.fft.ifftn(np.fft.fftn(r.standard_normal((n,) * 3)) * np.where((kk > 0) & (kk < 14), 1 / np.maximum(kk, 1) ** 1.9, 0)).real
    g = np.clip(.5 + g / g.std() * .19, 0, 1); base = np.clip(.55 * g + .6 * w - .05, 0, 1)
    return base.astype(np.float32), w.astype(np.float32)


@njit(**FM)
def tri(V, x, y, z):
    n = V.shape[0]; x = (x % 1.) * n; y = (y % 1.) * n; z = (z % 1.) * n
    i, j, k = int(x), int(y), int(z); a, b, c = x - i, y - j, z - k; i %= n; j %= n; k %= n; I = (i + 1) % n; J = (j + 1) % n; K = (k + 1) % n
    return ((V[k, j, i] * (1 - a) + V[k, j, I] * a) * (1 - b) + (V[k, J, i] * (1 - a) + V[k, J, I] * a) * b) * (1 - c) + \
           ((V[K, j, i] * (1 - a) + V[K, j, I] * a) * (1 - b) + (V[K, J, i] * (1 - a) + V[K, J, I] * a) * b) * c


@njit(**FM)
def cdens(B, D, x, y, z, tm, detail):
    h = (z - CZ0) / (CZ1 - CZ0)
    if h <= 0 or h >= 1: return 0.
    g = min(1., h / .18) * min(1., (1 - h) / .55)
    d = tri(B, (x + 9 * tm) / 1150., y / 1150., z / 900.) * (.35 + .65 * g) - .43
    if d <= 0: return 0.
    if detail: d -= .16 * (1 - tri(D, (x + 14 * tm) / 210., y / 210., z / 210.)) * (1 - min(1., d * 3))
    return max(0., min(1., d * 5.5)) * min(1., g * 2)


@njit(parallel=True, **FM)
def clouds(B, D, L, C, M, th, w, hh, depth, tm, fr):
    """front-to-back march; Beer-powder self shadowing, two-lobe phase. rgb = in-scatter, a = transmittance"""
    o = np.zeros((hh, w, 4), np.float32); asp = w / hh; SIG = .05
    for v in prange(hh):
        for u in range(w):
            a = (2 * (u + .5) / w - 1) * th * asp; b = (1 - 2 * (v + .5) / hh) * th; q = 1 / math.sqrt(1 + a * a + b * b)
            dx, dy, dz = ((M[0, 0] * a + M[1, 0] * b + M[2, 0]) * q, (M[0, 1] * a + M[1, 1] * b + M[2, 1]) * q, (M[0, 2] * a + M[1, 2] * b + M[2, 2]) * q)
            o[v, u, 3] = 1.
            if abs(dz) < 1e-5: dz = 1e-5
            t0 = (CZ0 - C[2]) / dz; t1 = (CZ1 - C[2]) / dz
            if t0 > t1: t0, t1 = t1, t0
            t0 = max(0., t0); t1 = min(t1, depth[v, u], t0 + 5200., 9000.)
            if t1 <= t0: continue
            cg = dx * SX + dy * SY + dz * SZ
            ph = .72 * (1 - .36) / (1 + .36 - 1.2 * cg) ** 1.5 + .28 * (1 - .09) / (1 + .09 + .6 * cg) ** 1.5
            sr, sg, sb = sky(L, dx, dy, .03); T = 1.; r = g = bl = 0.
            t = t0 + (h1(u, v, fr) * .9 + .05) * (9 + t0 * .014); n = 0
            while t < t1 and T > .02 and n < 110:
                st = 9 + t * .014; x, y, z = C[0] + dx * t, C[1] + dy * t, C[2] + dz * t
                d = cdens(B, D, x, y, z, tm, t < 2600); n += 1
                if d <= .001: t += st * 1.5; continue
                od = 0.; s = 14.
                for k in range(5):
                    od += cdens(B, D, x + SX * s, y + SY * s, z + SZ * s, tm, False) * s * .9; s *= 1.75
                od *= SIG; li = (math.exp(-od) + .35 * math.exp(-od * .25)) * (1 - .6 * math.exp(-2 * (od + d * .8)))
                hz = (z - CZ0) / (CZ1 - CZ0); am = .30 + .45 * hz; e = math.exp(-d * SIG * st)
                f = math.exp(-t / 5200.); w0 = T * (1 - e); k1 = li * ph * 2.1
                r += w0 * (f * (k1 * 1.32 + am * .70) + (1 - f) * sr); g += w0 * (f * (k1 * 1.0 + am * .80) + (1 - f) * sg); bl += w0 * (f * (k1 * .70 + am * 1.02) + (1 - f) * sb)
                T *= e; t += st
            o[v, u, 0] = r; o[v, u, 1] = g; o[v, u, 2] = bl; o[v, u, 3] = T
    return o



_C = {}
@njit(parallel=True, **FM)
def _skyimg(L, M, th, w, h):
    o = np.zeros((h, w, 3), np.float32); asp = w / h
    for v in prange(h):
        for u in range(w):
            a = (2 * (u + .5) / w - 1) * th * asp; b = (1 - 2 * (v + .5) / h) * th; q = 1 / math.sqrt(1 + a * a + b * b)
            dx, dy, dz = (M[0, 0] * a + M[1, 0] * b + M[2, 0]) * q, (M[0, 1] * a + M[1, 1] * b + M[2, 1]) * q, (M[0, 2] * a + M[1, 2] * b + M[2, 2]) * q
            r, g, bl = sky(L, dx, dy, max(0., dz)); c = dx * SX + dy * SY + dz * SZ
            if c > .9995: k = min(1., (c - .9995) / .0002) * 9; r += k; g += k * .8; bl += k * .5
            o[v, u, 0] = r; o[v, u, 1] = g; o[v, u, 2] = bl
    return o


def background(cam, w, h, t, turn=0.0, tint=(1, 1, 1), k=1.0):
    """linear RGB sky for a football3d camera (its y-up world becomes z-up here; turn rotates the sun round the stadium)"""
    if not _C: _C["L"] = sky_lut(); _C["n"] = cloud_noise()
    c, s = math.cos(turn), math.sin(turn); f = lambda v: np.array([v[0] * c - v[2] * s, v[0] * s + v[2] * c, v[1]])
    M = np.stack([f(cam.r), f(cam.u), f(cam.f)]); th = h / 2 / cam.k * (1920 / h); q = 4
    C = np.array([600., 200., 20.]); sw, sh = w // q, h // q
    L = _C["L"]; a = _skyimg(L, M, th, sw, sh); b = clouds(*_C["n"], L, C, M, th, sw, sh, np.full((sh, sw), 1e9, np.float32), t * 1.6, 0); b = cv2.GaussianBlur(b, (0, 0), 1.0)
    return cv2.resize((a * np.clip(b[..., 3:], 0, 1) + np.maximum(b[..., :3], 0)) * np.array(tint, np.float32) * k, (w, h), interpolation=cv2.INTER_CUBIC)
