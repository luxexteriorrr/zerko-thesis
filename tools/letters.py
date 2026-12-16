"""The letter figures of 2.3, with what the text speaks of in pink. Needs the compared typefaces installed; run only to redraw img/nn-*, l-pragmatica and cuts-eesti."""
import os, pathlib
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.pointInsidePen import PointInsidePen
from fontTools.pens.svgPathPen import SVGPathPen
R = pathlib.Path(__file__).resolve().parent.parent; L = os.path.expanduser('~/Library/Fonts/'); PINK = '#d3a6a1'
FONT = {k: TTFont(p) for k, p in {'pragmatica': L + 'fonnts.com-Pragmatica_Book.otf', 'europa': L + 'EuropaPrima-Regular.otf', 'eesti': L + 'GT-Eesti-Display-Regular-Trial.otf', 'zerko': R / 'fonts/zerko-regular.woff2'}.items()}
def glyph(k, c):
    gs = FONT[k].getGlyphSet(); g = gs[FONT[k].getBestCmap()[ord(c)]]; p, b = SVGPathPen(gs), BoundsPen(gs); g.draw(p); g.draw(b)
    return g, p.getCommands(), b.bounds
def save(name, top, w, h, body): (R / f'img/{name}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {-top:.0f} {w:.0f} {h:.0f}">{body}</svg>')

for k in FONT:   # н in black, n in grey over it, on one left edge and one x-height; pink is what both letters cover
    (_, h, hb), (_, n, nb) = glyph(k, 'н'), glyph(k, 'n'); s = 500 / hb[3]; at = lambda b: f'transform="translate({-b[0]:.0f} 0)"'
    save(f'nn-{k}', 515, 460, 516, f'<clipPath id="h"><path {at(hb)} d="{h}"/></clipPath><g transform="scale({s:.4f} {-s:.4f})"><path {at(hb)} d="{h}"/><path {at(nb)} d="{n}" fill="#c4c4c4"/><g clip-path="url(#h)"><path {at(nb)} d="{n}" fill="{PINK}"/></g></g>')

_, d, b = glyph('pragmatica', 'л')   # the two strokes measured, at one height
save('l-pragmatica', b[3], b[2] - b[0], b[3] - b[1], f'<g transform="translate({-b[0]:.0f} 0) scale(1 -1)"><path d="{d}"/><path fill="{PINK}" d="M135 340h82v66h-82zM399 340h88v66h-88z"/></g>')

# the straight cut that ends each stroke, from the outlines
CUTS = {'з': [((33, 443), (66, 355)), ((61, 113), (20, 29))], 'c': [((396, 347), (442, 430)), ((442, 32), (396, 115))], 's': [((332, 356), (372, 441)), ((59, 121), (15, 34))],
        'j': [((-6, -114), (-6, -203))], 't': [((267, -1), (267, 89))]}
x = -glyph('eesti', 'з')[2][0]; out = ''; top = bot = 0; DEEP = 44
for c, cuts in CUTS.items():
    g, d, b = glyph('eesti', c); ends = ''
    for (x0, y0), (x1, y1) in cuts:
        l = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** .5; u, v = (x1 - x0) / l, (y1 - y0) / l; inside = []
        for nx, ny in ((-v, u), (v, -u)):
            p = PointInsidePen(FONT['eesti'].getGlyphSet(), ((x0 + x1) / 2 + 9 * nx, (y0 + y1) / 2 + 9 * ny)); g.draw(p)
            if p.getResult(): inside.append((nx, ny))
        (nx, ny), = inside   # one side of a cut is ink
        q = [(x0 - 12 * u - nx, y0 - 12 * v - ny), (x1 + 12 * u - nx, y1 + 12 * v - ny), (x1 + 12 * u + DEEP * nx, y1 + 12 * v + DEEP * ny), (x0 - 12 * u + DEEP * nx, y0 - 12 * v + DEEP * ny)]
        ends += 'M' + 'L'.join(f'{a:.0f} {b_:.0f}' for a, b_ in q) + 'z'
    i = f'g{ord(c)}'; out += f'<g transform="translate({x:.0f} 0)"><clipPath id="{i}"><path d="{d}"/></clipPath><path d="{d}"/><path clip-path="url(#{i})" fill="{PINK}" d="{ends}"/></g>'
    end = x + b[2]; x += g.width; top, bot = max(top, b[3]), min(bot, b[1])
save('cuts-eesti', top, end, top - bot, f'<g transform="scale(1 -1)">{out}</g>')
