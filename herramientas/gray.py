import pymupdf as fitz, re, sys
src, out = sys.argv[1], sys.argv[2]
G = "0.302 0.302 0.302 rg 0 0 1 1 re f"          # gris #4D4D4D en el área de la imagen
GP = " 0.302 0.302 0.302 rg 0 0 1920 1080 re f"   # gris página completa, opacidad 100%
d = fitz.open(src)
jobs = [
 (3, r'/Im1\s+Do', G), (3, r'/Im2\s+Do', ''), (3, r'/Im3\s+Do', ''),   # slide 1 (foto + degradados)
 (2144, r'/fzImg0\s+Do', G),                                            # slide 3
 (2305, r'/Gs3\s+gs\s*/Fm1\s+Do', GP),                                   # slide 8
 (2331, r'/Gs3\s+gs\s*/Fm1\s+Do', GP),                                   # slide 9
 (2352, r'/Gs3\s+gs\s*/Fm1\s+Do', GP),                                   # slide 10
 (2459, r'/fzImg0\s+Do', G),                                            # slide 14
 (2559, r'/fzImg0\s+Do', G),                                            # slide 15
]
for x, pat, rep in jobs:
    s = d.xref_stream(x).decode('latin1')
    new, n = re.subn(pat, rep, s)
    assert n == 1, (x, pat, n)
    d.update_stream(x, new.encode('latin1'))
d.save(out, garbage=3, deflate=True)

# Borrar texto residual en inglés (imágenes Im11 e Im19) de las slides 8, 9 y 10
d = fitz.open(out)
for pn in (8, 9, 10):
    p = d[pn - 1]
    hits = 0
    for x in p.get_contents():
        s = d.xref_stream(x).decode('latin1')
        new, n = re.subn(r'/(Im11|Im19)\s+Do', '', s)
        if n:
            d.update_stream(x, new.encode('latin1')); hits += n
    assert hits == 2, (pn, hits)
d.saveIncr() if False else d.save(out + '.tmp', garbage=3, deflate=True)
d.close()
import os; os.replace(out + '.tmp', out)
