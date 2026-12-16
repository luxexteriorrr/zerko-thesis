"""Tracking that brings each display line to its width in InDesign, from the ink itself.
python3 fit.py <data folder> <ref.pdf, pages 28-58> <folder with w28.png ...>"""
import json, os, subprocess, sys
from PIL import Image, ImageChops
d, ref, o = sys.argv[1:]
T = json.load(open(f'{d}/target.json')); F = {}; K = 4  # px per pt
def ink(im, x0, x1, y0, y1):
    c = im.crop([round(v * K) for v in (x0, y0, x1, y1)]); bg = Image.new('RGB', c.size, c.getpixel((2, 2)))
    b = ImageChops.difference(c, bg).convert('L').point(lambda v: 255 if v > 60 else 0).getbbox()
    return b and (b[0] / K, b[2] / K)
for p in json.load(open(f'{d}/pages.json')):
    n = p['page']; L = [(o_, l) for o_ in p['items'] for l in o_.get('lines') or [] if f"{o_['id']}-{l['i']}" in T]
    if not L or not os.path.exists(f'{o}/w{n}.png'): continue
    subprocess.run(['pdftoppm', '-r', '288', '-png', '-singlefile', '-f', str(int(n) - 27), '-l', str(int(n) - 27), ref, f'{o}/r{n}'], check=True)
    R = Image.open(f'{o}/r{n}.png').convert('RGB'); W = Image.open(f'{o}/w{n}.png').convert('RGB'); W = W.resize((round(595.28 * K), round(841.89 * K)), Image.LANCZOS)
    for o_, l in L:
        s = max(r[2] for r in l['r']); t = l['c'].strip('\t\r\n﻿ '); k = len(t)
        if k < 4 or '\x04' in t: continue
        x0, x1 = o_['b'][1], o_['b'][3]
        if n == '43' and 'ЮЯ' in t and t[0] == 'Ы': x1 = 300
        if n == '50': x0, x1 = (110, 480) if 'eben' in t else (x0, x1)
        a, b = (ink(i, x0 + .5, x1 + (0 if n in ('46', '47', '50') else 12), l['bl'] - .48 * s, l['bl'] - .03 * s) for i in (R, W))
        if abs((a and b) and (a[1]-a[0])-(b[1]-b[0])) > 9: print(n, t[:20], a, b)
        if a and b: F[f"{o_['id']}-{l['i']}"] = round(((a[1] - a[0]) - (b[1] - b[0])) / (k - 1) / s * 1000, 1)
json.dump(F, open(f'{d}/fit.json', 'w'))
v = sorted(F.items(), key=lambda x: -abs(x[1])); print(len(v), v[:16])
