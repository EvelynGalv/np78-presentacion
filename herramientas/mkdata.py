"""Build assets/deck-data.js: per-slide config (entry type + text lines) for slides 3..31."""
import json
raw = json.load(open('/home/claude/deck/manifest_raw.json'))

# Entry type per slide:  B lines · C title impact · D grid strips · E camera zoom · A wake
TYPE = {3:'B',4:'D',5:'E',6:'D',7:'C',8:'B',9:'B',10:'B',11:'B',12:'E',13:'E',14:'B',15:'E',
        16:'E',17:'E',18:'E',19:'B',20:'B',21:'B',22:'B',23:'C',24:'B',25:'E',26:'B',27:'B',
        28:'B',29:'D',30:'B',31:'A'}
STRIPS = {4:6, 6:4, 29:5}   # 14 y 15 sin columnas: llevan foto configurable
# Variantes de líneas de velocidad (dirección en grados y modo) para que no se repitan
VAR = {3:{'ang':0,'mode':'alt'}, 8:{'ang':-90,'mode':'one','n':30}, 9:{'ang':-25,'mode':'one'},
       10:{'ang':0,'mode':'mid'}, 11:{'ang':90,'mode':'one','n':30}, 19:{'ang':180,'mode':'one'},
       20:{'ang':90,'mode':'alt','n':30}, 21:{'ang':-90,'mode':'one','n':30}, 22:{'ang':90,'mode':'mid','n':30},
       24:{'ang':-25,'mode':'one','seed':7}, 26:{'ang':-25,'mode':'alt'}, 27:{'ang':0,'mode':'one','seed':3},
       28:{'ang':0,'mode':'mid','seed':5}, 30:{'ang':-155,'mode':'one'}}
EXTRA = {
  11: {'base':'assets/s11-base.jpg',
       'grow':[[376,y-5,x1-376+6,10] for y,x1 in [(497,986),(568,778),(638,493),(711,469),(777,465),(844,458),(908,424)]]},
  20: {'pop':45},           # tiers: amounts pop in
  21: {'spread':1.1}, 22: {'spread':1.0},   # tables: longer cascade
}
PAD = 4
BRAND = {int(k): v for k, v in json.load(open('/home/claude/deck/brand.json')).items()}
def _inside(cx, cy, x, y, w, h): return x <= cx <= x + w and y <= cy <= y + h
import fitz
_PDF = fitz.open('/home/claude/work/FASTER_ES_v7.pdf')
def max_right(n, bbox, is_title):
    """Borde derecho hasta donde puede crecer una línea con el nombre de la marca.
    Si está dentro de una caja del diseño, la caja manda; si no, un margen razonable."""
    x0, y0, x1, y1 = bbox; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for d in _PDF[n - 1].get_drawings():
        r = d['rect']
        if d.get('fill') is not None and r.width < 1900 and r.height > 40 and r.contains(fitz.Point(cx, cy)):
            return r.x1 - (x0 - r.x0)          # mismo margen que a la izquierda
    return 1860 if is_title else min(1860, x1 + 0.35 * (x1 - x0) + 120)
import json as _j
DG = {'c': [1655.1, 293.0], 'r': [79, 164.35, 235.05], 'col': '#009f46',
      'boxes': _j.load(open('/home/claude/deck/s5_boxes.json'))}
data = {}
for k, lines in raw.items():
    n = int(k)
    top = max(l['size'] for l in lines)
    out = []
    br = BRAND.get(n, {})
    skip = [((b[0] + b[2]) / 2, (b[1] + b[3]) / 2) for b in [m['bbox'] for m in br.get('mk', [])]]
    skip += [((r[0] + r[2]) / 2, (r[1] + r[3]) / 2) for r in br.get('logo', [])]   # palabra LOGO
    for l in lines:
        if any(_inside(cx, cy, l['x'], l['y'], l['w'], l['h']) for cx, cy in skip):
            continue   # esta línea la escribe la página (marca) o es el recuadro LOGO
        x = max(0, l['x'] - PAD); y = max(0, l['y'] - PAD)
        w = min(1920 - x, l['w'] + 2 * PAD); h = min(1080 - y, l['h'] + 2 * PAD)
        role = 't' if (l['size'] == top and top >= 70) else ''
        if n == 5 and l['x'] > 1380 and l['y'] < 500:   # palabras del diagrama de círculos
            import math
            cx, cy = DG['c']; mx, my = l['x'] + l['w'] / 2, l['y'] + l['h'] / 2
            dist = math.hypot(mx - cx, my - cy); ang = (math.degrees(math.atan2(mx - cx, -(my - cy))) + 360) % 360
            labs = {'VALORES': 0, 'ATRIBUTOS': 1, 'PERSONALIDAD': 2}
            ring = labs.get(l['t'], 0 if dist < 110 else 1 if dist < 185 else 2)
            role = f"{'L' if l['t'] in labs else 'w'}{ring}:{ang:.0f}"
        out.append([round(x), round(y), round(w), round(h), l['size'], role])
    out.sort(key=lambda r: (r[5] != 't', r[1], r[0]))
    cfg = {'n': n, 'type': TYPE[n], 'lines': out}
    if n in STRIPS: cfg['strips'] = STRIPS[n]
    if n in VAR: cfg['v'] = VAR[n]
    cfg.update(EXTRA.get(n, {}))
    if n == 5: cfg['dg'] = DG
    if br:
        mk = []
        for m in br.get('mk', []):
            x0, y0, x1, y1 = m['bbox']
            mk.append([round(x0 - PAD), round(y0 - PAD), round(x1 - x0 + 2 * PAD), round(y1 - y0 + 2 * PAD),
                       m['tpl'], m['fam'], m['wt'], m['size'], m['col'], round(m['o'][0] - x0 + PAD, 1), round(m['o'][1] - y0 + PAD, 1),
                       1 if m['bold'] else 0, 't' if (m['size'] == top and top >= 70) else '',
                       round(max_right(n, m['bbox'], m['size'] == top and top >= 70) - x0 + PAD)])
        if mk: cfg['mk'] = mk
        if br.get('logo'): cfg['logo'] = br['logo']
        if br.get('photo'): cfg['photo'] = 1
        if br.get('bgf'): cfg['bgf'] = br['bgf']
    data[n] = cfg

js = '/* Generado desde el PDF: posición de cada línea de texto y tipo de entrada por slide */\nwindow.DECK=' + \
     json.dumps([data[n] for n in sorted(data)], separators=(',', ':')) + ';\n'
open('/home/claude/deck/assets/deck-data.js', 'w').write(js)
print(len(js), 'bytes')
