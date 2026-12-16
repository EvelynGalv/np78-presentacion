"""Recolour every yellow / gold accent in the PDF to green #00db61.
   - colour operators in page and form content streams (text + vector shapes)
   - yellow pixels of small accent images (slide 21 table highlights)
   Bright yellows become exactly #00db61; darker golds keep their relative darkness.
"""
import pymupdf as fitz, re, colorsys, sys, io
from PIL import Image
import numpy as np
SRC, OUT = sys.argv[1], sys.argv[2]
G = (0, 219 / 255, 97 / 255)
GH, GS, GV = colorsys.rgb_to_hsv(*G)

def yellowish(r, g, b):
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    return 0.08 <= h <= 0.19 and s > 0.35 and v > 0.35

def to_green(r, g, b):
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    if v >= .9:
        return G
    return colorsys.hsv_to_rgb(GH, min(1, s / .8), v * GV)

NUM = r'(-?\d*\.?\d+)'
OP = re.compile(NUM + r'\s+' + NUM + r'\s+' + NUM + r'\s+(rg|RG|sc|scn|SC|SCN)\b')
def fix_stream(s):
    n = 0
    def rep(m):
        nonlocal n
        r, g, b = (float(m.group(i)) for i in (1, 2, 3))
        if not all(0 <= c <= 1 for c in (r, g, b)) or not yellowish(r, g, b):
            return m.group(0)
        n += 1
        nr, ng, nb = to_green(r, g, b)
        return f'{nr:.4f} {ng:.4f} {nb:.4f} {m.group(4)}'
    return OP.sub(rep, s), n

d = fitz.open(SRC)
streams = set()
for p in d:
    streams.update(p.get_contents())
for x in range(1, d.xref_length()):
    try:
        if d.xref_get_key(x, 'Subtype')[1] == '/Form':
            streams.add(x)
    except Exception:
        pass
total = 0
for x in sorted(streams):
    raw = d.xref_stream(x)
    if raw is None:
        continue
    s = raw.decode('latin1')
    new, n = fix_stream(s)
    if n:
        d.update_stream(x, new.encode('latin1')); total += n
print('colour operators changed:', total)

# accent images on slide 21 (gold column highlights and rules)
done = set()
for p in d:
    if p.number + 1 != 21:
        continue
    for img in p.get_images(full=True):
        x = img[0]
        if x in done or img[2] * img[3] > 400000:
            continue
        pix = fitz.Pixmap(d, x)
        if pix.n - pix.alpha != 3:
            continue
        a = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n).astype(np.float32) / 255
        rgb = a[..., :3]
        mx = rgb.max(-1); mn = rgb.min(-1); sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
        r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        hue = np.where(mx == r, ((g - b) / np.maximum(mx - mn, 1e-6)) % 6, 0) / 6
        mask = (hue >= .08) & (hue <= .19) & (sat > .3) & (mx > .12)
        if mask.sum() < 10:
            continue
        nv = mx * GV; ns = np.minimum(1, sat / .8)
        # hsv -> rgb for constant green hue (between 120° and 180°)
        f = GH * 6 - 2
        R = nv * (1 - ns); Gc = nv; B = nv * (1 - ns * (1 - f))
        out = rgb.copy()
        out[mask] = np.stack([R, Gc, B], -1)[mask]
        im = Image.fromarray((out * 255).round().astype(np.uint8))
        buf = io.BytesIO(); im.save(buf, 'PNG')
        sm = img[1]
        p.replace_image(x, stream=buf.getvalue())
        done.add(x)
        print('image', x, img[2], 'x', img[3], 'pixels changed', int(mask.sum()))
d.save(OUT, garbage=3, deflate=True)
