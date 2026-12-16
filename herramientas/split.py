"""Split each slide (3..31) of the placeholder PDF into:
   assets/sN-bg.jpg   : everything except text (1920x1080)
   assets/sN-tx.png   : text only, transparent (2x)
   manifest entries   : one per text line {x,y,w,h,size}
"""
import pymupdf as fitz, json, sys
SRC = '/home/claude/work/FASTER_ES_v7.pdf'
OUT = '/home/claude/deck/assets'
PAGES = range(3, 32)
TX_SCALE = 2

def lines_of(page):
    out = []
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            txt = ''.join(s['text'] for s in l['spans']).strip()
            if not txt:
                continue
            x0, y0, x1, y1 = l['bbox']
            size = max(s['size'] for s in l['spans'])
            out.append({'x': x0, 'y': y0, 'w': x1 - x0, 'h': y1 - y0, 'size': round(size, 1), 't': txt})
    return out

def merge(lines):
    """Join fragments that sit on the same baseline and touch (PDF splits words into many lines)."""
    lines = sorted(lines, key=lambda l: (round(l['y'] / 6), l['x']))
    res = []
    for l in lines:
        if res:
            p = res[-1]
            same_row = abs((p['y'] + p['h'] / 2) - (l['y'] + l['h'] / 2)) < max(p['h'], l['h']) * .45
            gap = l['x'] - (p['x'] + p['w'])
            if same_row and -5 < gap < max(p['size'], l['size']) * 1.2:
                x1 = max(p['x'] + p['w'], l['x'] + l['w']); y0 = min(p['y'], l['y']); y1 = max(p['y'] + p['h'], l['y'] + l['h'])
                p.update(w=x1 - p['x'], y=y0, h=y1 - y0, size=max(p['size'], l['size']), t=p['t'] + ' ' + l['t'])
                continue
        res.append(dict(l))
    return res

man = {}
for pn in PAGES:
    # background: remove text only
    d = fitz.open(SRC); p = d[pn - 1]
    ls = lines_of(p)
    for b in p.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                p.add_redact_annot(fitz.Rect(s['bbox']), fill=False)
    p.apply_redactions(images=0, graphics=0, text=0)
    pix = p.get_pixmap(matrix=fitz.Matrix(1, 1), alpha=False)
    pix.save(f'{OUT}/s{pn}-bg.png')
    d.close()
    # text layer: remove images + graphics, keep text
    d = fitz.open(SRC); p = d[pn - 1]
    p.add_redact_annot(p.rect, fill=False)
    p.apply_redactions(images=1, graphics=2, text=1)
    pix = p.get_pixmap(matrix=fitz.Matrix(TX_SCALE, TX_SCALE), alpha=True)
    pix.save(f'{OUT}/s{pn}-tx.png')
    d.close()
    m = merge(ls)
    man[pn] = [{k: (round(v, 1) if isinstance(v, float) else v) for k, v in l.items()} for l in m]
    print(pn, len(ls), '->', len(m))

json.dump(man, open('/home/claude/deck/manifest_raw.json', 'w'), ensure_ascii=False, indent=0)
