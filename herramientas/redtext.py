"""Make red TEXT white, leaving red shapes (bars, arrows, frames) untouched.
Walks each content stream, tracks the fill colour (with q/Q), and wraps every
text-showing operator drawn in red with a white fill and a restore of the red."""
import pymupdf as fitz, colorsys, sys
SRC, OUT = sys.argv[1], sys.argv[2]

def is_red(vals):
    if len(vals) != 3: return False
    try: r, g, b = (float(v) for v in vals)
    except ValueError: return False
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    return (h < .045 or h > .94) and s > .4 and v > .3

def tokens(s):
    i, n = 0, len(s)
    while i < n:
        c = s[i]
        if c in ' \t\r\n\f\0': i += 1; continue
        if c == '%':
            j = s.find('\n', i); i = n if j < 0 else j; continue
        st = i
        if c == '(':
            depth = 0
            while i < n:
                ch = s[i]
                if ch == '\\': i += 2; continue
                if ch == '(': depth += 1
                elif ch == ')':
                    depth -= 1
                    if depth == 0: i += 1; break
                i += 1
            yield ('str', st, i); continue
        if s.startswith('<<', i): yield ('dict', i, i + 2); i += 2; continue
        if s.startswith('>>', i): yield ('dict', i, i + 2); i += 2; continue
        if c == '<':
            j = s.find('>', i); yield ('hex', i, j + 1); i = j + 1; continue
        if c in '[]{}': yield ('arr', i, i + 1); i += 1; continue
        if c == '/':
            i += 1
            while i < n and s[i] not in ' \t\r\n\f\0/[]<>(){}%': i += 1
            yield ('name', st, i); continue
        while i < n and s[i] not in ' \t\r\n\f\0/[]<>(){}%': i += 1
        w = s[st:i]
        try: float(w); yield ('num', st, i)
        except ValueError: yield ('op', st, i)

def fix(s):
    out, last = [], 0
    fill = {'cs': '', 'col': '0 g', 'red': False}
    stack, operands, op_start = [], [], None
    in_dict = 0
    changed = 0
    for kind, a, b in tokens(s):
        if kind == 'dict':
            in_dict += 1 if s[a:b] == '<<' else -1
        if kind != 'op' or in_dict:
            if op_start is None: op_start = a
            operands.append(s[a:b]); continue
        op = s[a:b]
        if op == 'q': stack.append(dict(fill))
        elif op == 'Q' and stack: fill = stack.pop()
        elif op == 'cs': fill = {'cs': ' '.join(operands) + ' cs', 'col': '', 'red': False}
        elif op in ('sc', 'scn'):
            fill = dict(fill, col=' '.join(operands) + ' ' + op, red=is_red(operands))
        elif op == 'rg':
            fill = {'cs': '', 'col': ' '.join(operands) + ' rg', 'red': is_red(operands)}
        elif op in ('g', 'k'):
            fill = {'cs': '', 'col': ' '.join(operands) + ' ' + op, 'red': False}
        elif op in ('Tj', 'TJ', "'", '"') and fill['red']:
            st = op_start if op_start is not None else a
            out.append(s[last:st]); out.append(' 1 1 1 rg ')
            out.append(s[st:b]); out.append(' ' + (fill['cs'] + ' ' + fill['col']).strip() + ' ')
            last = b; changed += 1
        operands, op_start = [], None
    out.append(s[last:])
    return ''.join(out), changed

d = fitz.open(SRC)
streams = set()
for p in d: streams.update(p.get_contents())
for x in range(1, d.xref_length()):
    try:
        if d.xref_get_key(x, 'Subtype')[1] == '/Form': streams.add(x)
    except Exception: pass
total = 0
for x in sorted(streams):
    raw = d.xref_stream(x)
    if not raw: continue
    s = raw.decode('latin1')
    new, n = fix(s)
    if n:
        d.update_stream(x, new.encode('latin1')); total += n
        print('stream', x, 'text runs ->', n)
print('total', total)
d.save(OUT, garbage=3, deflate=True)
