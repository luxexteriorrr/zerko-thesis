"""The thesis from InDesign data: python3 build.py <folder with pages.json, images.json, bbox.html> > data/book.html, then python3 columns.py
flow.py sets the text as one column for the web; with --book every line keeps the place it has in the InDesign file."""
import json, re, sys, html
from collections import Counter
from flow import flow
from nav import NAV, TRANSLATIONS, LANG_Y, TOC
src = sys.argv[1]
D = json.load(open(f'{src}/pages.json')); PICS = json.load(open(f'{src}/images.json'))

# slips in the InDesign file, put right here: page, as set, corrected, how many lines
for page, old, new, n in (('8', 'utilisied', 'utilised', 1), ('24', '( fig.', '(fig.', 1), ('28', 'Ukranian', 'Ukrainian', 1), ('29', 'Bulgrian', 'Bulgarian', 1),
        ('30', 'easiy', 'easily', 1), ('37', 'puncutation', 'punctuation', 1), ('39', 'puncutation', 'punctuation', 1), ('42', 'its visible', "it's visible", 1),
        ('54', 'compensate[5]', 'compensate', 1), ('57', '*Schurnalnaja Rublenaja*', 'Schurnalnaja Rublenaja', 1), ('57', 'Kategorie„ ', 'Kategorie „', 1),
        ('63', 'criptic', 'cryptic', 1), ('64', '. .\r', '.\r', 2), ('69', 'AK [51:15] ', '', 1)):
    hit = [l for p in D if p['page'] == page for o in p['items'] for l in o.get('lines') or [] if old in l['c']]
    assert len(hit) == n, (page, old, len(hit))
    for l in hit:
        at = l['i'] + l['c'].index(old); d = len(new) - len(old); l['c'] = l['c'].replace(old, new, 1)
        for r in l['r']: r[0] += d * (r[0] > at); r[1] += d * (r[1] > at)
W = {'Thin': 100, 'Light': 300, 'Regular': 400, 'Medium': 500, 'Bold': 700, 'Black': 900}
COL = {'Black': '', 'R=0 G=0 B=0': 'k0', 'Blue': 'blue', 'Brown 2': 'brown', 'Pink': 'pink', 'Cream': 'cream'}
LANG = {'Ukrainian': 'uk', 'Russian': 'ru', 'Bulgarian': 'bg', 'German': 'de'}
IMG = {'31': 1, '44': 2, '45': 3, '49': 4, '51': 5, '52': 6, '58': 7}
NOTES = {'17': '16', '20': '24', '59': '60'}   # pages whose notes are printed on another page
RUN = {}   # note numbers so far, by the page the notes are on
COVERS = 'Cover of Tekhnicheskaya estetika'
ALT = {'14': 'Broad-nib drawings of Cyrillic over early Zerko sketches', '15': 'Broad-nib drawings of Cyrillic over early Zerko sketches', '17': 'Table of the evolution of Russian writing, from Glagolitic to modern Russian', '18': 'Akzidenz-Grotesk character set, Cyrillic and Latin', '19': 'Akzidenz-Grotesk specimen',
       '21': 'Book cover set in a Soviet grotesk', '22': 'Cover of Tekhnicheskaya estetika, May to June 1976', '23': 'Spread from Tekhnicheskaya estetika', '24': 'The lowercase к in both faces', '25': 'Capitals and lowercase of Cyrillic Helvetica and Zhurnalnaya Rublenaya', '26': COVERS, '27': COVERS,
       '31': 'Soviet phototypesetting character set', '44': 'Latin K and Cyrillic К, with pencil measurements', '45': 'Outlines of the К family, with pencil notes',
       '49': 'Д in six weights and the module И Н П Ц, with pencil notes', '51': 'Spacing strings in Latin and Cyrillic, with pencil notes',
       '52': 'The letters a, s, c, with pencil notes', '58': 'Vertical metrics drawn over letters of both scripts'}
KEEP = {'33', '35', '36', '37', '38', '39', '43', '46', '47', '50'}   # display pages: line breaks stay on a phone too
PHONE = {7: (14, 17), 15: (18, 21), 92: (40, 40), 7.5: (12, 15), 8: (16, 21), 9: (16, 21), 9.6: (16, 21), 10: (14, 17), 12: (18, 22), 20: (22, 25)}
f1 = lambda x: f'{x:.2f}'.rstrip('0').rstrip('.')
esc = lambda s: html.escape(s, quote=False)

def lang(text, name, page):
    cy = len(re.findall('[а-яА-ЯёЁіїєґ]', text)); la = len(re.findall('[a-zA-Z]', text))
    if cy > la: return {'uk': 'uk', 'bg': 'bg'}.get(LANG.get(name.split(':')[0]), 'ru')
    return 'de' if page in ('28', '57') else 'en'

def run_classes(r, txt):
    c = [f'w{W[r[4]]}', f's{f1(r[2])}'.replace('.', '-')]
    if COL.get(r[6]): c.append(COL[r[6]])
    if r[7] not in (-1, 100, None): c.append(f't{int(r[7])}')
    if r[5]: c.append(f'k{"n" if r[5] < 0 else ""}{abs(int(r[5]))}')
    if r[9]: c.append('ob')
    if 'ALL_CAPS' in str(r[10]): c.append('caps')
    if re.search(r'\d', txt) or '\x04' in txt:
        for k, v in (('SUPER', 'sup'), ('DENOM', 'dnom'), ('SUBSC', 'sub')):
            if k in r[8]: c.append(v)
    return c

used = set()
def line_html(l, base, note, hyph, page=''):
    out = []; seg = {s[0]: s[1] for s in (l['seg'] or [])}; i0 = l['i']; first = True; pos = 0
    c = l['c']
    for r in l['r']:
        t = c[r[0] - i0:r[1] - i0]
        if not t.strip('\r\t﻿ \n'): 
            out.append(' ' if t.strip('\r\t﻿\n') else ''); continue
        cl = run_classes(r, t); extra = [x for x in cl if x not in base]
        if any(re.fullmatch(r'kn?[1-9]\d*', x) for x in base) and not any(re.fullmatch(r'kn?[1-9]\d*', x) for x in cl): extra.append('k00')
        used.update(cl)
        t2 = re.sub('[\r\n﻿\t\xad]', '', t)
        h = esc(t2)
        if '\x04' in h:
            def ref(m): note[1] += 1; k = f'{NOTES.get(note[0], note[0])}-{note[1]}'; return f'<a class="fn" id="r{k}" href="#n{k}">{note[1]}</a>'
            h = re.sub('\x04', ref, h)
            out.append(h); continue
        if r[11] == 'Bulgarian' and page == '38': h = f'<span lang="bg">{h}</span>'
        if 'ob' in extra:
            h = re.sub(r'(\S+)', r'<i>\1</i>', h); extra.remove('ob')
        if extra: h = f'<span class="{" ".join(extra)}">{h}</span>'
        out.append(h)
    s = ''.join(out)
    # a slanted word keeps the punctuation it touches
    s = re.sub(r'(["“«(\[]?)(<i>[^<]*</i>)([,.;:)\]"”»?!]*)', lambda m: f'<span class="nb">{m[0]}</span>' if m[1] or m[3] else m[0], s)
    return s.rstrip()

def blocks(o):
    """split a frame where a new column starts, and the weight ramp (p. 53) at each paragraph"""
    if o['rot']: return [o['lines']]
    B = []; last = None
    for l in o['lines']:
        if last is None or l['bl'] < last['bl'] - 1 or (o['id'] == 20206 and l['pi'] != last['pi'] and l['pi'] == l['i']): B.append([])
        B[-1].append(l); last = l
    return B

def frame(o, page, note, kind=''):
    x0, y0, x1, y1 = o['b'][1], o['b'][0], o['b'][3], o['b'][2]; out = []
    bl = blocks(o)
    for bi, B in enumerate(bl):
        more = o['id'] in NEXT or ((o.get('cols') or 1) > 1 and bi < len(bl) - 1)
        vis = [l for l in B if l['c'].strip('\r\t﻿ \n')]
        if not vis: continue
        if o['rot']: x0f, w = 0, y1 - y0
        elif len(bl) > 1 and (o.get('cols') or 1) > 1: x0f = min(l['x'] for l in B); w = max(l['x2'] for l in B) - x0f
        else: x0f, w = x0, x1 - x0
        sizes = Counter()
        for l in B:
            for r in l['r']:
                if r[8] == 'NORMAL' or r[2] > 12: sizes[tuple(run_classes(r, ''))] += r[1] - r[0]
        base = [c for c in sizes.most_common(1)[0][0] if c not in ('ob',)]; used.update(base)
        fs = max(r[2] for l in B for r in l['r'] if r[2] != 10 or 'SUPER' not in r[8])
        box = o['fill'] not in (None, 'None', 'Paper') and page in ('46', '47')
        top = y0 if box else None; ps = []; cur = None; y = top; blank = False
        for li, l in enumerate(B):
            rs = [r for r in l['r'] if 'SUPER' not in r[8] or r[2] > 12] or l['r']
            L = max(r[3] for r in rs) or fs * 1.2; s = max(r[2] for r in rs)
            t = l['bl'] - L / 2 - .3 * s
            if o['rot']: t = li * L
            if top is None: top = y = t
            txt = l['c']
            if cur is None or l['pi'] != cur['pi']:
                cur = {'pi': l['pi'], 'lines': [], 'tab': txt.lstrip(' ').startswith('\t') and fs < 12, 'open': l['i'] != l['pi'] and kind != 'note', 'hang': False, 'lang': ''}; ps.append(cur); cur['txt'] = ''; cur['ln'] = l['r'][0][11]
            cur['txt'] += txt
            if not txt.strip('\r\t﻿ \n'): blank = True; continue
            if blank and not cur['lines']: cur['gap'] = True
            blank = False
            nxt = B[li + 1] if li + 1 < len(B) else None
            endpara = txt.endswith('\r') or txt.endswith('\n')
            body = txt.rstrip('﻿')
            hy = not endpara and bool(re.search(r'[^\W\d_]$', body)) and 'http' not in txt and not re.search(r'https?:\S*$|[/.]\S*$', body) and (nxt is not None or more)
            hy = hy or body.endswith('\xad')
            st = []
            seg = l['seg'] or []
            j = l['j']; x = l['x']
            lead = len(txt) - len(txt.lstrip('\t '))
            for k_, x_ in seg:
                if k_ == lead and '\t' in txt[:lead]: x = x_
            just = 'JUSTIFIED' in j and not (endpara or (nxt is None and not more))
            if 'FULLY' in j: just = True
            cls = ['l']
            if just: cls.append('j')
            if hy: cls.append('h')
            if txt.endswith(('\n', '\t\t')): cls.append('br')
            dx = x - x0f
            if o['rot']: dx = 0
            center = 'CENTER' in j and not just and not seg; right = ('RIGHT' in j) and not just
            if o['rot']: center = True
            if center: cls.append('c')
            elif right: cls.append('r')
            elif dx > .3: st.append(f'--x:{f1(dx)}')
            if abs(t - y) > .05 and ps[0]['lines'] or (box and li == 0): st.append(f'--y:{f1(t - y)}')
            y = t + L
            if abs(L - BL(base, B)) > .05: st.append(f'--l:{f1(L)}')
            inner = line_html(l, base, [0, 0] if kind == 'note' else note, hy, page).lstrip(' ')
            if kind == 'note' and l['i'] == l['pi'] and '\x04' in txt:
                note[1] += 1; inner = re.sub(r'<a class="fn"[^>]*>\d+</a>', '', inner); inner = f'<a class="no" href="#r{note[0]}-{note[1]}">{note[1]}</a>' + inner.lstrip()
                cur['id'] = note[1]
            if fs >= 12 and not just and not o['rot']:
                q = f"{o['id']}-{l['i']}"; TARGET[q] = l['x2'] - x
                if q in FIT: st.append(f'--t:{f1(FIT[q])}')
                elif MEASURE: cls.append('q" data-q="' + q)
            style = f' style="{";".join(st)}"' if st else ''
            cur['lines'].append((cls, style, inner, not endpara and not txt[-1].isspace()))
        ps = [p for p in ps if p['lines']]
        H = []
        for p in ps:
            lg = lang(p['txt'], p['ln'], page); a = f' lang="{lg}"' if lg != 'en' else ''
            pc = [c for c, v in (('tab', p['tab']), ('cont', p['open']), ('gap', p.get('gap'))) if v]
            if p is ps[-1] and more and not B[-1]['c'].endswith('\r'): pc.append('open')
            if pc: a += f' class="{" ".join(pc)}"'
            if p.get('id'): a += f' id="n{page}-{p["id"]}"'
            s = ''; w_ = f"{o['id']}-{p['pi']}"
            if w_ in WHO and not p['open']: s = f'<b class="who{" right" if x0f > 250 else ""}">{WHO[w_]}</b>'; SAID.add(w_)
            for k, (cls, style, inner, tight) in enumerate(p['lines']):
                s += f'<span class="{" ".join(cls)}"{style}>{inner}</span>' + ('' if tight else ' ')
            H.append(f'<p{a}>{s.rstrip() if "open" not in pc else s}</p>')
        c = ['f'] + base
        if kind: c.append(kind)
        if o['id'] in CHAIN: c.append('chain')
        if o['rot']: c.append('rot')
        ph = PHONE.get(fs)
        keep = (page in KEEP and fs > 10 or fs > 22) and not o['rot']
        if o['id'] in (3357, 3332, 1319, 1294): keep = True; c.append('spec')
        if keep: c.append('keep')
        v = f'--fx:{f1(x0 if o['rot'] else x0f)};--fy:{f1(y0 if box or o["rot"] else top)};--fw:{f1(x1 - x0 if o["rot"] else w)};--l:{f1(BL(base, B))}'
        if ph and not keep: v += f';--ps:{ph[0]}px;--pl:{ph[1]}px'
        if o['rot'] or box: v += f';--fh:{f1(y1 - y0)}'
        if box: c.append({'Brown 2': 'bg-brown', 'grey': 'bg-grey'}[o['fill']])
        tag = 'aside' if kind == 'note' else 'div'
        if bi == 0: top0 = top
        key = (0 if kind != 'note' else 1, (y0 if o['rot'] else top0 if (o.get('cols') or 1) > 1 else top), x0)
        if page == '71': key = (x0 > 300,) + key   # two lists side by side
        EXT.setdefault(page, []).append((y0 if o['rot'] else top, y1 if o['rot'] or box else y))
        if o.get('prev') in ELSEWHERE and bi == 0: v += f'" data-after="f{o["prev"]}'
        out.append((key, f'<{tag} id="f{o["id"]}{"" if bi == len(bl) - 1 else f"-{bi}"}" class="{" ".join(c)}" style="{v}">' + '\n'.join(H) + f'</{tag}>'))
    return out

def BL(base, B):
    return Counter(max([r[3] for r in l['r'] if 'SUPER' not in r[8] or r[2] > 12] or [9.375]) or 14.4 for l in B).most_common(1)[0][0]

def pixels(name):
    """width and height of a lossy webp, from its header"""
    d = open(f'{src}/../../img/{name}.webp', 'rb').read(40); assert d[12:16] == b'VP8 ', name
    return int.from_bytes(d[26:28], 'little') & 0x3fff, int.from_bytes(d[28:30], 'little') & 0x3fff

TARGET = {}; EXT = {}; GAP = 60; MEASURE = '--measure' in sys.argv
try: FIT = {} if MEASURE else json.load(open(f'{src}/fit.json'))
except FileNotFoundError: FIT = {}
CHAIN = set(); NEXT = set()
for p in D:
    for o in p['items']:
        if o['t'] == 'TextFrame' and o.get('prev') not in (None, 'None'): CHAIN |= {o['id'], o['prev']}; NEXT.add(o['prev'])
        if (o.get('cols') or 1) > 1: CHAIN.add(o['id'])

# folios, from the exported pages (they come from master pages and section markers)
folio = {}
for k, pg in enumerate(re.findall(r'<page .*?</page>', open(f'{src}/bbox.html').read(), re.S)):
    ws = [(float(a), float(b), float(c), html.unescape(t).strip()) for a, b, c, t in re.findall(r'xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="[\d.]+">(.*?)</word>', pg) if float(b) > 810]
    ws.sort(); S = []
    for a, b, c, t in ws:
        if S and a - S[-1][1] < 7 and not S[-1][2].isdigit(): S[-1][1] = c; S[-1][2] += ' ' + t
        else: S.append([a, c, t])
    folio[str(28 + k)] = S

# the interview: who speaks, from the edited transcript (in the InDesign file the margin labels no longer sit beside their turns)
WHO = json.load(open(f'{src}/speakers.json')); SAID = set()
HOME = {o['id']: p['page'] for p in D for o in p['items']}
ELSEWHERE = {o['prev'] for p in D for o in p['items'] if o.get('prev') in HOME and HOME[o['prev']] != p['page']}   # frames that run on to another page

PAGES = []; WEB = '--book' not in sys.argv; FR = {}
for p in D:
    n = p['page']; note = RUN.setdefault(NOTES.get(n, n), [n, 0]); F = []
    for o in sorted((o for o in p['items'] if not o['m'] and o['t'] == 'TextFrame' and o.get('lines') and o['lines'][0]['c'] not in ('AK', 'KK') and (o['b'][0] < 800 or n in ('14', '15'))), key=lambda o: (o['b'][0], o['b'][1])):
        F += frame(o, n, note)
    if n in IMG:
        for k, o in enumerate([o for o in p['items'] if o['t'] == 'Rectangle']):
            b = o['b']; b = [b[0], max(b[1], 0), min(b[2], 806), b[3]]
            CROPS = globals().setdefault('CROP', []); name = f'p{n}{"ab"[k] if n == "49" else ""}'; CROPS.append((name, IMG[n], b)); EXT.setdefault(n, []).append((b[0], b[2]))
            F.append(((0, b[0], b[1]), f'<img class="f" style="--fx:{f1(b[1])};--fy:{f1(b[0])};--fw:{f1(b[3]-b[1])}" src="img/{name}.webp" width="{round((b[3]-b[1])*5)}" height="{round((b[2]-b[0])*5)}" loading="lazy" decoding="async" alt="{ALT[n]}">'))
    for m, name, _, b in PICS:
        if m == n:
            EXT.setdefault(n, []).append((b[0], b[2]))
            F.append(((0, round(b[0]), b[1]), f'<img class="f" style="--fx:{f1(b[1])};--fy:{f1(b[0])};--fw:{f1(b[3]-b[1])}" src="img/{name}.webp" width="{round((b[3]-b[1])*5)}" height="{round((b[2]-b[0])*5)}" loading="lazy" decoding="async" alt="{ALT[n]}">'))
    for o in p['items']:
        if o['t'] == 'EndnoteTextFrame': F += frame(o, n, [n, 0], 'note')
    X = [(h, *e) for (k, h), e in sorted(zip(F, EXT[n]), key=lambda x: x[0][0])]   # with the height each takes, for the web layout
    F.sort(key=lambda x: x[0])
    cap = ''
    place = lambda a, b: 'right:calc(' + f1(595.28 - b) + '*var(--u))' if a > 400 else 'left:calc(' + f1(a) + '*var(--u))'
    if n in ('51', '52'):   # captions that sit in the folio line stay; folios go
        cap = '<div class="cap">' + ''.join(f'<span style="{place(a, b)}">{esc(t)}</span>' for a, b, t in folio[n]) + '</div>'
        EXT[n].append((820, 830))
    if n in TRANSLATIONS:
        F.insert(1, (0, f'<nav class="f langs" style="--fx:28.35;--fy:{LANG_Y[n]};--fw:260" aria-label="Translations">' + ' '.join(f'<a href="#{i}" lang="{l}">{t}</a>' for i, l, t in TRANSLATIONS[n]) + '</nav>'))
    if n == '7':   # the printed contents are links here
        for t, to in TOC: F = [(k, re.sub('>' + re.escape(t).replace('\u2002', r'\s+') + r'\s*<', lambda m: f'><a href="#{to}">{m[0][1:-1].strip()}</a><', h, count=1)) for k, h in F]
    if WEB:
        new = {m[1]: h for _, h in F if (m := re.search(r'id="f([\d-]+)"', h))}
        FR[n] = [(new.get((re.search(r'id="f([\d-]+)"', h) or [0, 0])[1], h), *e) for h, *e in X] + [(h, 0, 0) for _, h in F if h.startswith('<nav')] + [(cap, 0, 0)] * bool(cap)
    a = min(e[0] for e in EXT[n]); b = max(e[1] for e in EXT[n])
    PAGES.append(f'<section class="pg" id="p{n}" style="--top:{f1(a)};--h:{f1(b - a + GAP)}">\n' + '\n'.join(x[1] for x in F) + cap + '\n</section>')
if WEB: PAGES = flow(FR, dict(zip(FR, PAGES)), pixels)
assert SAID == set(WHO), set(WHO) - SAID

# on a phone, a frame that stands beside its place in the text moves to it: frame, a word it belongs to, what follows that word's block
BODY = '\n\n'.join(PAGES)
for f, word, tag in (('f19117', 'На троне вечный', '<p'), ('f2079', 'three decades later', '<p'), ('f2202', 'img/p21a.webp', '<img'), ('f2226', 'img/p21b.webp', '<img')) * (not WEB):
    assert BODY.count(word) == 1 and BODY.count(f'id="{f}"') == 1, (f, word)
    i = BODY.rindex(tag, 0, BODY.index(word)); BODY = BODY[:i] + f'{tag} id="by-{f}"' + BODY[i + len(tag):]
    BODY = BODY.replace(f'id="{f}"', f'id="{f}" data-after="by-{f}"')
json.dump(TARGET, open(f'{src}/target.json', 'w'))
print('''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>Script Parity as a Design Condition</title>
<link rel="preload" href="fonts/zerko-medium.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="style.css">
</head>
<body>
''' + NAV + '''
<main>
''' + BODY + '\n</main>\n<aside id="note" aria-live="polite" hidden></aside>\n<script src="essay.js"></script>\n</body>\n</html>')
