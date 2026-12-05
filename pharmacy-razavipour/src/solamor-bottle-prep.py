"""solamor-bottle-prep.py (4 Dec 2026): cut out each shampoo bottle from the web photos and unwrap its label
onto an angle-uniform texture so the bottle can spin in code.
The label wraps the whole visible front (edge to edge), so the texture is: photo front (about +-75 deg) + blank
label paper for the unseen back. Background right of the bottle is pure white, the box sits on its left.
Out: build/solamor/bottles/<type>-cut.png, <type>-label.png (360 deg, angle-uniform), geo.json, debug-sheet.jpg
"""
import json, numpy as np
from pathlib import Path
from PIL import Image, ImageFilter
from scipy.ndimage import median_filter

HERE = Path(__file__).parent; SRC = HERE.parent / "assets/photos/solamor/web-drdanyali"; OUT = HERE.parent / "build/solamor/bottles"
OUT.mkdir(parents=True, exist_ok=True)
FRONT = np.radians(76)          # use the photo up to +-76 deg, beyond that it is too compressed
geo = {}
for t in ["oily", "all", "dry", "colored"]:
    im = np.asarray(Image.open(SRC / f"{t}-box-bottle.png").convert("RGB")).astype(np.float32)
    L = im.mean(2)
    dark = L < 150
    ext = {}
    for y in range(40, 1000):
        xs = np.where(dark[y, 480:830])[0]
        if len(xs) > 3: ext[y] = (xs.min() + 480, xs.max() + 480)
    ys = sorted(ext); top, bot = ys[0], ys[-1]
    xcg = int(np.median([(a + b) // 2 for a, b in ext.values()]))
    bright = [y for y in range(top, bot) if (L[y, xcg - 70:xcg + 70] > 185).mean() > .4]
    runs, cur = [], [bright[0]]
    for y in bright[1:]:
        if y == cur[-1] + 1: cur.append(y)
        else: runs.append(cur); cur = [y]
    runs.append(cur); lab = max(runs, key=len)
    mid = lab[len(lab) // 4: -len(lab) // 4]
    # right edge: where the pure white background starts; left edge: the dark rim line against the box
    brs = [int(np.argmax(L[y, xcg:] >= 250)) + xcg - 1 for y in mid]
    bls = [int(np.argmin(L[y, xcg - 150:xcg - 60])) + xcg - 150 for y in mid]
    bl, br = int(np.median(bls)), int(np.median(brs))
    xc = (bl + br) / 2; R = (br - bl) / 2
    # label rows that are paper at every inner column (label edges are slightly curved)
    # label edges are straight: rows that are not solid dark plastic across the body (text rows stay below .65)
    frac = np.array([(L[y, bl + 15:br - 15] < 130).mean() for y in range(1000)])
    yy = [y for y in range(top, bot) if frac[y] < .65]
    runs, cur = [], [yy[0]]
    for y in yy[1:]:
        if y == cur[-1] + 1: cur.append(y)
        else: runs.append(cur); cur = [y]
    runs.append(cur); run = max(runs, key=len)
    tops, bots = [run[0]], [run[-1]]
    lt, lb = run[0] + 3, run[-1] - 3
    # silhouette per row
    xl = np.full(1000, np.nan); xr = np.full(1000, np.nan)
    for y in range(top, bot + 1):
        if min(tops) - 3 <= y <= max(bots) + 3: xl[y], xr[y] = bl, br
        elif y in ext:
            r = np.where(L[y, xcg:br + 4] < 245)[0]
            xl[y] = max(bl - 1, ext[y][0]); xr[y] = min(br + 1, (r.max() + xcg) if len(r) else ext[y][1])
    rows = np.arange(top, bot + 1); good = ~np.isnan(xl[rows])
    xl[rows] = np.interp(rows, rows[good], xl[rows][good]); xr[rows] = np.interp(rows, rows[good], xr[rows][good])
    xl[rows] = median_filter(xl[rows], 9); xr[rows] = median_filter(xr[rows], 9)
    M = np.zeros((1000, 1000), np.uint8)
    for y in rows: M[y, int(round(xl[y])):int(round(xr[y])) + 1] = 255
    Mi = np.asarray(Image.fromarray(M).filter(ImageFilter.GaussianBlur(.9)))
    pad = 6; cx0, cy0, cx1, cy1 = int(np.nanmin(xl[rows])) - pad, top - pad, int(np.nanmax(xr[rows])) + pad, bot + pad
    Image.fromarray(np.dstack([im.astype(np.uint8), Mi])[cy0:cy1, cx0:cx1]).save(OUT / f"{t}-cut.png")
    # paper brightness per body column (lighting), smooth polynomial over the front
    cols = np.arange(bl + 2, br - 1)
    light = np.percentile(L[lt:lb + 1, bl + 2:br - 1], 85, axis=0)
    s = (cols - xc) / R
    coef = np.polyfit(s, light, 4)
    sb = (np.arange(bl, br + 1) - xc) / R
    lightb = np.clip(np.polyval(coef, np.clip(sb, s.min(), s.max())), 40, 255)
    # 360 deg texture, angle-uniform, front from the photo, back = paper
    TW = int(round(2 * np.pi * R)); LH = lb - lt + 1
    paper = np.median(im[lt:lb + 1, int(xc - 10):int(xc + 10)].reshape(-1, 3), axis=0)
    # paper colour = the most common bright value in the label
    pix = im[lt:lb + 1, int(xc - .5 * R):int(xc + .5 * R)].reshape(-1, 3); Lp = pix.mean(1)
    paper = np.median(pix[Lp > np.percentile(Lp, 60)], axis=0)
    g0 = np.polyval(coef, 0.0)
    tex = np.tile(paper * (245 / g0), (LH, TW, 1)).astype(np.float32)
    for i in range(TW):
        ps = (i + .5) / TW * 2 * np.pi - np.pi          # -pi..pi, 0 = front centre
        if abs(ps) > FRONT: continue
        xs = xc + R * np.sin(ps); x0 = int(np.floor(xs)); f = xs - x0
        c = im[lt:lb + 1, x0] * (1 - f) + im[lt:lb + 1, x0 + 1] * f
        g = np.polyval(coef, (xs - xc) / R)
        w = np.clip((FRONT - abs(ps)) / np.radians(8), 0, 1)    # fade into blank paper at the seam
        tex[:, i] = tex[:, i] * (1 - w) + np.clip(c * (245 / max(g, 40)), 0, 255) * w
    Image.fromarray(np.clip(tex, 0, 255).astype(np.uint8)).save(OUT / f"{t}-label.png")
    geo[t] = dict(w=cx1 - cx0, h=cy1 - cy0, xc=round(xc - cx0, 2), R=R, bl=bl - cx0, br=br - cx0, lt=lt - cy0, lb=lb - cy0,
                  TW=TW, LH=LH, light=[round(float(v), 1) for v in lightb])
    print(t, dict(top=top, bot=bot, bl=bl, br=br, lt=lt, lb=lb, TW=TW, LH=LH, R=R))
json.dump(geo, open(OUT / "geo.json", "w"))
