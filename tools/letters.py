"""The letter figures of 2.3: the letter in a thin line, what the text speaks of in solid black. Needs the compared typefaces installed; run only to redraw img/nn-*, l-pragmatica and cuts-eesti."""
import os, pathlib
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
R = pathlib.Path(__file__).resolve().parent.parent; L = os.path.expanduser('~/Library/Fonts/')
FONT = {k: TTFont(p) for k, p in {'pragmatica': L + 'fonnts.com-Pragmatica_Book.otf', 'europa': L + 'EuropaPrima-Regular.otf', 'eesti': L + 'GT-Eesti-Display-Regular-Trial.otf', 'zerko': R / 'fonts/zerko-regular.woff2'}.items()}
def glyph(k, c):
    gs = FONT[k].getGlyphSet(); g = gs[FONT[k].getBestCmap()[ord(c)]]; p, b = SVGPathPen(gs), BoundsPen(gs); g.draw(p); g.draw(b)
    return g, p.getCommands(), b.bounds
LINE = 'fill="none" stroke="#000" stroke-width="1.2" vector-effect="non-scaling-stroke"'
def save(name, w, h, body): (R / f'img/{name}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}">{body}</svg>'); print(name, round(w), round(h))
def words(text, x, y, size, fill='#000'):   # outlines: a picture on the page loads no font
    o = ''
    for c in text: g, d, _ = glyph('zerko', c); o += f'<path fill="{fill}" transform="translate({x:.1f} {y:.1f}) scale({size / 1000} {-size / 1000})" d="{d}"/>'; x += g.width * size / 1000
    return o

# the two strokes of л where they were measured, and the same two widths drawn large, one over the other
_, d, b = glyph('pragmatica', 'л'); H = 250; s = (H - 2) / (b[3] - b[1]); at = f'transform="translate({1 - b[0] * s:.2f} {1 + b[3] * s:.2f}) scale({s:.4f} {-s:.4f})"'
X, BIG = 290, 310 / 88; T = (H - 6) / 2
save('l-pragmatica', 600, H, f'<path {at} {LINE} d="{d}"/><path {at} d="M135 340h82v66h-82zM399 340h88v66h-88z"/>' + ''.join(
    f'<path d="M{X} {y}h{w * BIG:.1f}v{T}h-{w * BIG:.1f}z"/>' + words(str(w), X + 14, y + T - 16, 30, '#fff') for w, y in ((82, 0), (88, T + 6))))

# н in a thin line; how much wider than n it stands, ten times as large, at its right edge: outside when wider, inside when narrower
for k in ('pragmatica', 'europa', 'eesti', 'zerko'):
    (g, d, b), (n, _, _) = glyph(k, 'н'), glyph(k, 'n'); s = 500 / b[3] ; diff = (g.width - n.width) * 1000 / FONT[k]['head'].unitsPerEm; w = abs(diff) * 10 * s; r = (b[2] - b[0]) * s
    save(f'nn-{k}', 560, 504, f'<path transform="translate({2 - b[0] * s:.1f} 502) scale({s:.4f} {-s:.4f})" {LINE} d="{d}"/><path d="M{2 + r - (w if diff < 0 else 0):.1f} 2h{w:.1f}v500h-{w:.1f}z"/>'); print('  ', round(diff, 1))

# the cut that ends a stroke, large; the line it lies on runs through the whole field
CUTS = {'з': ((33, 443), (66, 355)), 'c': ((396, 347), (442, 430)), 's': ((332, 356), (372, 441))}
SIDE, GAP, VIEW = 196, 6, 215; out = ''
for i, (c, ((x0, y0), (x1, y1))) in enumerate(CUTS.items()):
    _, d, _ = glyph('eesti', c); s = SIDE / VIEW; mx, my = (x0 + x1) / 2, (y0 + y1) / 2; X = i * (SIDE + GAP); dx, dy = x1 - x0, y1 - y0; t = 400 / abs(dy)
    out += (f'<clipPath id="f{i}"><path d="M{X} 0h{SIDE}v{SIDE}h-{SIDE}z"/></clipPath><g clip-path="url(#f{i})"><g transform="translate({X + SIDE / 2 - mx * s:.2f} {SIDE / 2 + my * s:.2f}) scale({s:.4f} {-s:.4f})"><path d="{d}"/>'
            f'<path {LINE} d="M{mx - dx * t:.1f} {my - dy * t:.1f}L{mx + dx * t:.1f} {my + dy * t:.1f}"/></g><path {LINE} d="M{X + .6} .6h{SIDE - 1.2}v{SIDE - 1.2}h-{SIDE - 1.2}z"/></g>')
save('cuts-eesti', 3 * SIDE + 2 * GAP, SIDE, out)
