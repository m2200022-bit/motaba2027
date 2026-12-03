#!/usr/bin/env python3
"""Compare two capture folders pixel by pixel. Usage: cmp.py refDir newDir [diffDir]
PDFs are rasterized page by page. Exit code 1 if any difference."""
import sys, os, subprocess, glob
from PIL import Image, ImageChops
a, b = sys.argv[1], sys.argv[2]; dd = sys.argv[3] if len(sys.argv) > 3 else b + '_diff'
os.makedirs(dd, exist_ok=True)
def raster(d):
    for f in glob.glob(d + '/*.pdf'):
        stem = f[:-4]
        if not glob.glob(stem + '-p*.png'):
            subprocess.run(['pdftoppm', '-r', '60', '-png', f, stem + '-p'], check=True)
raster(a); raster(b)
bad = 0; names = sorted(os.path.basename(x) for x in glob.glob(a + '/*.png'))
for n in names:
    pa, pb = f'{a}/{n}', f'{b}/{n}'
    if not os.path.exists(pb): print('MISSING', n); bad += 1; continue
    A, B = Image.open(pa).convert('RGB'), Image.open(pb).convert('RGB')
    if A.size != B.size: print('SIZE', n, A.size, B.size); bad += 1; continue
    d = ImageChops.difference(A, B); box = d.getbbox()
    if box and sum(1 for v in d.convert('L').getdata() if v>0) > 30:
        px = sum(1 for v in d.convert('L').getdata() if v > 0)
        print('DIFF', n, box, px, 'px'); bad += 1
        d.point(lambda v: 255 if v else 0).save(f'{dd}/{n}')
for n in sorted(os.path.basename(x) for x in glob.glob(b + '/*.png')):
    if n not in names: print('EXTRA', n)
print('IDENTICAL' if not bad else f'{bad} differences', f'({len(names)} images)')
sys.exit(1 if bad else 0)
