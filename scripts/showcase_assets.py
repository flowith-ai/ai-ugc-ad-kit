"""Build the images the showcase film (motion/showcase.html) uses, from the character boards.
usage: python scripts/showcase_assets.py [boards_dir]        (default: library/boards)
runs split_boards.py into build-showcase/panels, then writes build-showcase/assets/:
  boards/<ID>.jpg  1280 px wide          faces/<ID>.jpg   420 px square, centre of the portrait panel
  views/<ID>.jpg   three-view panel      scenes/<ID>.jpg  scene panel with any white gutter trimmed off"""
import os, subprocess, sys, glob
import numpy as np
from PIL import Image

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(KIT, 'library', 'boards')
panels = os.path.join(KIT, 'build-showcase', 'panels')
A = os.path.join(KIT, 'build-showcase', 'assets')
subprocess.run([sys.executable, os.path.join(KIT, 'scripts', 'split_boards.py'), src, panels], check=True)
for d in ['boards', 'faces', 'views', 'scenes']: os.makedirs(os.path.join(A, d), exist_ok=True)

def white_run(rows):
    """how many leading rows look like the white gutter between panels"""
    n = 0
    for r in rows:
        if r.mean() > 225 and r.std() < 18: n += 1
        else: break
    return n

for f in sorted(glob.glob(os.path.join(src, '*.*'))):
    i = os.path.splitext(os.path.basename(f))[0]
    b = Image.open(f).convert('RGB')
    b.resize((1280, round(b.height * 1280 / b.width)), Image.LANCZOS).save(os.path.join(A, 'boards', i + '.jpg'), quality=88)
    p = Image.open(os.path.join(panels, i, 'portrait.jpg')); s = min(p.size)
    p.crop(((p.width - s) // 2, (p.height - s) // 2, (p.width + s) // 2, (p.height + s) // 2)).resize((420, 420), Image.LANCZOS) \
        .save(os.path.join(A, 'faces', i + '.jpg'), quality=88)
    Image.open(os.path.join(panels, i, 'views.jpg')).save(os.path.join(A, 'views', i + '.jpg'), quality=90)
    sc = Image.open(os.path.join(panels, i, 'scene.jpg')).convert('RGB'); g = np.asarray(sc.convert('L')).astype(float)
    t, bt, l, r = [min(x, 14) + 3 for x in (white_run(g), white_run(g[::-1]), white_run(g.T), white_run(g.T[::-1]))]
    sc.crop((l, t, sc.width - r, sc.height - bt)).save(os.path.join(A, 'scenes', i + '.jpg'), quality=93)
print('assets in', A)
