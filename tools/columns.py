"""The two live pages, from data/book.html (what build.py makes): python3 tools/columns.py. index.html is the opening: the cover's figure, the abstract and the introduction, in colour; thesis.html is the rest. Three columns on a desktop: each chapter gets one title that stays on screen, and the contents page becomes the menu."""
import hashlib, re, pathlib
from method import square, sun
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
for x in (r' \(figure</span>', r'(?<=>)2\.2-3\)', r' \(рис\. 2\.2–3\)', r' \(Abbildung 2\.2-3\)',
          ' The spreads that follow  introduce Zerko, present</span>', r'extended character set and the full list of languages it covers\.</span>',
          r' На</span>(?= <span class="l j">следующих)', r'следующих страницах представлены расширенный набор знаков</span>', r'Zerko и полный список поддерживаемых им языков\.</span>',
          ' With both tightened,</span>', r'scripts appear closer\. Russian and German translation of 2\.1 illus</span>', r'trates such on the following spread\.</span>',
          r' Die folgenden Seiten zeigen den erweiterten Zeichensatz von Zerko</span>', r'sowie die vollständige Liste der abgedeckten Sprachen\.</span>'):
    h, n = re.subn(x, r'<span class="cut">\g<0></span>', h); assert n == 1, x
h = h.replace(' (figure</span></span> ', ' (figure </span></span>', 1)   # the space goes with it

a, z = h.index('<main>') + 6, h.index('</main>')
secs = re.findall(r'<section .*?</section>', h[a:z], flags=re.S)
assert re.sub(r'\s', '', ''.join(secs)) == re.sub(r'\s', '', h[a:z]), 'something stands between the sections'

# the contents page becomes the menu, without its grey entries: chapters and their numbered parts only
p7 = next(s for s in secs if 'id="p7"' in s)
toc = ''
for tab, href, name in re.findall(r'<p( class="tab")?><span class="l"[^>]*>(?:<span class="t65">)?<a href="(#p\d+)">(.*?)</a>', p7):
    if href == '#p7' or f'<span class="t65"><a href="{href}">' in p7: continue   # itself, and the grey ones
    toc += f'<li class="{"i1" if tab else "i0"}"><a href="{href}">{name}</a></li>\n'
# in the order of the two pages: the abstract and the introduction open, the prologue starts the thesis
pro = '<li class="i0"><a href="#p1">Prologue</a></li>\n'; met = '<li class="i0"><a href="#p10">'
for x, y in ((pro, ''), (met, pro.replace('#p1', '#p2') + met)):
    assert toc.count(x) == 1; toc = toc.replace(x, y)
x = '<li class="i0"><a href="#p64">Glossary</a></li>\n'; assert toc.count(x) == 1; toc = toc.replace(x, '')   # the glossary is left out
assert toc.count('<li') == 16
# titles in sentence case, as Russian sets them: a capital on the first word and on names
NAMES = ('On methodology', 'The tool makes the letter', 'Imperial decree', 'Soviet grotesk', 'Cyrillic in the contemporary', 'Beyond Moscow', 'Letters up close', 'Sameness and harmonisation', 'Reading the page',
         'Exiting the Universality Castle', 'In conversation with Anna Khorash', 'language coverage', 'Современная кириллица', 'Zerko overview', 'Zerko Latin set', 'Zerko Cyrillic set')
def sentence(t):
    for x in NAMES: t = re.sub(x, x, t, flags=re.I)
    return t
toc = sentence(toc)
toc, n = re.subn(r'>(\d(?:\.\d)?)\.?\s+', r'><span class="tn">\1</span> ', toc); assert n == 9   # the numbers stand in a column, so the titles after them line up

# translations that take their original's place: its own language first, then the sections that hold the others
NAME = {'en': 'English', 'ru': 'Русский', 'de': 'Deutsch'}
SWAP = {'p2': {'ru': 'p2', 'en': 'p63'}, 'p12': {'en': 'p12', 'ru': 'p13'}, 'p30': {'en': 'p30', 'ru': 'p56', 'de': 'p57'}}
by_id = {m[1]: s for s in secs if (m := re.search(r'<section[^>]* id="(p\d+)"', s))}

TITLE = re.compile(r'<(div|nav)( id="[^"]*")? class="side (?!verse|fnote)([^"]*)"(.*?)</\1>\n?', re.S)
ALONE = ('id="p58"', 'id="p63"')   # out of the book's order: they do not belong to the title before them
# the opening screen is set like a cover: who made it, the title and what it is on white, a pink band, then the boy drawn in pencil on the page's grey; the rest of the credits follow it, without a title
para = lambda i: re.findall(r'<p[ >].*?</p>', TITLE.sub('', by_id[i]), re.S)
made = para('p1'); assert len(made) == 10
OPEN = '<section id="open">\n<div class="top"><p class="author">Kirill Konstantinov</p>\n<h1>Script Parity as a Design Condition</h1>\n<p class="what">MRes Communication Design thesis</p></div>\n<div class="blk"><img src="img/cover-boy.webp" width="2400" height="1139" alt="">\n<p class="rca">Royal College of Art<br>2025–26</p></div>\n</section>'
READ = '<section class="f run s9-6" id="read">\n<p><a href="#p2">Read the thesis</a></p>\n</section>'
OWN = '<div class="side own w700 s9-6 ph"><p><span class="l">%s</span></p></div>\n'
gl = [x for x in made[4:] if 'Glossary provides' in x]; assert len(gl) == 1
COLOPHON = '<section class="f run w500 s9" id="colophon" style="--l:12;--ps:16px;--pl:21px">\n' + '\n'.join(x for x in made[4:] if x not in gl) + '\n</section>'
# phones: each figure's number stands in brackets above it, so its caption does without
LAB = '<div class="lab w500 s7-5 t65 ph"><p><span class="l">[ %s ]</span></p></div>'
FIGS = {'fig1-1': [], 'fig1-2': [], 'fig1-3': ['1.3a', '1.3b'], 'fig1-4': '1.4', 'fig1-5': '1.5', 'fig1-6': '1.6', 'fig1-7': '1.7', 'p31': ['2.0a']}
def figure(s, labs):
    if labs == '1.7': x = '<p class="gap"><span class="l c" style="--y:9.38">Full run in'; assert s.count(x) == 1; s = s.replace(x, x.replace('gap', 'gap noph'))
    if labs == ['2.0a']: s = s.replace('class="lab ', 'class="noph lab ', 1)   # the book's own label there is [ 1 ]
    if isinstance(labs, str): s = s.replace('\n</section>', '\n' + LAB % labs + '\n</section>')
    else:
        it = iter(labs); s = re.sub(r'(<img)', lambda m: LAB % next(it) + m[1], s) if labs else s
    s, n = re.subn(r'(<span class="l[^"]*">)(Fig\.? \d\.\d\w?\.?(?: [–—])? ?)', r'\1<span class="noph">\2</span>', s); assert n == 1, labs
    return s

# figures drawn for the page: the paragraph each follows, by its first words, its number, the words under it, and its pictures (file, width, height, what it shows, its own words)
def ill(no, cap, *pics):
    pics = ''.join(f'<div><img src="img/{f}.svg" width="{w}" height="{h}" loading="lazy" alt="{alt}">{"".join(f"<p>{x}</p>" for x in own)}</div>' for f, w, h, alt, *own in pics)
    return f'<figure class="fg">{LAB % no}<div class="ill">{pics}</div>{figcap(no, cap)}</figure>'
figcap = lambda no, cap: f'<figcaption><span class="noph">Fig {no}. </span>{cap}</figcaption>'
NN = lambda name, file, d: (f'nn-{file}', 600, 108, f'A line of Latin n standing on a line of Cyrillic н in {name}', f'{name} <span>{d}</span>')
LETTERS = {
    'p42': [('>Unique', ill('2.4', 'The closer to the centre, the more the two scripts share. After Maxim Zhukov, "The Peculiarities of Cyrillic Letterforms" (1996).', ('table', 599, 631, 'The letters of Latin and Cyrillic in one table, capitals above lower case: Latin on the left, Cyrillic on the right, identical letters in the middle with the similar ones on either side')))],
    'p48': [('>Weight refers', ill('2.6', 'Cyrillic л in Pragmatica: the diagonal 82, the stem 88.', ('l-pragmatica', 600, 250, 'Cyrillic л in Pragmatica, its two stroke widths enlarged beside it'))),
            ('>Proportion is', ill('2.7', 'Latin n standing on Cyrillic н, at their real widths. In GT Eesti н is wider and the stems drift apart; in Zerko they run through.', NN('GT Eesti', 'eesti', '+11'), NN('Zerko', 'zerko', '−1'))),
            ('>Featural', ill('2.8', 'GT Eesti Display: the angle that cuts each stroke of з, c and s.', ('cuts-eesti', 600, 196, 'The ends of з, c and s in GT Eesti Display, enlarged'))),
            ('>Yet for Latin', f'<figure class="fg">{LAB % "2.5"}{sun()}{figcap("2.5", "Five kinds of sameness a designer can carry across scripts. After John Hudson, \"Same Difference: Two Scripts, One Type Design.\"")}</figure>')],   # last: its words repeat those the others are placed by
    'p54': [('>Following Walter', ill('2.9', 'The space between letters in Latin and Cyrillic, sharp to blurred.', ('space', 1000, 920, 'The space between letters in Latin and Cyrillic, sharp to blurred')))]}

out, open_ = [], False
for s in secs:
    if re.search(r'id="p([17]|1[45]|43|64)"', s): continue   # left out here: the credits and the contents, which have their own places, the book's plates A and B, the broad-nib drawings, its figure 2.4, which the wheel replaces, and the glossary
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
    s = s.replace('<section class="pg quote"', '<section class="pg quote" id="quote"')
    if 'id="p48"' in s: assert s.count('<p class="lead">') == 1; s = s.replace('<p class="lead">', '<p>')   # 2.3 opens in the body's type, as every chapter does
    if 'id="p11"' in s: s = f'<section id="method">{LAB % "0.1"}{square()}{figcap("0.1", "The method in nine stages. Drawing and proofing repeat.")}</section>'   # the book's list of stages, drawn
    if 'id="p72"' in s: s = ('</div>\n\n' if open_ else '') + '<div class="ch"><div class="ct"><div class="cb run"></div></div>\n\n' + s; open_ = True   # "The end!" stands apart from the last list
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
# the bootleg's lowercase goes straight on from the state's verdict, not between two figures
i = next(i for i, x in enumerate(out) if 'The state verdict was exact' in x); j = next(j for j, x in enumerate(out) if 'What set the bootleg apart' in x)
x = out.pop(j); assert j > i and x.count('<p>') == 2 and x.count('<section') == 1
out[i] = out[i].replace('</section>', x[x.index('<p>'):])
# after 2.4 the Russian and German of 2.1 face each other, as in the book: one chapter, both titles in the left column
body, n = re.subn(r'(</div></div>)\n\n(<section[^>]* id="p56".*?</section>)\n\n</div>\n\n<div class="ch"><div class="ct"><div class="cb run">(.*?)</div></div>\n\n(<section[^>]* id="p57".*?</section>)',
                  r'\3\1\n\n<div class="two">\n\2\n\n\4\n</div>', '\n\n'.join(out), flags=re.S); assert n == 1
head, n = re.subn(r'  <ul>.*?</ul>', lambda m: '  <div class="toc"><p>Table of contents</p><ul>\n' + toc + '<li class="i0"><a href="#resources">Resources</a></li>\n</ul></div>', h[:a], count=1, flags=re.S); assert n == 1
# each title over its own text: 1 over the chapter's prologue, which needs no name of its own, and 1.1 and 2.1 alone over theirs
body, n = re.subn(r'Chapter 1 Prologue', '1 The Tool Makes The Letter', body, flags=re.I); assert n == 2, n
x = 'знал это сам..…»'; assert body.count(x) == 1; body = body.replace(x, 'знал это сам»')   # the poem ends without its dots
# a title's number stands in a column of its own, as in the menu; chapter 3 gets the number the book leaves out
def numbered(m):
    t = re.sub(r'(<span class="l"[^>]*>)(?=Exiting the U)', r'\g<1>3 ', m[0])
    return re.sub(r'(<span class="l"[^>]*>(?:<span class="w[79]00">)?)(\d(?:\.\d)?)[ \xa0\u2002]+', r'\1<span class="tn">\2</span> ', sentence(t))
body = re.sub(r'<div [^>]*class="side (?!verse|fnote).*?</div>', numbered, body, flags=re.S); body = re.sub(r'<div [^>]*class="f w700 s9-6.*?</div>', lambda m: sentence(m[0]), body, flags=re.S); assert len(re.findall(r'class="tn">3<', body)) == 2
for x, y in (('<span class="tn">1</span> The tool makes the letter', '1.1'), ('<span class="tn">2</span> Cyrillic in the contemporary', '2.1')):
    body, n = re.subn(rf'<p><span class="l">{x}</span></p>\s*(?=<p class="tab"><span class="l"[^>]*><span class="tn">{y}<)', '', body); assert n == 2, (x, n)
# the page has no spreads: what the book points to by its place is named by its number, or by where it stands here
for x, y in (('The facing page reproduces', 'Figure 0.1 reproduces'),
             ('shown on the next spread.', 'shown in the drawings that close this section.'),
             ('as demonstrated on the facing page.', 'as demonstrated in the drawings that close this section.'),
             ('as shown on the facing page.', 'as shown in the same drawings.'),
             ('set on the facing page.', 'set below.')):
    # the words may run over the book's line ends
    body, n = re.subn(r'((?:</?span[^>]*>|\s)*)'.join(map(re.escape, re.findall(r'\S', x))), lambda m: y + ''.join(re.findall(r'</?span[^>]*>', ''.join(m.groups()))), body); assert n == 1, x
# phones have no Russian passage to show
x = 'open as can be seen with a translated passage from this section</span> <span class="l j h">set below.'; assert body.count(x) == 1
body = body.replace(x, 'open<span class="cut"> as can be seen with a translated passage from this section</span></span><span class="l j h"><span class="cut"> set below</span>.')
assert not re.search(r'facing\s+page|next\s+spread', re.sub('<[^>]+>', '', body))
# the drawings' empty paper, above and below, as parts of their height: the page crops it to one thin margin, the files stay whole
for n, top, end in (('p44', .075, .008), ('p45', .029, .043), ('p49b', .093, .011), ('p51', .395, 0), ('p52', .203, 0)):
    def trim(m):
        w, t = int(m[2]), int(m[3]) * (1 - top - end)
        return f'<div class="pic" style="--r:{w / t:.4f}">{m[1]} style="aspect-ratio:{w / t:.4f};object-fit:cover;object-position:0 {top / (top + end):.1%}"'
    body, k = re.subn(rf'<div class="pic" style="--r:[\d.]+">(<img src="img/{n}\.webp" width="(\d+)" height="(\d+)")', trim, body); assert k == 1, n
# the notes in one style, the bibliography's: their words are in data/notes.txt
NOTES = dict(x.split('\t') for x in (R / 'tools/data/notes.txt').read_text().splitlines())
def slant(t):   # italics are slanted word by word, so that they break over lines; the punctuation stays with its word
    return re.sub(r'<i>([^<]+)</i>([,.;:)\]]*)', lambda m: re.sub(r'\S+', r'<i>\g<0></i>', m[1]) + m[2], t)
def hold(t): return re.sub(r'<i>[^<]*</i>[,.;:)\]]+', r'<span class="nb">\g<0></span>', t)
for k, t in NOTES.items():
    m = re.search(rf'(<span class="side fnote[^>]* id="{k}"[^>]*>)<span[^>]*>(<a class="no"[^>]*>\d+</a>)', body); d = 0
    for q in re.finditer(r'<(/?)span\b[^>]*>', body[m.start():]):   # to the note's own closing tag
        d += -1 if q[1] else 1
        if not d: break
    body = body[:m.start()] + m[1].replace('w500 s7-5"', 'w400 s7-5 k10"') + f'<span class="l">{m[2]}{hold(slant(t))}</span></span>' + body[m.start() + q.end():]
assert len(NOTES) == body.count('class="side fnote')
assert 'Efimov' in body; body = re.sub(r'\bE(?=(?:<[^>]+>)*f(?:<[^>]+>)*i(?:<[^>]+>)*m(?:<[^>]+>)*o(?:<[^>]+>)*v)', 'Ye', body)   # as in the notes and the bibliography
# a note's number follows the punctuation
body = re.sub(r'(<a class="fn"[^>]*>\d+</a>)([,;.:])', r'\2\1', body)
# the bibliography: titles in italics, and the date of access at the end
BOOKS = ('A–Z of The Designers Republic™', 'Electronic Publishing', 'Vision Research', 'Political Symbols', 'Capitalist Realism: Is There No Alternative?', 'Type Sign Symbol', 'Type Journal', 'Design Issues',
         'Russkiy tipografskiy shrift', 'Unjustified Texts: Perspectives on Typography', 'Journal of Vision', 'Digital Fonts and Reading', 'The Stroke: Theory of Writing', 'The Moscow Times', 'Non-Latin Scripts: From Metal to Digital Type', 'Typographia Polyglotta',
         'Counterpunch: Making Type in the Sixteenth Century, Designing Typefaces Now', 'Letters of Credit: A View of Type Design', 'The New Typography: A Handbook for Modern Designers', 'Die neue Typographie',
         'Decolonization: Indigeneity, Education &amp; Society', 'The Crystal Goblet: Sixteen Essays on Typography', 'White Walls, Designer Dresses: The Fashioning of Modern Architecture',
         'Bi-Scriptual: Typography and Graphic Design with Multiple Script Systems', 'Grazhdanskiy shrift i kirillicheskiy Kish', "Velikie shrifty: shest' iz tridtsati. Kniga pervaia: Istoki", 'Typography Papers',
         'Type: A Journal of the Association Typographique Internationale')
def entry(m):
    t = re.sub(r'\s+', ' ', re.sub('<[^>]+>', '', m[2])).strip()
    t = re.sub('|'.join(map(re.escape, BOOKS)), r'<i>\g<0></i>', t)
    return m[1] + '<span class="l">' + re.sub(r' Accessed (\d+ \w+ \d+)\. (\S+)\.$', r' \2 (accessed \1).', t).replace('Appendix A.', 'Appendix 1.1.') + '</span></p>'
i = body.index(' id="p62"'); j = body.index('</section>', i)
src = body[i:j]
# sources cited in the notes but missing from the book's list, each before the entry it precedes
for before, new in (('Khorash, Anna', 'Huerta Tipográfica. HT Letterspacer. Spacing software for Glyphs. https://github.com/huertatipografica/HTLetterspacer.'),
                    ('Ruderman, Ilya', 'Rossum, Just van, and Frederik Berlaen. DrawBot. https://www.drawbot.com/.'),
                    ('Smeijers, Fred', 'Shitsgal, Abram. Russkiy tipografskiy shrift [Russian typographic type]. 2nd ed. Moscow: Kniga, 1985.')):
    src, n = re.subn(rf'(<p class="small">)(?=(?:<[^>]+>)*{before})', rf'\1<span class="l">{new}</span></p>\n\1', src); assert n == 1, before
bib, n = re.subn(r'(<p class="(?:gap )?small">)(.*?)</p>', entry, src, flags=re.S); assert all(f'<i>{x}</i>' in bib for x in BOOKS), [x for x in BOOKS if f'<i>{x}</i>' not in bib]
body = body[:i] + hold(slant(bib)) + body[j:]
assert not re.search(r'Appendix [ABC]\b|Russkii|, accessed', re.sub('<[^>]+>', '', body))
# phones: none of the book's hair spaces before a note's number
body = body.replace('\u200a', '<span class="noph">\u200a</span>')
# two pages: the opening takes the chapters of the abstract and the introduction, the thesis the rest
at = lambda i: body.rindex('<div class="ch">', 0, body.index(f' id="{i}"'))
a5, a10 = at('p5'), at('p10')
# the thesis's links, read live from its Are.na channel: resources.js fills the list
RESOURCES = '''<div id="resources"><div id="board" aria-live="polite"></div></div>
'''   # named in the bar only
pages = {'index.html': OPEN + '\n\n' + COLOPHON + '\n\n' + body[a5:a10] + READ + '\n', 'thesis.html': body[:a5] + body[a10:], 'resources.html': RESOURCES}
for name, text in pages.items():
    page = head + '\n' + text + '\n' + h[z:]
    x = '<a class="t" href="#p1">'; assert page.count(x) == 1; page = page.replace(x, '<a class="t" href="./">')
    if name == 'index.html': x = '<html lang="en">'; assert page.count(x) == 1; page = page.replace(x, '<html lang="en" class="opening">')
    def link(m):   # what stands on the other page is linked there
        if f' id="{m[1]}"' in text: return m[0]
        other = next(n for n, t in pages.items() if f' id="{m[1]}"' in t)
        return f'href="{"./" if other == "index.html" else other}#{m[1]}"'
    page = re.sub(r'href="#([\w-]+)"', link, page)
    # a file's address changes with its content, so a phone never sets the new page with the styles it saved: run this after every change to them
    for f in ('style.css', 'columns.css', 'essay.js'):
        assert page.count(f'"{f}"') == 1; page = page.replace(f'"{f}"', f'"{f}?{hashlib.md5((R / f).read_bytes()).hexdigest()[:8]}"')
    if name == 'resources.html': x = '<html lang="en">'; assert page.count(x) == 1; page = page.replace(x, '<html lang="en" class="links">')
    if name == 'resources.html': x = '<script src="essay.js'; assert page.count(x) == 1; page = page.replace(x, f'<script src="resources.js?{hashlib.md5((R / "resources.js").read_bytes()).hexdigest()[:8]}" defer></script>\n' + x)
    (R / name).write_text(page)
