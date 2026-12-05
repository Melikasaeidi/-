"""Anti-dandruff bottle label, rebuilt from the catalog (4 Dec 2026).
There is no photo of the anti-dandruff bottle; all five bottles share one label design, so the
'all hair types' label is the base. Differences, all taken from the catalog's ANTI DANDRUFF box:
  - type text "ANTI / DANDRUFF" in blue (made earlier, already in dandruff-label-v1.png)
  - divider bar blue, like the green bar on the oily bottle
  - ingredient list: AnaGain®, Climbazole, Zinc PCA, Salicylic Acid, Caffeine, Wheat Protein, Vit B5, B6 & E
Lines that exist on other bottles are copied from the photos (same print); Climbazole and
Salicylic Acid are set in Arial Narrow, sized and softened to match.
In:  build/solamor/bottles/dandruff-label-v1.png, all-label.png, oily-label.png
Out: build/solamor/bottles/dandruff-label.png
"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
B = Path(__file__).resolve().parent.parent / "build" / "solamor" / "bottles"
base = np.array(Image.open(B / "dandruff-label-v1.png").convert("RGB")).astype(float)
allL = np.array(Image.open(B / "all-label.png").convert("L")).astype(float)
oily = Image.open(B / "oily-label.png").convert("L")
s = 647 / 631                                     # oily texture is a slightly smaller photo
oilyL = np.array(oily.resize((round(oily.width * s), round(oily.height * s)), Image.LANCZOS)).astype(float)
CX = 317                                          # centre of the ingredient column on the 'all' label
PITCH, LAST = 19, 478                             # line pitch and top of the last line, from the 'all' label

def ink(L, y0, y1, x0, x1):
    """Text as a 0..1 multiplier: crop divided by its own paper tone."""
    c = L[y0:y1, x0:x1]
    paper = np.percentile(c, 90)
    return np.clip(c / paper / .93, 0, 1)        # /.93: paper grain becomes exactly 1, no visible patch

# photo lines: (rows, cols) of each word on its source label
photo = {
    "AnaGain®": ink(allL, 400, 415, 276, 358),
    "Caffeine": ink(allL, 419, 434, 276, 358),
    "Wheat Protein": ink(allL, 457, 473, 276, 358),
    "Vit B5, B6 & E": ink(allL, 476, 492, 276, 358),
    "Zinc PCA": ink(oilyL, round(430 * s), round(446 * s), round(321 * s) - 12, round(367 * s) + 12),
}
ref_w = 338 - 297 + 1                              # 'Caffeine' width on the label

def typeset(t):
    f = ImageFont.truetype("C:/Windows/Fonts/ARIALN.TTF", 40)
    w = f.getbbox("Caffeine")[2] - f.getbbox("Caffeine")[0]
    k = 4                                          # draw at 4x, then shrink: same softness as the print
    f = ImageFont.truetype("C:/Windows/Fonts/ARIALN.TTF", round(40 * ref_w / w * k))
    bb = f.getbbox(t); W = bb[2] - bb[0] + 8 * k; H = 16 * k
    im = Image.new("L", (W, H), 255)
    ImageDraw.Draw(im).text((W // 2, 2 * k), t, font=f, fill=55, anchor="mt")
    im = im.resize((W // k, H // k), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.45))
    return np.clip(np.array(im).astype(float) / 255 / .93, 0, 1)

LINES = ["AnaGain®", "Climbazole", "Zinc PCA", "Salicylic Acid", "Caffeine", "Wheat Protein", "Vit B5, B6 & E"]
out = base.copy()
for i, t in enumerate(LINES):
    m = photo[t] if t in photo else typeset(t)
    cols = np.where((m < .8).any(0))[0]; mid = (cols.min() + cols.max()) / 2
    rows = np.where((m < .8).any(1))[0]
    y = LAST - (len(LINES) - 1 - i) * PITCH - rows.min()      # align text tops on the pitch
    x = round(CX - mid)
    h, w = m.shape
    out[y:y + h, x:x + w] *= m[:, :, None]

# divider bar: black -> catalog blue
BLUE = np.array([44, 86, 168], float)
for x in range(316, 324):
    col = out[150:250, x]
    dark = col.mean(1) < 140
    t = (1 - col.mean(1) / 255)[:, None]           # keep the anti-aliased edges
    col[dark] = (255 - t[dark] * (255 - BLUE))
    out[150:250, x] = col
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(B / "dandruff-label.png")
print("ok")
