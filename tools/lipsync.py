"""Lip-sync for the photo character (character/professor.jpg): drops the jaw and opens the mouth
according to an openness value 0..1 (from narration volume).

talk(img_np, a, t) -> numpy RGB array of the full photo with the mouth opened by `a`.
Coordinates are for character/professor.jpg (2142x2016).
"""
import math
import numpy as np

LIP_Y = 872          # line between the lips
MX, MW = 788, 128    # mouth center x, half width (corner to center)
JAW_END = 1125       # below this, nothing moves
X0, X1 = 520, 1060    # horizontal area that moves
MAX_DROP = 34        # pixels at full openness

def _smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)

_cache = {}
def _grids(h, w):
    if (h, w) not in _cache:
        ys, xs = np.mgrid[0:h, 0:w].astype(np.float32); _cache[(h, w)] = (ys, xs)
    return _cache[(h, w)]

def talk(img, a, t=0.0):
    a = float(max(0.0, min(1.0, a)))
    if a < 0.04: return img
    out = img.copy()
    y0, y1 = LIP_Y - 30, JAW_END
    reg = img[y0:y1, X0:X1].astype(np.float32)
    h, w = reg.shape[:2]
    ys, xs = _grids(h, w)
    gx = xs + X0; gy = ys + y0
    D = MAX_DROP * a
    # horizontal weight: full under the mouth, fading to 0 toward cheeks
    wx = 1 - _smooth(MW * 0.55, MW * 1.9, np.abs(gx - MX))
    # vertical: 0 above lip line, full D through the chin, fading to 0 at JAW_END
    wy = _smooth(LIP_Y - 2, LIP_Y + 4, gy) * (1 - _smooth(JAW_END - 70, JAW_END, gy))
    disp = D * wx * wy
    sy = np.clip(gy - disp, 0, img.shape[0] - 1); sx = gx
    # bilinear sample
    y_f = np.floor(sy).astype(int); fy = (sy - y_f)[..., None]
    y_c = np.clip(y_f + 1, 0, img.shape[0] - 1)
    xi = sx.astype(int)
    warped = img[y_f, xi].astype(np.float32) * (1 - fy) + img[y_c, xi].astype(np.float32) * fy
    # mouth interior: pixels whose source lies above the lip line but that are below it now
    open_h = D * np.sqrt(np.clip(1 - ((gx - MX) / MW) ** 2, 0, 1)) ** 1.3  # elliptical lens, closed at the corners
    inside = (gy >= LIP_Y) & (gy < LIP_Y + open_h) & (np.abs(gx - MX) < MW)
    depth = np.clip((gy - LIP_Y) / np.maximum(open_h, 1), 0, 1)
    interior = np.zeros_like(warped)
    cw = 1 - 0.5 * _smooth(0, MW, np.abs(gx - MX))
    interior[..., 0] = (28 + 70 * depth ** 2) * (0.7 + 0.3 * cw); interior[..., 1] = 10 + 22 * depth ** 2; interior[..., 2] = 12 + 22 * depth ** 2
    # upper teeth just under the lip line, a lower tongue hint
    th = np.minimum(3 + 4 * a, open_h * 0.3)
    teeth = (gy - LIP_Y < th) & inside & (np.abs(gx - MX) < MW * 0.5)
    tshade = (1 - 0.35 * np.clip((gy - LIP_Y) / np.maximum(th, 1), 0, 1)) * (1 - 0.4 * _smooth(MW * 0.2, MW * 0.55, np.abs(gx - MX)))
    tcol = np.stack([196 * tshade, 186 * tshade, 170 * tshade], -1)
    pass  # teeth hidden by the moustache (a hard teeth strip looked fake)
    tongue = (depth > 0.62) & inside & (np.abs(gx - MX) < MW * 0.45)
    pass
    m = inside.astype(np.float32)
    # soften edges of the opening
    k = np.ones(7, np.float32) / 7
    m = np.apply_along_axis(lambda r: np.convolve(r, k, mode="same"), 1, m)
    m = np.apply_along_axis(lambda c: np.convolve(c, k, mode="same"), 0, m)
    m = m[..., None]
    res = warped * (1 - m) + interior * m
    # slight shadow under the upper lip / moustache when open
    sh = (np.abs(gy - LIP_Y) < 4) & (np.abs(gx - MX) < MW * 0.9)
    res[sh] *= (1 - 0.35 * a)
    out[y0:y1, X0:X1] = np.clip(res, 0, 255).astype(np.uint8)
    return out

if __name__ == "__main__":
    from PIL import Image
    img = np.array(Image.open("character/professor.jpg").convert("RGB"))
    tiles = [Image.fromarray(talk(img, a)).crop((560, 700, 1020, 1160)) for a in (0, 0.4, 0.75, 1.0)]
    s = Image.new("RGB", (460 * 4, 460))
    for i, tl in enumerate(tiles): s.paste(tl, (460 * i, 0))
    s.save("/tmp/lips.jpg", quality=92)
