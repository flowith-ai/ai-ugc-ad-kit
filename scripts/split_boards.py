"""Cut each character board into its panels by finding the white gutters.
usage: python split_boards.py boards_dir out_dir
writes out_dir/<ID>/portrait.jpg, scene.jpg, views.jpg (+ thumb.jpg) and panels.json"""
import json, os, sys, glob
import numpy as np
from PIL import Image

src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
def runs(mask, min_len):
    """start/end of True runs at least min_len long"""
    r, s = [], None
    for i, v in enumerate(list(mask) + [False]):
        if v and s is None: s = i
        if not v and s is not None:
            if i - s >= min_len: r.append((s, i))
            s = None
    return r
report = {}
for f in sorted(glob.glob(os.path.join(src, '*.*'))):
    pid = os.path.splitext(os.path.basename(f))[0]
    im = Image.open(f).convert('RGB'); a = np.asarray(im).astype(np.int16); H, W = a.shape[:2]
    white = (a.min(axis=2) > 236)                       # near-white pixels
    # the only full-width white line in the right column is the gutter between portrait and scene:
    # for each row in the middle band, measure the white run that ends at the right edge
    band = range(int(0.3 * H), int(0.7 * H))
    def trail(r):
        row = white[r, ::-1]; k = np.argmin(row) if not row.all() else W
        return int(k)
    lens = np.array([trail(r) for r in band]); best = int(lens.max())
    rows = [r for r, L in zip(band, lens) if L >= 0.9 * best]
    y0, y1 = min(rows), max(rows) + 1
    x0 = W - best + 2
    # left edge of the right column = a vertical white gutter just left of x0 (else x0 itself)
    col = white.mean(axis=0)
    xl = x0 - 2
    while xl > 0 and col[xl - 1] > 0.9: xl -= 1
    found = [0.2 * W < best < 0.4 * W, True]
    if not found[0]:  # no clean gutter: use the usual layout (right column from 68 % of the width, split at half height)
        x0, xl, y0, y1 = int(0.68 * W), int(0.68 * W) - 4, H // 2 - 2, H // 2 + 2
    d = os.path.join(out, pid); os.makedirs(d, exist_ok=True)
    crops = {'portrait': (x0, 0, W, y0), 'scene': (x0, y1, W, H), 'views': (0, 0, xl, H)}
    for k, b in crops.items():
        im.crop(b).save(os.path.join(d, f'{k}.jpg'), quality=90)
    im.resize((640, int(H * 640 / W))).save(os.path.join(d, 'thumb.jpg'), quality=85)
    report[pid] = {'size': [W, H], 'right_x': int(x0), 'gutter_y': [int(y0), int(y1)], 'found': found}
json.dump(report, open(os.path.join(out, 'panels.json'), 'w'), indent=1)
bad = [k for k, v in report.items() if not all(v['found'])]
print(len(report), 'boards;', 'fallback crops for', bad)
