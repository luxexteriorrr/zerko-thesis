"""The letter figures of 2.3: black, white and a thin line. Needs the compared typefaces installed; run only to redraw img/nn-*, l-pragmatica and cuts-eesti."""
import os, pathlib
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
R = pathlib.Path(__file__).resolve().parent.parent; L = os.path.expanduser('~/Library/Fonts/')
FONT = {k: TTFont(p) for k, p in {'pragmatica': L + 'fonnts.com-Pragmatica_Book.otf', 'eesti': L + 'GT-Eesti-Display-Regular-Trial.otf', 'zerko': R / 'fonts/zerko-regular.woff2'}.items()}
def glyph(k, c):
    gs = FONT[k].getGlyphSet(); g = gs[FONT[k].getBestCmap()[ord(c)]]; p, b = SVGPathPen(gs), BoundsPen(gs); g.draw(p); g.draw(b)
    return g, p.getCommands(), b.bounds
LINE = 'fill="none" stroke="#000" stroke-width="1.2" vector-effect="non-scaling-stroke"'
# none: Safari rounds a picture's height down, and would draw it narrower than the column
def save(name, w, h, body): (R / f'img/{name}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" preserveAspectRatio="none">{body}</svg>'); print(name, round(w), round(h))
def words(text, x, y, size, fill='#000'):   # outlines: a picture on the page loads no font
    o = ''
    for c in text: g, d, _ = glyph('zerko', c); o += f'<path fill="{fill}" transform="translate({x:.1f} {y:.1f}) scale({size / 1000} {-size / 1000})" d="{d}"/>'; x += g.width * size / 1000
    return o

# the two strokes of л where they were measured, and the same two widths drawn large, one over the other
_, d, b = glyph('pragmatica', 'л'); H = 250; s = (H - 2) / (b[3] - b[1]); at = f'transform="translate({1 - b[0] * s:.2f} {1 + b[3] * s:.2f}) scale({s:.4f} {-s:.4f})"'
X, BIG = 290, 310 / 88; T = (H - 6) / 2
save('l-pragmatica', 600, H, f'<path {at} {LINE} d="{d}"/><path {at} d="M135 340h82v66h-82zM399 340h88v66h-88z"/>' + ''.join(
    f'<path d="M{X} {y}h{w * BIG:.1f}v{T}h-{w * BIG:.1f}z"/>' + words(str(w), X + 14, y + T - 16, 30, '#fff') for w, y in ((82, 0), (88, T + 6))))

# a line of n standing on a line of н, each at its own width: the stems run through where the two widths agree and drift apart where they do not
for k in ('eesti', 'zerko'):
    out = ''
    for row, c in enumerate('nн'):
        g, d, b = glyph(k, c); s = 54 / glyph(k, 'н')[2][3]; x = 8 - b[0] * s   # both lines start on the same stem
        while x < 600: out += f'<path transform="translate({x:.2f} {54 * (row + 1)}) scale({s:.5f} {-s:.5f})" d="{d}"/>'; x += g.width * s
    save(f'nn-{k}', 600, 108, f'<path d="M0 0h600v108H0z"/><g fill="#fff">{out}</g>'); print('  ', glyph(k, 'н')[0].width - glyph(k, 'n')[0].width)

# the line each stroke end is cut on, run through the field
CUTS = {'з': [((33, 443), (66, 355)), ((61, 113), (20, 29))], 'c': [((396, 347), (442, 430)), ((442, 32), (396, 115))], 's': [((332, 356), (372, 441)), ((59, 121), (15, 34))]}
SIDE, GAP, s, out = 196, 6, .29, ''
for i, (c, cuts) in enumerate(CUTS.items()):
    _, d, b = glyph('eesti', c); X = i * (SIDE + GAP); rays = ''
    for (x0, y0), (x1, y1) in cuts: t = 900 / abs(y1 - y0); rays += f'M{x0 - (x1 - x0) * t:.1f} {y0 - (y1 - y0) * t:.1f}L{x0 + (x1 - x0) * t:.1f} {y0 + (y1 - y0) * t:.1f}'
    out += (f'<clipPath id="f{i}"><path d="M{X} 0h{SIDE}v{SIDE}h-{SIDE}z"/></clipPath><g clip-path="url(#f{i})"><path d="M{X} 0h{SIDE}v{SIDE}h-{SIDE}z"/>'
            f'<g transform="translate({X + SIDE / 2 - (b[0] + b[2]) / 2 * s:.2f} {SIDE / 2 + (b[1] + b[3]) / 2 * s:.2f}) scale({s} {-s})"><path fill="#fff" d="{d}"/><path {LINE.replace("#000", "#fff")} d="{rays}"/></g></g>')
save('cuts-eesti', 3 * SIDE + 2 * GAP, SIDE, out)
