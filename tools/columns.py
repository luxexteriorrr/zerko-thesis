"""index.html, the live page, from data/book.html (what build.py makes): python3 tools/columns.py. Three columns on a desktop: each chapter gets one title that stays on screen, and the contents page becomes the menu."""
import re, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
h = (R / 'tools/data/book.html').read_text()
h = h.replace('<link rel="stylesheet" href="style.css">', '<link rel="stylesheet" href="style.css">\n<link rel="stylesheet" href="columns.css">', 1)
h = h.replace('<script src="essay.js"></script>', '<script src="essay.js"></script>\n<script src="columns.js"></script>', 1)
# the cover itself says 1976
x = 'Technical Aesthetics 5–6/1975<'; assert h.count(x) == 1; h = h.replace(x, 'Technical Aesthetics 5–6/1976.<')

# the two alphabets of fig. 1.5 stand side by side in the columns, one above the other on phones
for x, y in (('Top: Cyrillic', 'Left'), ('Bottom: Zhurnalnaya', 'Right')):
    w = x.split(':')[0]; assert h.count(x) == 1
    h = h.replace(x, f'<span class="cut">{w}</span><span class="wide">{y}</span>' + x[len(w):])

# wording that points at pages the columns leave out; phones still have it
for x in (' The facing</span>', r'page reproduces the approach as a diagrammatic sketch\.</span>',
          r' \(figure</span>', r'(?<=>)2\.2-3\)', r' \(рис\. 2\.2–3\)', r' \(Abbildung 2\.2-3\)',
          ' The spreads that follow  introduce Zerko, present</span>', r'extended character set and the full list of languages it covers\.</span>',
          r' На</span>(?= <span class="l j">следующих)', r'следующих страницах представлены расширенный набор знаков</span>', r'Zerko и полный список поддерживаемых им языков\.</span>',
          ' With both tightened,</span>', r'scripts appear closer\. Russian and German translation of 2\.1 illus</span>', r'trates such on the following spread\.</span>',
          r' Die folgenden Seiten zeigen den erweiterten Zeichensatz von Zerko</span>', r'sowie die vollständige Liste der abgedeckten Sprachen\.</span>'):
    h, n = re.subn(x, r'<span class="cut">\g<0></span>', h); assert n == 1, x
h = h.replace(' (figure</span></span> ', ' (figure </span></span>', 1)   # the space goes with it

a, z = h.index('<main>') + 6, h.index('</main>')
secs = re.findall(r'<section .*?</section>', h[a:z], flags=re.S)
assert re.sub(r'\s', '', ''.join(secs)) == re.sub(r'\s', '', h[a:z]), 'something stands between the sections'

# the contents page becomes the menu; the two parts of the appendix keep their own links under it
p7 = next(s for s in secs if 'id="p7"' in s)
toc = ''
for tab, href, name in re.findall(r'<p( class="tab")?><span class="l"[^>]*>(?:<span class="t65">)?<a href="(#p\d+)">(.*?)</a>', p7):
    if href in ('#p7', '#p32'): continue   # itself, and the overview, which is cut
    grey = f'<span class="t65"><a href="{href}">' in p7
    toc += f'<li class="{"i1" if tab else "i0"}{" dim" if grey else ""}"><a href="{href}">{name}</a></li>\n'
assert toc.count('<li') == p7.count('<a ') - 2 == 21
toc += '<li class="i1 dim"><a href="#p65">In Conversation With Anna Khorash</a></li>\n<li class="i1 dim"><a href="#p70">Language Coverage</a></li>\n'

# translations that take their original's place: its own language first, then the sections that hold the others
NAME = {'en': 'English', 'ru': 'Русский', 'de': 'Deutsch'}
SWAP = {'p2': {'ru': 'p2', 'en': 'p63'}, 'p12': {'en': 'p12', 'ru': 'p13'}, 'p30': {'en': 'p30', 'ru': 'p56', 'de': 'p57'}}
by_id = {m[1]: s for s in secs if (m := re.search(r'<section[^>]* id="(p\d+)"', s))}

TITLE = re.compile(r'<(div|nav)( id="[^"]*")? class="side (?!verse|fnote)([^"]*)"(.*?)</\1>\n?', re.S)
ALONE = ('id="p58"', 'id="p63"')   # out of the book's order: they do not belong to the title before them
out, open_ = [], False
for s in secs:
    titles = list(TITLE.finditer(s)) if 'run' in s.split('>')[0] else []
    if (titles or any(i in s for i in ALONE)) and open_: out.append('</div>'); open_ = False
    if titles:
        copy = ''.join(f'<{m[1]} class="side {m[3]}"{m[4]}</{m[1]}>' for m in titles)
        me = re.search(r'id="(\w+)"', s)[1]
        if me in SWAP:
            names = lambda i: ''.join(m[0] for m in TITLE.finditer(by_id[i]) if 'langs' not in m[0]).replace('w900', 'w700')
            if all(map(names, SWAP[me].values())): copy = ''.join(names(i).replace('<div ', f'<div data-l="{l}" ', 1) for l, i in SWAP[me].items())
            else: copy = names(me)   # no translated title: the original's stays
            copy = re.sub(r' id="[^"]*"', '', copy)
            copy += '<nav class="side langs" style="--s:7.5;--l:9.38" aria-label="Language">' + ' '.join(
                f'<button type="button" lang="{l}" value="{l}" aria-pressed="{str(i == me).lower()}">{NAME[l]}</button>' for l, i in SWAP[me].items()) + '</nav>'
        out.append(f'<div class="ch"><div class="ct"><div class="cb run">{copy}</div></div>'); open_ = True
        s = TITLE.sub(lambda m: m[0].replace('class="side ', 'class="side own ', 1), s)
    if 'id="p1"' in s: s = s.replace('<p>', '<h1>Script Parity as a Design Condition</h1>\n<p>', 1)   # phones have no room for it in the bar
    if 'id="fig1-7"' in s:   # each cover's line from the list, in its order, also goes under the cover
        line = re.compile(r'<p>(<span class="l c">(Technical Aesthetics [^<]*)</span></p>)')
        names = [m[2] for m in line.finditer(s)]; assert len(names) == s.count('<img') == 17
        s = line.sub(r'<p class="cut">\1', s)
        s = re.sub(r'(<img[^>]*>)', lambda m: m[1] + f'<span class="under">{names.pop(0)}</span>', s)
    if 'id="p14"' in s:   # plates A and B make one pair in the columns: B's caption and picture also go into A's section
        b = by_id['p15']
        s = s.replace('</div></div>\n<div class="pics">', '</div>' + re.search(r'<div class="caption">(.*?)</div>\n<div class="pics">', b, re.S)[1].replace('class="', 'class="wide ', 1) + '</div>\n<div class="pics">', 1)
        s = s.replace('</div>\n</section>', re.search(r'<div class="pic".*?</div>\n', b, re.S)[0].replace('class="', 'class="wide ', 1) + '</div>\n</section>', 1)
    if 'id="p28"' in s:   # the paragraph's four languages in one block, English first, under the chapter's own title; phones keep the book's two pages
        if open_: out.append('</div>')
        out.append('<div class="ch"><div class="ct"><div class="cb run"><div class="side w700 s9-6" style="--l:12"><p><span class="l">2 Cyrillic In The Contemporary</span></p></div></div></div>'); open_ = True
        text = lambda sec: re.findall(r'<div id="f\d+" class="f w700 s20.*?</div>\n', sec, re.S)
        named = lambda f, l, name: f.replace('<div ', f'<div lang="{l}" ', 1).replace('><p', f'><p class="lang"><span>{name}</span></p><p', 1)
        (de, uk), (en, bg) = text(s), text(by_id['p29'])
        for f, l, name in ((de, 'de', 'German'), (uk, 'uk', 'Ukrainian')): s = s.replace(f, named(f, l, name))
        s = s.replace('</section>', ''.join(re.sub(r' id="f\d+" class="', ' class="wide ', named(f, l, name)) for f, l, name in ((en, 'en', 'English'), (bg, 'bg', 'Bulgarian'))) + '</section>')
    if 'id="p55"' in s:   # the translated passage of 2.4 stands beside its English, repeated here without its notes
        en = re.sub(r'<span class="side fnote[^>]*>(?:\s*<span[^>]*>(?:(?!</?span).)*</span>)*\s*</span>|<a class="fn".*?</a>', '', by_id['p54'], flags=re.S)
        en = en[en.index('Anna Khorash supports'):en.index('All four sit inside')]
        en = '<p><span class="l j">' + en[:en.rindex('</p>') + 4]
        assert 'fnote' not in en and en.count('<span') == en.count('</span>') and en.count('<p') == en.count('</p>') == 4
        s = '<div class="two">\n<section class="f run w500 s9 alt" lang="en" id="p55-en" style="--l:12">\n' + en + '\n</section>\n' + s + '\n</div>'
    k = s.rfind('class="side fnote')   # the last note, if it belongs to the last paragraph
    if k > s.rfind('<p'): s = s[:k] + 'class="side fnote end' + s[k + 17:]
    out.append(s)
    for l, i in (SWAP[me].items() if titles and me in SWAP else ()):   # set as the original is; phones keep the translations where the book has them
        if i == me: out[-1] = s.replace('<section ', f'<section data-l="{l}" ', 1); continue
        t = re.sub(r' id="[^"]*"', '', by_id[i][by_id[i].index('>') + 1:]).replace('w900', 'w700')
        t = TITLE.sub(lambda m: m[0].replace('class="side ', 'class="side own ', 1), t)
        out.append(f'<section class="f run w500 s9 alt" data-l="{l}" lang="{l}" id="{me}-{l}" style="--l:12">{t}')
if open_: out.append('</div>')
# after 2.4 the Russian and German of 2.1 face each other, as in the book: one chapter, both titles in the left column
body, n = re.subn(r'(</div></div>)\n\n(<section[^>]* id="p56".*?</section>)\n\n</div>\n\n<div class="ch"><div class="ct"><div class="cb run">(.*?)</div></div>\n\n(<section[^>]* id="p57".*?</section>)',
                  r'\3\1\n\n<div class="two">\n\2\n\n\4\n</div>', '\n\n'.join(out), flags=re.S); assert n == 1
head = h[:a].replace('  <ul>', '  <div class="toc"><p>Table of Contents</p><ul>\n' + toc + '</ul></div>\n  <ul class="old">', 1)
(R / 'index.html').write_text(head + '\n' + body + '\n' + h[z:])
