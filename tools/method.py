"""A way of working on a second script, as parts of one square, for columns.py. The parts run clockwise from the top."""
import math
# word, x, anchor, height of the numeral's line: t hangs from the top, b stands on the foot; left and right share their lines
STAGES = [('Usage', 312, 'start', 't'), ('Sources', 588, 'end', 175), ('History', 588, 'end', 348), ('Languages', 588, 'end', 'b'), ('Comparison', 300, 'middle', 'b'),
          ('Tools', 12, 'start', 'b'), ('Drawing', 12, 'start', 348), ('Proofing', 12, 'start', 175), ('Next script', 288, 'end', 't')]
NUMERALS = 'I. II. III. IV. V. VI. VII. VIII. IX.'.split()
ADDED = ()   # parts filled in black, for example what a second script adds: ('Sources', 'History', 'Comparison', 'Tools')

def edge(a):
    """Where the ray at this angle meets the square."""
    dx, dy = math.sin(math.radians(a)), -math.cos(math.radians(a)); r = 300 / max(abs(dx), abs(dy))
    return f'{300 + r * dx:.2f} {300 + r * dy:.2f}'

def loop(r=27, head=8):
    """A circle on the line between Drawing and Proofing, its left edge under the words' edge. It turns as the parts run."""
    x = 12 + r; y = 300 - (300 - x) * math.tan(math.radians(10))
    d = f'M{x - r} {y:.2f}a{r} {r} 0 1 1 {2 * r} 0a{r} {r} 0 1 1 {-2 * r} 0'
    for side in (-1, 1):   # right along the top, left along the foot
        d += f'M{x + side * head * .7:.2f} {y + side * r - head * .7:.2f}l{-side * head * .7:.2f} {head * .7:.2f}l{side * head * .7:.2f} {head * .7:.2f}'
    return f'<path d="{d}"/>'

def square(added=ADDED):
    fills = rays = words = ''
    for k, (n, (word, x, anchor, y)) in enumerate(zip(NUMERALS, STAGES)):
        a = 360 / len(STAGES) * k; b = a + 360 / len(STAGES)
        rays += f'M300 300L{edge(a)}'
        if word in added: fills += f'<path class="on" d="M300 300L{"L".join(edge(c) for c in [a, *(c for c in (45, 135, 225, 315) if a < c < b), b])}Z"/>'
        top = {'t': '12px + .74em', 'b': '588px - 1.2em'}.get(y, f'{y}px')
        words += f'<text{" class=on" if word in added else ""} text-anchor="{anchor}" style="transform: translate({x}px, calc({top}))"><tspan x="0">{n}</tspan><tspan x="0" dy="1.2em">{word}</tspan></text>'
    label = 'A way of working in nine parts: ' + '; '.join(s[0] for s in STAGES) + '. Drawing and proofing repeat'
    return f'<svg viewBox="0 0 600 600" role="img" aria-label="{label}"><path d="{rays}"/>{fills}<path d="M0 0H600V600H0Z"/>{loop()}{words}</svg>'
