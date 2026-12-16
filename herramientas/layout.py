"""Content edits with re-layout:
   3      keep only Visión + Orgullo chileno (left column), move Orgullo up, shorter green rule
   8,9,10 remove ENFOQUE; move the right column (Activos / Áreas de trabajo) to the left; drop divider
   30     background photo -> flat gray placeholder
Text is moved as vector (show_pdf_page of a text-only copy), so fonts stay identical.
Also writes web layers (sN-bg.jpg, sN-tx.png) and patches manifest_raw.json for slides 3, 8, 9, 10."""
import pymupdf as fitz, re, json, sys
from PIL import Image
SRC, OUT = sys.argv[1], sys.argv[2]
ASSETS = '/home/claude/deck/assets'
GREEN = (0, .8588, .3804)

CFG = {
  3: dict(keep=[([120, 50, 780, 240], (0, 0)), ([125, 285, 640, 480], (0, 0)),
                ([125, 708, 640, 905], (0, -212)), ([0, 995, 1920, 1080], (0, 0))],
          rm_graphics=[[100, 298, 122, 882], [1798, 298, 1820, 848]],
          rm_images=[[90, 250, 1812, 935]],
          lines=[((111, 304), (111, 684), GREEN, 2)]),
}
for n in (8, 9, 10):
    CFG[n] = dict(keep=[([0, 0, 1920, 345], (0, 0)), ([985, 360, 1790, 860], (-910, 0)), ([0, 995, 1920, 1080], (0, 0))],
                  rm_graphics=[[950, 378, 960, 828]], rm_images=[], lines=[])

def lines_of(page):
    out = []
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            txt = ''.join(s['text'] for s in l['spans']).strip()
            if not txt: continue
            x0, y0, x1, y1 = l['bbox']
            out.append({'x': x0, 'y': y0, 'w': x1 - x0, 'h': y1 - y0, 'size': round(max(s['size'] for s in l['spans']), 1), 't': txt})
    return out

def merge(lines):
    lines = sorted(lines, key=lambda l: (round(l['y'] / 6), l['x'])); res = []
    for l in lines:
        if res:
            p = res[-1]
            same = abs((p['y'] + p['h'] / 2) - (l['y'] + l['h'] / 2)) < max(p['h'], l['h']) * .45
            gap = l['x'] - (p['x'] + p['w'])
            if same and -5 < gap < max(p['size'], l['size']) * 1.2:
                x1 = max(p['x'] + p['w'], l['x'] + l['w']); y0 = min(p['y'], l['y']); y1 = max(p['y'] + p['h'], l['y'] + l['h'])
                p.update(w=x1 - p['x'], y=y0, h=y1 - y0, size=max(p['size'], l['size']), t=p['t'] + ' ' + l['t']); continue
        res.append(dict(l))
    return res

doc = fitz.open(SRC)

# --- slide 30: background photo -> gray
p30 = doc[29]
names = {img[0]: img[7] for img in p30.get_images(full=True)}
big = [x for x in names if any(r.width * r.height > .9 * 1920 * 1080 for r in p30.get_image_rects(x))]
first = True
for x in p30.get_contents():
    s = doc.xref_stream(x).decode('latin1'); n_all = 0
    for xr in big:
        nm = names[xr]
        rep = ' 0.302 0.302 0.302 rg 0 0 1 1 re f ' if first else ''
        s, n = re.subn(r'/' + re.escape(nm) + r'\s+Do', rep, s, count=1)
        if n: first = False; n_all += n
    if n_all: doc.update_stream(x, s.encode('latin1'))
print('slide 30 images replaced:', [names[x] for x in big])

# --- text-only copy for moving blocks
tdoc = fitz.open(SRC)
for pn in CFG:
    tp = tdoc[pn - 1]; tp.add_redact_annot(tp.rect, fill=False); tp.apply_redactions(images=1, graphics=2, text=1)

man = json.load(open('/home/claude/deck/manifest_raw.json'))
for pn, c in CFG.items():
    p = doc[pn - 1]
    # 1) remove all text
    for b in p.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']: p.add_redact_annot(fitz.Rect(s['bbox']), fill=False)
    p.apply_redactions(images=0, graphics=0, text=0)
    # 2) obsolete rules / dividers
    for r in c['rm_graphics']: p.add_redact_annot(fitz.Rect(r), fill=False)
    if c['rm_graphics']: p.apply_redactions(images=0, graphics=1, text=1)
    # 3) text-effect overlays of removed text
    for r in c['rm_images']: p.add_redact_annot(fitz.Rect(r), fill=False)
    if c['rm_images']: p.apply_redactions(images=1, graphics=0, text=1)
    # 4) new rules
    for a, b2, col, w in c['lines']: p.draw_line(a, b2, color=col, width=w)
    # web background = page without text
    p.get_pixmap(alpha=False).pil_save(f'{ASSETS}/s{pn}-bg.png')
    Image.open(f'{ASSETS}/s{pn}-bg.png').convert('RGB').save(f'{ASSETS}/s{pn}-bg.jpg', quality=84)
    # 5) put the kept text back (moved), as vector
    tx = fitz.open(); tpg = tx.new_page(width=1920, height=1080)
    for r, (dx, dy) in c['keep']:
        R = fitz.Rect(r); T = R + (dx, dy, dx, dy)
        p.show_pdf_page(T, tdoc, pn - 1, clip=R)
        tpg.show_pdf_page(T, tdoc, pn - 1, clip=R)
    tpg.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=True).pil_save(f'{ASSETS}/s{pn}-tx.png')
    Image.open(f'{ASSETS}/s{pn}-tx.png').quantize(colors=128, method=Image.Quantize.FASTOCTREE).save(f'{ASSETS}/s{pn}-tx.png')
    ls = merge(lines_of(tpg))
    man[str(pn)] = [{k: (round(v, 1) if isinstance(v, float) else v) for k, v in l.items()} for l in ls]
    print(pn, 'lines', len(ls))
import os
for pn in CFG:
    try: os.remove(f'{ASSETS}/s{pn}-bg.png')
    except FileNotFoundError: pass
json.dump(man, open('/home/claude/deck/manifest_raw.json', 'w'), ensure_ascii=False, indent=0)
doc.save(OUT, garbage=3, deflate=True)
print('saved')
