"""The thesis on the web, one reading column in the setting of 2.3: titles, notes, captions and labels on the left, text and pictures from one edge on the right.
The text is wider than in the book, so the browser breaks its lines; only breaks marked br are kept. Display pages stay as they are in the book."""
import re
# what stands where, in order. A bare number: that page as it is in the book. 'fig': pictures with their captions. Else a section: page, left column, text frames
ORDER = [('1', '', '745'), ('2', 'nav', '776 800'), ('5', '831', '855 879'), ('7', '1014', '19819'), ('8', '1093', '1045 1142 1166'), '9', ('10', '1197', '1222'), '11',
    ('12', '1568 nav', '1520'), ('13', '', '20539'), 'fig14', 'fig15', ('16', '1780', '1732 19090 19094 1804'), ('20', '2104', '2129 2321 2369 2393'), '28', '29',
    ('30', '2849 nav', '2899 2947 2971 2995 3019 3043 3067'), 'fig31', '32', '33', '34', '35', '36', '37', '38', '39', '40', '41', ('42', '4194', '4218'), '43', 'fig44', 'fig45', '46', '47',
    ('48', '4588', '4613 4996 4637 4661 4685 4709 4733 4757 4781 4805 4829 4853 4877'), 'fig49', '50', 'fig51', 'fig52', '53', ('54', '5591 nav', '5566 19013 18545 19018 19022'), ('55', '', '18240 19538 19544'),
    ('56', '', '3183'), ('57', '', '3207'), 'fig58', ('59', '6119', '6095 6143 6167 6191'), ('61', '6270', '6246'), ('62', '6301', '6326 6351'), ('63', '', '6382 6406'), ('64', '6461', '6437'),
    ('65', '6757 6781', '6805 6829 7189 7220 7484 7838'), ('70', '8311 8336', '8287'), ('71', '8360', '8410'), ('71b', '8385', '8434'), '72']
HANG = {'1142', '2947', '2995', '3043', '4661', '4709', '4757', '4805', '4853'}   # paragraphs whose first line starts at the left column, like a small heading: the question, the typefaces, the five kinds of sameness
LEAD = {'4613'}                                         # the large opening, across both columns
APART = {'800', '879', '6351-0', '6406', '6829-0'}       # frames that start after a blank line
RAGGED = {'62'}                                         # full of web addresses, which justified lines would stretch
HEADED = {'56', '57'}                                   # their first two paragraphs are the title
LINES = {'7'}                                           # sections that keep their lines: the contents
SHIFT = {'11': ('1319', '1294')}                        # frames on display pages that move to the text's edge with everything else
AFTER = {'На троне вечный': ['1.1'], 'By 1902': ['1.2'], 'three decades later': ['q'], 'The state verdict': ['1.3', '1.4'], 'Soviet Helvetica used': ['1.5'], 'Zhukov was right': ['1.6'], 'where the next chapter begins': ['1.7']}
BELOW = {'На троне вечный': '19117'}                          # the English verse: after the Russian on a phone, level with it on a desktop
# pictures stand on the text's left edge; what is said about them is in the left column.
# name: captions, [(picture, its small label)], how they stand
FIGS = {'1.1': (['1838'], [('p17t', '1862')], ''), '1.2': (['1940', '19225'], [('p18a', '2000'), ('p18b', '2024'), ('p19', '2048')], ''),
        '1.3': (['2178', '2202', '2226'], [('p21a', ''), ('p21b', '')], 'pair'), '1.4': (['2267'], [('p22t', ''), ('p23a', ''), ('p23b', '')], ''),
        '1.5': (['2429'], [('p25at', ''), ('p25bt', '')], ''), '1.6': (['11288'], [('p24a', ''), ('p24b', '')], 'close'),
        '1.7': (['2583'], [(f'p{n}t', '') for n in ['26' + c for c in 'abcdefghi'] + ['27' + c for c in 'abcdefgh']], 'covers'),
        '14': (['19877'], [('p14', '')], ''), '15': (['19848'], [('p15', '')], ''), '31': (['2874'], [('p31', '3103')], ''), '44': (['4449', '4297', '4322'], [('p44', '')], ''), '45': (['4474'], [('p45', '')], ''),
        '49': (['4922', '4947'], [('p49b', ''), ('p49a', '')], ''), '51': (['cap51'], [('p51', '')], ''), '52': (['cap52'], [('p52', '')], ''), '58': ([], [('p58', '')], '')}

def flow(FR, PAGE, size):
    """FR: page -> [(html, top, bottom)] as build.py made them; PAGE: page -> its finished section; size: picture -> its pixels; returns the sections of the web version"""
    at = {}
    for n, fs in FR.items():
        for h, a, b in fs:
            m = re.search(r'^<\w+ id="f([\d-]+)"', h) or re.search(r'^<img.*? src="img/(\w+)\.webp', h)
            at[m[1] if m else ('cap' if 'class="cap"' in h else 'nav') + n] = (n, h, a, b)
    inner = lambda h: re.sub(r'^<(\w+)[^>]*>|</\w+>$', '', h)
    look = lambda h: ' '.join(c for c in re.search(r'class="([^"]*)"', h)[1].split() if c not in ('f', 'note', 'chain', 'rot'))
    lead = lambda h: re.search(r'--l:[\d.]+', h)[0]
    notes = {}; done = set()
    def take(k): done.add(k); return at[k][1]
    for k, (n, h, *_) in at.items():
        if h.startswith('<aside'):
            take(k)
            for i, t in re.findall(r'<p[^>]* id="(n[\d-]+)"[^>]*>(.*?)</p>', h, re.S): notes[i] = f'<span class="side fnote {look(h)}" id="{i}" style="{lead(h)}">{t}</span>'
    left = set(notes); used = set()
    def side(k):
        h = take(k)
        if h.startswith('<nav'): return re.sub(r'class="f langs" style="[^"]*"', 'class="side langs" style="--s:7.5;--l:9.38"', h)
        return f'<div id="f{k}" class="side {look(h)}" style="{re.search(r"--l:[^\"]*", h)[0]}">{inner(h)}</div>'
    def fig(name):
        caps, pics, how = FIGS[name]; H = ''
        for p, lab in pics:
            o = take(p if p in at else p[:-1])
            w, h = size(p) if p not in at else [int(re.search(f' {k}="(\\d+)"', o)[1]) for k in ('width', 'height')]
            t = f'<div class="lab {look(at[lab][1])}" style="{lead(at[lab][1])}">{inner(take(lab))}</div>' if lab else ''
            H += f'<div class="pic" style="--r:{w / h:.4f}">{t}<img src="img/{p}.webp" width="{w}" height="{h}" loading="lazy" decoding="async" alt="{re.search(r"alt=.([^\"]*)", o)[1]}"></div>\n'
        c = ''
        for k in caps:
            h = take(k)
            c += f'<div class="{look(h)}" style="{lead(h)}">{inner(h)}</div>' if k[0] != 'c' else '<div class="w500">' + re.sub(r'<span[^>]*>', '<p>', inner(h)).replace('</span>', '</p>') + '</div>'
        return f'<section class="f figs {how}" id="{"fig" + name.replace(".", "-") if "." in name else "p" + name}" style="--ps:12px;--pl:15px">\n<div class="caption">{c}</div>\n<div class="pics">\n{H}</div>\n</section>'
    out = []
    for item in ORDER:
        if isinstance(item, str):
            if item[:3] == 'fig': out.append(fig(item[3:])); continue
            h = PAGE[item]; done |= {k for k, v in at.items() if v[0] == item}
            for k in SHIFT.get(item, ()): h, m = re.subn(rf'(id="f{k}"[^>]*--fx:)([\d.]+)', lambda m: f'{m[1]}{float(m[2]) - 96.32:.2f}', h); assert m == 1, k
            out.append(h); continue
        sec, aside, frames = item; n = sec.rstrip('b'); P = []
        frames = [x for k in frames.split() for x in sorted((a for a in at if re.fullmatch(k + r'-\d+', a)), key=lambda a: int(a.split('-')[1])) + [k]]
        for k in frames:
            for p in inner(take(k)).split('\n'):
                m = re.match(r'<p([^>]*)>(.*)</p>$', p, re.S); c = (re.search(r'class="([^"]*)"', m[1]) or ['', ''])[1].split(); body = re.sub(r'--y:[-\d.]+;?', '', m[2]).replace(' style=""', '')
                if 'cont' in c and P: P[-1][1] += body; continue
                attr = re.sub(r' class="[^"]*"', '', m[1]); c = [x for x in c if x not in ('open', 'cont')] + ['hang'] * (k in HANG) + ['lead'] * (k in LEAD) + ['gap'] * (k in APART and p == inner(at[k][1]).split('\n')[0] and 'gap' not in c) + (['small'] if 's8' in look(at[k][1]).split() and 's9' in look(at[frames[0]][1]).split() else [])
                P.append([attr + (f' class="{" ".join(c)}"' if c else ''), body, set(c)])
        f0 = next(k for k in frames if k not in LEAD); base = look(at[f0][1]); st = re.search(r'--l:[^"]*', at[f0][1])[0]
        new = lambda i='': f'<section class="f run{" lines" * (sec in LINES)}{" ragged" * (sec in RAGGED)} {base}"{i} style="{st}">'
        s = [new(f' id="p{sec}"')] + [side(k if k != 'nav' else 'nav' + n) for k in aside.split()]; wait = ''
        if sec in HEADED: s.append(f'<div class="side w700 s9-6" style="--l:12;--ps:16px;--pl:21px">' + '\n'.join(f'<p{a}>{b.rstrip()}</p>' for a, b, _ in P[:2]) + '</div>'); P = P[2:]
        for attr, body, c in P:
            t = re.sub('<[^>]+>', '', body); go = []; body = wait + body; wait = ''
            body = re.sub(r'(?<=\w)</i></span><span class="l[^"]*"[^>]*><i>(?=\w)', '', body)   # a slanted word the book split over two lines
            for i in re.findall(r'class="fn"[^>]*href="#(n[\d-]+)"', body):
                left.discard(i)
                if 'lead' in c: wait += notes[i]; continue   # the opening covers the left column
                e = body.index(f'href="#{i}"')   # before the word that carries the number, outside any <i>, so the note lands on that line
                j = max([m.end() for m in re.finditer(r'\s(?![^<>]*>)', body) if m.end() < e and body.count('<i>', 0, m.start()) == body.count('</i>', 0, m.start())], default=0)
                low = 'hang' in c and len(re.sub('<span class="side.*?</span>|<[^>]+>|<[^>]*$', '', body[:e])) < 140   # its line runs across the left column
                body = body[:j] + (notes[i].replace('fnote', 'fnote low', 1) if low else notes[i]) + body[j:]
            s.append(f'<p{attr}>{body.rstrip()}</p>')
            if sec not in ('16', '20'): continue
            for w, k in BELOW.items():
                if w in t: used.add(w); s.append(side(k).replace('class="side', 'class="side verse', 1))
            for w, ks in AFTER.items():
                if w in t: used.add(w); go += ks
            if go:
                s.append('</section>'); out.append('\n'.join(s)); s = [new()]
                for k in go:
                    if k == 'q': h = take('2079'); a, b = at['2079'][2:]; out.append(f'<section class="pg quote" style="--top:{a:.2f};--h:{b - a:.2f}">\n{h}\n</section>')
                    else: out.append(fig(k))
        assert not wait
        if len(s) > 1: s.append('</section>'); out.append('\n'.join(s))
    assert not left, left
    assert used == set(AFTER) | set(BELOW), (set(AFTER) | set(BELOW)) - used
    assert done == set(at), set(at) - done
    return out
