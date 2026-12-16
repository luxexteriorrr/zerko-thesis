"""index.html, the live page, from data/book.html (what build.py makes): python3 tools/columns.py. Three columns on a desktop: each chapter gets one title that stays on screen, and the contents page becomes the menu."""
import hashlib, re, pathlib
from method import square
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
# phones: the abstract and the credits are on the opening screen, so it comes first and the prologue's link goes to the poem; the translated passage is left out
for x, y in (('<li class="i0"><a href="#p1">', '<li class="i0 ph"><a href="#open">Abstract</a></li>\n<li class="i0 ph"><a href="#p2">Prologue</a></li>\n<li class="i0 noph"><a href="#p1">'), ('<li class="i0"><a href="#p5">', '<li class="i0 noph"><a href="#p5">'), ('<li class="i1 dim"><a href="#p55">', '<li class="i1 dim noph"><a href="#p55">')):
    assert toc.count(x) == 1; toc = toc.replace(x, y)
toc += '<li class="i1 dim"><a href="#p65">In Conversation With Anna Khorash</a></li>\n<li class="i1 dim"><a href="#p70">Language Coverage</a></li>\n<li class="i0 ph"><a href="#colophon">Colophon</a></li>\n'

# translations that take their original's place: its own language first, then the sections that hold the others
NAME = {'en': 'English', 'ru': 'Русский', 'de': 'Deutsch'}
SWAP = {'p2': {'ru': 'p2', 'en': 'p63'}, 'p12': {'en': 'p12', 'ru': 'p13'}, 'p30': {'en': 'p30', 'ru': 'p56', 'de': 'p57'}}
by_id = {m[1]: s for s in secs if (m := re.search(r'<section[^>]* id="(p\d+)"', s))}

TITLE = re.compile(r'<(div|nav)( id="[^"]*")? class="side (?!verse|fnote)([^"]*)"(.*?)</\1>\n?', re.S)
ALONE = ('id="p58"', 'id="p63"')   # out of the book's order: they do not belong to the title before them
# phones: an opening screen with the abstract, without its keywords, the figure of the book's cover over it, and who made it; the rest of the credits close the page
para = lambda i: re.findall(r'<p[ >].*?</p>', TITLE.sub('', by_id[i]), re.S)
made, about = para('p1'), para('p5'); assert len(made) == 10 and len(about) == 8
OPEN = '<section class="f run w500 s9 ph" id="open">\n' + '\n'.join(about[:3]) + '\n<img src="img/cover-figure.svg" width="1422" height="637" alt="">\n<div class="made">' + '\n'.join(made[:4]).replace('Written and designed by ', '') + '</div>\n</section>'
OWN = '<div class="side own w700 s9-6 ph"><p><span class="l">%s</span></p></div>\n'
COLOPHON = '<section class="f run w500 s9 ph" id="colophon">\n' + OWN % 'Colophon' + '\n'.join(made[4:]) + '\n</section>'
# phones: each figure's number stands in brackets above it, so its caption does without
LAB = '<div class="lab w500 s7-5 t65 ph"><p><span class="l">[ %s ]</span></p></div>'
FIGS = {'p14': ['Plate A', 'Plate B'], 'fig1-1': [], 'fig1-2': [], 'fig1-3': ['1.3a', '1.3b'], 'fig1-4': '1.4', 'fig1-5': '1.5', 'fig1-6': '1.6', 'fig1-7': '1.7', 'p31': ['2.0a']}
def figure(s, labs):
    if labs == '1.7': x = '<p class="gap"><span class="l c" style="--y:9.38">Full run in'; assert s.count(x) == 1; s = s.replace(x, x.replace('gap', 'gap noph'))
    if labs == ['2.0a']: s = s.replace('class="lab ', 'class="noph lab ', 1)   # the book's own label there is [ 1 ]
    if isinstance(labs, str): s = s.replace('\n</section>', '\n' + LAB % labs + '\n</section>')
    else:
        it = iter(labs); s = re.sub(r'(<img)', lambda m: LAB % next(it) + m[1], s) if labs else s
    s = s.replace('<div class="wide w500', '<div class="noph wide w500')   # plate B's caption repeats A's
    s, n = re.subn(r'(<span class="l[^"]*">)((?:Fig\.? \d\.\d\w?|Plate [AB])\.?(?: [–—])? ?)', r'\1<span class="noph">\2</span>', s); assert n == (2 if labs[:1] == ['Plate A'] else 1), labs
    return s

# figures drawn for the page: the paragraph each follows, by its first words, its number, the words under it, and its pictures (file, width, height, what it shows, its own words)
def ill(no, cap, *pics, one=''):
    pics = ''.join(f'<div{one}><img src="img/{f}.svg" width="{w}" height="{h}" loading="lazy" alt="{alt}">{"".join(f"<p>{x}</p>" for x in own)}</div>' for f, w, h, alt, *own in pics)
    return f'<figure class="fg">{LAB % no}<div class="ill">{pics}</div>{figcap(no, cap)}</figure>'
figcap = lambda no, cap: f'<figcaption><span class="noph">Fig {no}. </span>{cap}</figcaption>'
NN = lambda name, file, d: (f'nn-{file}', 460, 516, f'Latin n over Cyrillic н in {name}', f'{name} <span>{d}</span>')
LETTERS = {
    'p42': [('>Unique', ill('2.3a', 'The closer to the centre, the more the two scripts share.', ('rings', 600, 600, 'The letters of Latin and Cyrillic in one circle: identical at the centre, similar around it, unique outside; Latin on the left, Cyrillic on the right')))],
    'p48': [('>Weight refers', ill('2.5', 'Cyrillic л in Pragmatica: the diagonal 82, the stem 88.', ('l-pragmatica', 474, 513, 'Cyrillic л in Pragmatica'), one=' class="one"')),
            ('>Proportion is', ill('2.6', 'Latin n and Cyrillic н overlaid. The number: how much wider н is.', NN('Pragmatica', 'pragmatica', '−2'), NN('Europa Prima', 'europa', '+3'), NN('GT Eesti', 'eesti', '+11'), NN('Zerko', 'zerko', '−1'))),
            ('>Featural', ill('2.7', 'GT Eesti Display: one cut through both scripts.', ('cuts-eesti', 1816, 893, 'з, c, s, j and t in GT Eesti Display')))],
    'p54': [('>Following Walter', ill('2.8', 'The space between letters in Latin and Cyrillic, sharp to blurred.', ('space', 1000, 920, 'The space between letters in Latin and Cyrillic, sharp to blurred')))]}

out, open_ = [OPEN], False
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
    if 'id="fig1-7"' in s:   # each cover's line from the list, in its order, also goes under the cover
        line = re.compile(r'<p>(<span class="l c">(Technical Aesthetics [^<]*)</span></p>)')
        names = [m[2] for m in line.finditer(s)]; assert len(names) == s.count('<img') == 17
        s = line.sub(r'<p class="cut">\1', s)
        s = re.sub(r'(<img[^>]*>)', lambda m: m[1] + '<span class="under"><span>Technical Aesthetics </span>' + names.pop(0).removeprefix('Technical Aesthetics ') + '</span>', s)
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
    for start, pics in LETTERS.get((re.search(r'id="(\w+)"', s) or [0, ''])[1], ()):   # the letter figures follow the paragraph that speaks of them
        i = s.index(start); j = s.index('</p>', i) + 4; s = s[:j] + '\n' + pics + s[j:]
    if 'id="p55"' in s:   # the translated passage of 2.4 stands beside its English, repeated here without its notes
        en = re.sub(r'<span class="side fnote[^>]*>(?:\s*<span[^>]*>(?:(?!</?span).)*</span>)*\s*</span>|<a class="fn".*?</a>', '', by_id['p54'], flags=re.S)
        en = en[en.index('Anna Khorash supports'):en.index('All four sit inside')]
        en = '<p><span class="l j">' + en[:en.rindex('</p>') + 4]
        assert 'fnote' not in en and en.count('<span') == en.count('</span>') and en.count('<p') == en.count('</p>') == 4
        s = '<div class="two">\n<section class="f run w500 s9 alt" lang="en" id="p55-en" style="--l:12">\n' + en + '\n</section>\n' + s + '\n</div>'
    if 'The state verdict was exact' in s: s = s.replace('<section ', '<section id="verdict" ', 1)
    if 'What set the bootleg apart' in s: s = s.replace('<section ', '<section data-after="verdict" ', 1)   # on phones it goes on from there, not between two figures
    if 'id="p11"' in s: s = f'<section id="method">{LAB % "0.1"}{square()}{figcap("0.1", "The method in nine stages. Drawing and proofing repeat.")}</section>'   # the book's list of stages, drawn
    if 'id="p59"' in s: s, n = re.subn(r'Exiting the Universality Castle', '<span class="ph">3\u2002</span>Exiting the Universality Castle', s, count=1); assert n == 1
    if 'id="p72"' in s: s = COLOPHON + '\n' + s   # before "The end!"
    if (f := re.search(r'id="([^"]*)"', s)) and f[1] in FIGS: s = figure(s, FIGS[f[1]])
    k = s.rfind('class="side fnote')   # the last note, if it belongs to the last paragraph
    if k > s.rfind('<p'): s = s[:k] + 'class="side fnote end' + s[k + 17:]
    out.append(s)
    for l, i in (SWAP[me].items() if titles and me in SWAP else ()):   # set as the original is; phones keep the translations where the book has them
        if i == me:
            out[-1] = s.replace('<section ', f'<section data-l="{l}" ', 1)
            if me == 'p2': out[-1] = out[-1].replace('>\n', '>\n' + OWN % 'Prologue', 1)
            continue
        t = re.sub(r' id="[^"]*"', '', by_id[i][by_id[i].index('>') + 1:]).replace('w900', 'w700')
        t = TITLE.sub(lambda m: m[0].replace('class="side ', 'class="side own ', 1), t)
        out.append(f'<section class="f run w500 s9 alt" data-l="{l}" lang="{l}" id="{me}-{l}" style="--l:12">{t}')
if open_: out.append('</div>')
# after 2.4 the Russian and German of 2.1 face each other, as in the book: one chapter, both titles in the left column
body, n = re.subn(r'(</div></div>)\n\n(<section[^>]* id="p56".*?</section>)\n\n</div>\n\n<div class="ch"><div class="ct"><div class="cb run">(.*?)</div></div>\n\n(<section[^>]* id="p57".*?</section>)',
                  r'\3\1\n\n<div class="two">\n\2\n\n\4\n</div>', '\n\n'.join(out), flags=re.S); assert n == 1
head, n = re.subn(r'  <ul>.*?</ul>', lambda m: '  <div class="toc"><p>Table of Contents</p><ul>\n' + toc + '</ul></div>', h[:a], count=1, flags=re.S); assert n == 1
# phones: 1 and 1.1 stand together over the chapter's prologue, 2 and 2.1 over its preface
body, n = re.subn(r'(<div id="f1568"[^>]*>)<p>(.*?</p>)', r'\1<p class="noph">\2<p class="ph"><span class="l">1 The Tool Makes The Letter</span></p><p class="tab ph"><span class="l">1.1 Imperial Decree</span></p>', body); assert n == 1
x = 'Cyrillic In The Contemporary</span></p></div></div></div>\n\n<section class="pg" id="p28"'; assert body.count(x) == 1
body = body.replace(x, x.replace('</p>', '</p><p class="tab ph"><span class="l">2.1 Beyond Moscow</span></p>', 1))
x = 'знал это сам..…»'; assert body.count(x) == 1; body = body.replace(x, 'знал это сам»')   # the poem ends without its dots
# phones: one space after every title's number, and none of the book's hair spaces before a note's number
body = re.sub(r'(<span class="l"[^>]*>\d(?:\.\d)?)([ \xa0])(?=The Tool|Imperial|Soviet G|Cyrillic In|Beyond M|Letters up|Sameness|Reading)', '\\1<span class="noph">\\2</span><span class="ph">\u2002</span>', body)
body = body.replace('\u200a', '<span class="noph">\u200a</span>')
page = head + '\n' + body + '\n' + h[z:]
# a file's address changes with its content, so a phone never sets the new page with the styles it saved: run this after every change to them
for f in ('style.css', 'columns.css', 'essay.js'):
    assert page.count(f'"{f}"') == 1; page = page.replace(f'"{f}"', f'"{f}?{hashlib.md5((R / f).read_bytes()).hexdigest()[:8]}"')
(R / 'index.html').write_text(page)
