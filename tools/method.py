"""The nine stages of the book's p. 11 as parts of one square, for columns.py. They run clockwise from the top."""
import math
# words, x, anchor, height of the first line: t hangs from the top, b stands on the foot; left and right share their lines
STAGES = [
    (['Rationale'], 312, 'start', 't'), (['Typeface', 'as instrument'], 588, 'end', 185), (['Study', 'of the form'], 588, 'end', 333),
    (['Understanding', 'parity'], 588, 'end', 'b'), (['Designing', 'the process'], 300, 'middle', 'b'), (['Making'], 12, 'start', 'b'),
    (['Testing,', 'applications'], 12, 'start', 333), (['Reflection'], 12, 'start', 185), (['Beyond the', 'script pairing'], 288, 'end', 't')]

def square():
    rays, words = '', ''
    for k, (lines, x, anchor, y) in enumerate(STAGES):
        a = math.radians(360 / len(STAGES) * k); dx, dy = math.sin(a), -math.cos(a); r = 300 / max(abs(dx), abs(dy))
        rays += f'M300 300L{300 + r * dx:.2f} {300 + r * dy:.2f}'
        top = {'t': '12px + .74em', 'b': f'588px - {(len(lines) - 1) * 1.2}em'}.get(y, f'{y}px')
        words += f'<text text-anchor="{anchor}" style="transform: translate({x}px, calc({top}))">' + ''.join(f'<tspan x="0" dy="{1.2 * bool(i)}em">{l}</tspan>' for i, l in enumerate(lines)) + '</text>'
    label = 'The thesis as nine parts of one square: ' + '; '.join(' '.join(s[0]) for s in STAGES)
    return f'<svg viewBox="0 0 600 600" role="img" aria-label="{label}"><path d="M0 0H600V600H0Z{rays}"/>{words}</svg>'
