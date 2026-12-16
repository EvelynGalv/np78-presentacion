"""Replace the Faster brand with placeholders in the PDF:
   - text 'Faster' / 'FASTER' (and 'Faster Chile') -> 'Marca' / 'MARCA', same font, size and colour
   - Faster logo image (xref 12) -> dashed box with 'LOGO'
"""
import pymupdf as fitz, re, sys
SRC, OUT = sys.argv[1], sys.argv[2]
FONTS = {'bebas': '/home/claude/fonts/BebasNeue.ttf', 'mont': '/home/claude/fonts/Montserrat-300.ttf'}
for w in (300, 400, 500, 600, 700):
    FONTS[f'm{w}'] = f'/home/claude/fonts/Montserrat-{w}.ttf'
FO = {k: fitz.Font(fontfile=v) for k, v in FONTS.items()}
def weight_for(text, size, width):
    # PDF names every weight "Montserrat Thin" (variable font): infer real weight from the line width
    errs = {w: abs(fitz.Font(fontfile=f'/home/claude/fonts/Montserrat-{w}.ttf').text_length(text, fontsize=size) - width)
            for w in (100, 200, 300, 400, 500, 600, 700, 800)}
    return min(700, max(300, min(errs, key=errs.get)))
LOGO_XREF = 12

def repl(m):
    w = m.group(1)
    return 'MARCA' if w.isupper() else 'Marca'
PAT = re.compile(r'(faster)(?:\s+chile)?', re.I)

d = fitz.open(SRC)
for p in d:
    jobs = []
    traces = [''.join(chr(c[0]) for c in t['chars']) for t in p.get_texttrace()]
    lines = [l for b in p.get_text('dict')['blocks'] for l in b.get('lines', [])]
    for l in lines:
        for s in l['spans']:
            if 'faster' not in s['text'].lower():
                continue
            new = PAT.sub(repl, s['text'])
            fam = 'bebas' if 'Bebas' in s['font'] else f"m{weight_for(s['text'], s['size'], s['bbox'][2]-s['bbox'][0])}"
            if p.number == 27 and s['text'].startswith('Como socio'):
                fam = 'm400'   # ajuste visual
            bold = 'Bold' in s['font']
            x0, y0, x1, y1 = s['bbox']
            # right-aligned column (slide 3, right side)
            right = x0 > 1100 and p.number == 2
            jobs.append(dict(old=s['text'], new=new, fam=fam, bold=bold, size=s['size'], color=s['color'],
                             origin=s['origin'], bbox=(x0, y0, x1, y1), right=right,
                             times=max(1, sum(1 for t in traces if s['text'].strip()[:18] in t))))
    # logo
    logo_rects = []
    for img in p.get_images(full=True):
        if img[0] == LOGO_XREF:
            logo_rects += p.get_image_rects(LOGO_XREF)
            name = img[7]
            for x in p.get_contents():
                s = d.xref_stream(x).decode('latin1')
                new_s, n = re.subn(r'/' + re.escape(name) + r'\s+Do', '', s)
                if n:
                    d.update_stream(x, new_s.encode('latin1'))
    if not jobs and not logo_rects:
        continue
    # remove old text
    for j in jobs:
        x0, y0, x1, y1 = j['bbox']; h = y1 - y0
        p.add_redact_annot(fitz.Rect(x0, y0 + h * .2, x1, y1 - h * .2), fill=False)
    if jobs:
        p.apply_redactions(images=0, graphics=0, text=0)
    for k, v in FONTS.items():
        p.insert_font(fontname=k, fontfile=v)
    for j in jobs:
        c = j['color']; rgb = ((c >> 16) & 255) / 255, ((c >> 8) & 255) / 255, (c & 255) / 255
        ox, oy = j['origin']
        if j['right']:
            ox = j['bbox'][2] - FO[j['fam']].text_length(j['new'], fontsize=j['size'])
        kw = {}
        if j['bold']:   # Bebas Neue Bold: emulate with a thin stroke in the same colour
            kw = dict(render_mode=2, border_width=.025, fill=rgb)
        for _ in range(j['times']):   # algunas líneas del original vienen dibujadas dos veces (se ven más gruesas)
            p.insert_text((ox, oy), j['new'], fontname=j['fam'], fontsize=j['size'], color=rgb, **kw)
        print(p.number + 1, repr(j['old']), '->', repr(j['new']), 'x', j['times'])
    # logo placeholders
    for r in logo_rects:
        p.draw_rect(r, color=(1, 1, 1), fill=(1, 1, 1), fill_opacity=.1, stroke_opacity=.85, width=2, dashes='[10 7] 0')
        fs = min(r.height * .55, r.width / 3)
        tw = FO['bebas'].text_length('LOGO', fontsize=fs)
        p.insert_text((r.x0 + (r.width - tw) / 2, r.y0 + r.height / 2 + fs * .35), 'LOGO', fontname='bebas', fontsize=fs, color=(1, 1, 1))
        print(p.number + 1, 'logo ->', [round(v) for v in r])
d.save(OUT, garbage=3, deflate=True)
