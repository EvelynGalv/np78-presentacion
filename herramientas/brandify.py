"""Make brand placeholders editable from code.
   - Gray slides: background rendered as PNG with the gray (#4D4D4D) made transparent,
     so a photo can sit underneath (default: gray).
   - LOGO boxes: removed from the background; positions exported so the page draws them.
   - Lines containing the brand ("Marca"/"MARCA"): exported with font, size, colour and
     baseline so the page writes them as live text with the configured brand name.
   Writes assets/sN-bg.png|jpg and brand.json (read by mkdata.py)."""
import pymupdf as fitz, json, sys, re
import numpy as np
from PIL import Image
SRC = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/work/FASTER_ES_v7.pdf'
A = '/home/claude/deck/assets'
GRAY_SLIDES = [3, 8, 9, 10, 14, 15, 30]
LOGO = json.load(open('/home/claude/work/logo_uses.json'))['12']   # [[page, rect], ...] from the original PDF
LOGO_SLIDES = sorted({u[0] for u in LOGO if u[0] != 1})
BRAND_RE = re.compile(r'\bMARCA\b|\bMarca\b')
WEIGHTS = (100, 200, 300, 400, 500, 600, 700, 800)
FW = {w: fitz.Font(fontfile=f'/home/claude/fonts/Montserrat-{w}.ttf') for w in WEIGHTS}

def weight_for(text, size, width):
    errs = {w: abs(f.text_length(text, fontsize=size) - width) for w, f in FW.items()}
    return min(700, max(300, min(errs, key=errs.get)))

def notext(p):
    for b in p.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']: p.add_redact_annot(fitz.Rect(s['bbox']), fill=False)
    p.apply_redactions(images=0, graphics=0, text=0)

out = {}
for pn in sorted(set(GRAY_SLIDES + LOGO_SLIDES + [24, 28])):
    info = {'mk': [], 'logo': [], 'photo': pn in GRAY_SLIDES}
    d = fitz.open(SRC); p = d[pn - 1]
    # brand lines
    for b in p.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                t = s['text']
                if not BRAND_RE.search(t): continue
                tpl = t.replace('MARCA', '{MU}').replace('Marca', '{M}')
                c = s['color']; col = '#%06x' % c
                if 'Bebas' in s['font']:
                    fam, wt = 'bebas', 400
                else:
                    fam = 'mont'
                    wt = {'MontserratThin-Light': 300, 'MontserratThin-Regular': 400}.get(s['font']) or \
                         weight_for(t, s['size'], s['bbox'][2] - s['bbox'][0])
                bold = pn == 3 and 'Bebas' in s['font'] and s['size'] > 100   # título de la slide 3 (Bebas Bold simulada)
                info['mk'].append(dict(tpl=tpl, fam=fam, wt=wt, size=round(s['size'], 2), col=col,
                                       bbox=[round(v, 1) for v in s['bbox']], o=[round(v, 1) for v in s['origin']], bold=bold))
    # logo boxes (+ the "LOGO" word)
    for page, r in LOGO:
        if page == pn: info['logo'].append([round(v, 1) for v in r])
    if not info['mk'] and not info['logo'] and not info['photo']:
        continue
    # background without text, without logo boxes
    notext(p)
    for r in info['logo']:
        p.add_redact_annot(fitz.Rect(r) + (-4, -4, 4, 4), fill=False)
    if info['logo']: p.apply_redactions(images=0, graphics=1, text=1)
    if info['photo'] or info['logo']:
        pix = p.get_pixmap(alpha=False)
        im = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, 3)
        if info['photo']:
            a = np.where((np.abs(im.astype(int) - 77) <= 2).all(-1), 0, 255).astype(np.uint8)
            Image.fromarray(np.dstack([im, a]), 'RGBA').save(f'{A}/s{pn}-bg.png', optimize=False)
            info['bgf'] = f'assets/s{pn}-bg.png'
        else:
            Image.fromarray(im).save(f'{A}/s{pn}-bg.jpg', quality=84)
    out[pn] = info
    print(pn, 'marca:', len(info['mk']), 'logos:', len(info['logo']), 'foto:', info['photo'])
json.dump(out, open('/home/claude/deck/brand.json', 'w'), ensure_ascii=False, indent=1)
