"""A way of working on a second script, as parts of one square, for columns.py. The parts run clockwise from the top."""
import math
# words, x, anchor, height of the numeral's line: t hangs from the top, b stands on the foot; left and right share their lines
STAGES = [(['Intended', 'use'], 312, 'start', 't'), (['Finding', 'sources'], 588, 'end', 168), (['History', 'of the form'], 588, 'end', 326),
          (['Languages', 'to cover'], 588, 'end', 'b'), (['Comparing', 'the scripts'], 300, 'middle', 'b'), (['Building', 'the tools'], 12, 'start', 'b'),
          (['Drawing', 'both scripts'], 12, 'start', 326), (['Proofing', 'in use'], 12, 'start', 168), (['The next', 'script'], 288, 'end', 't')]
NUMERALS = 'I. II. III. IV. V. VI. VII. VIII. IX.'.split()

def edge(a):
    """Where the ray at this angle meets the square."""
    dx, dy = math.sin(math.radians(a)), -math.cos(math.radians(a)); r = 300 / max(abs(dx), abs(dy))
    return f'{300 + r * dx:.2f} {300 + r * dy:.2f}'

def loop(r=130, a=247, b=313, head=7):
    """An arc around the same centre as the lines, across Drawing and Proofing, with an arrowhead at both ends: back and forth."""
    at = lambda t, q: (q * math.sin(math.radians(t)), -q * math.cos(math.radians(t)))
    (x0, y0), (x1, y1) = at(a, r), at(b, r)
    d = f'M{300 + x0:.2f} {300 + y0:.2f}A{r} {r} 0 0 1 {300 + x1:.2f} {300 + y1:.2f}'
    for x, y, back in ((x0, y0, a + 90 + 3), (x1, y1, b - 90 - 3)):
        for side in (-40, 40): dx, dy = at(back + side, head); d += f'M{300 + x:.2f} {300 + y:.2f}l{dx:.2f} {dy:.2f}'
    return f'<path class="loop" d="{d}"/>'

def square():
    rays = words = ''
    for k, (n, (lines, x, anchor, y)) in enumerate(zip(NUMERALS, STAGES)):
        rays += f'M300 300L{edge(360 / len(STAGES) * k)}'
        top = {'t': '12px + .74em', 'b': '588px - 2.4em'}.get(y, f'{y}px')
        words += f'<text text-anchor="{anchor}" style="transform: translate({x}px, calc({top}))"><tspan x="0">{n}</tspan>' + ''.join(f'<tspan x="0" dy="1.2em">{l}</tspan>' for l in lines) + '</text>'
    label = 'A way of working in nine parts: ' + '; '.join(' '.join(s[0]) for s in STAGES) + '. Drawing and proofing repeat'
    return f'<svg viewBox="0 0 600 600" role="img" aria-label="{label}"><path d="{rays}"/><path d="M0 0H600V600H0Z"/>{loop()}{words}</svg>'

# Hudson's five kinds of sameness, each with a line from the text of 2.3
KINDS = [('Weight', 'The two scripts drawn', 'to one stroke thickness'), ('Proportion', 'Letters of the same construction', 'perceived as optically equal'), ('Stroke dynamics', 'How the stroke is modulated, where', 'it thickens and thins along its path'),
         ('Featural', 'The way a junction is met', 'or a stroke is ended'), ('Idiomatic', 'The same idiom carried unbroken', 'from the Latin into the Cyrillic')]
def sun(first=18, r=86, lead=18):
    """The kinds as rays around one empty centre; on the left half they are turned over, so that none stands on its head."""
    out = ''
    for k, lines in enumerate(KINDS):
        a = first + 360 / len(KINDS) * k; left = a % 360 > 180; y = -(len(lines) - 1) * lead / 2
        out += f'<text text-anchor="{"end" if left else "start"}" transform="translate(375 375) rotate({a - 90 + 180 * left:g})">' + ''.join(
            f'<tspan x="{-r if left else r}" {"y" if not i else "dy"}="{f"{y:g}" if not i else lead}"{" class=b" if not i else ""}>{l}</tspan>' for i, l in enumerate(lines)) + '</text>'
    return f'<svg class="sun" viewBox="0 0 750 750" role="img" aria-label="Five kinds of sameness around one centre: {", ".join(l[0].lower() for l in KINDS)}"><path d="M0 0H750V750H0Z"/>{out}</svg>'
