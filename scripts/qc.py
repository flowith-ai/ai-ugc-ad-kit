"""Quality checks for a rendered ad.
usage: python qc.py final.mp4 base-9x16.mp4 data/benchmilk.json
1. loudness: integrated LUFS and true peak (target -14 LUFS, <= -1 dBTP)
2. flicker: frame-to-frame jumps in mean brightness that are not at a cut, and flashes per second
3. contrast: for every text group, the worst-case contrast of its text over (plate + the brightest film pixels under it)
"""
import json, re, subprocess, sys
import numpy as np

final, base, data_path = sys.argv[1:4]
D = json.load(open(data_path))
report = {}

# 1. loudness
r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', final, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                   capture_output=True, text=True).stderr
summ = r[r.rfind('Summary:'):]
I = float(re.search(r'I:\s+(-?[\d.]+) LUFS', summ).group(1))
TP = float(re.search(r'Peak:\s+(-?[\d.]+) dBFS', summ).group(1))
report['loudness'] = {'integrated_LUFS': I, 'true_peak_dBTP': TP, 'ok': bool(abs(I + 14) <= 1.0 and TP <= -1.0)}

# 2. flicker on the final picture (overlay included)
W, H = 270, 480
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', final, '-vf', f'scale={W}:{H},format=gray', '-f', 'rawvideo', '-'],
                     capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
fps = D['fps']; mean = fr.mean(axis=(1, 2)); d = np.abs(np.diff(mean))
cut_frames = {int(round(c * fps)) for c in D['cuts']}
near_cut = lambda i: any(abs(i + 1 - c) <= 1 for c in cut_frames)
jumps = [(round((i + 1) / fps, 2), round(float(d[i]), 1)) for i in range(len(d)) if d[i] > 10 and not near_cut(i)]
# flashes: pairs of opposing luminance changes > 10% of range within a second (WCAG: max 3 per second)
big = [i for i in range(len(d)) if d[i] > 0.1 * 255]
max_per_sec = max([sum(1 for j in big if i <= j < i + fps) for i in range(len(d))] or [0])
report['flicker'] = {'mean_luma_jumps_not_at_cuts': jumps, 'max_large_changes_per_second': int(max_per_sec),
                     'ok': bool(not jumps and max_per_sec <= 3)}

# 3. contrast (9:16 layout boxes, px at 1080x1920) — only for 9:16 renders
dims = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', final], capture_output=True, text=True).stdout.strip()
if dims != '1080,1920':
    print(json.dumps(report, indent=1, ensure_ascii=False, default=float)); sys.exit(0)
def lin(c):
    c = np.asarray(c, np.float32) / 255
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def L(rgb):
    l = lin(rgb); return 0.2126 * l[..., 0] + 0.7152 * l[..., 1] + 0.0722 * l[..., 2]
def contrast(a, b):
    hi, lo = max(a, b), min(a, b); return (hi + 0.05) / (lo + 0.05)
plate_a, plate_rgb = 0.62, np.array([12, 12, 12], np.float32)
groups = {  # name: (box x0,y0,x1,y1), times, text colours
    'AI label': ((64, 226, 270, 282), [1, 4.5, 7.6, 13.6, 19.6, 24.6], {'white 92%': (235, 235, 235)}),
    'status': ((740, 208, 1016, 392), [1, 6.6, 11.6, 18.6, 23.6], {'white': (255, 255, 255), 'orange ring': (255, 106, 19)}),
    'hook': ((64, 1180, 1016, 1440), [0.6, 1.5, 2.5, 3.3], {'white': (255, 255, 255)}),
    'captions / card': ((64, 1110, 624, 1440), [1.0, 2.5, 6.0, 7.9, 9.6, 11.1, 12.1, 15.1, 17.6, 19.1, 20.6, 22.6, 24.1], {'white': (255, 255, 255), 'orange accent bar (non-text)': (255, 106, 19)}),
}
res = {}
for name, (box, times, colours) in groups.items():
    worst = {}
    for t in [t for t in times if t < D['duration'] - 0.1]:  # shorter cuts (e.g. the silent version)
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', base, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                             capture_output=True).stdout
        img = np.frombuffer(raw, np.uint8).reshape(1920, 1080, 3).astype(np.float32)
        x0, y0, x1, y1 = box; px = img[y0:y1, x0:x1].reshape(-1, 3)
        # near-brightest film pixel under the group, then the plate blended over it the way the
        # browser/ffmpeg blend (in sRGB), then its luminance
        lum = L(px); bright_px = px[np.argsort(lum)[int(0.98 * (len(lum) - 1))]]
        bg = float(L((plate_a * plate_rgb + (1 - plate_a) * bright_px)[None])[0])
        for cname, rgb in colours.items():
            c = contrast(float(L(np.array([rgb], np.float32))[0]), bg)
            worst[cname] = min(worst.get(cname, 99), round(c, 2))
    res[name] = worst
report['contrast_worst'] = res
report["contrast_ok"] = bool(all(v >= 4.5 for g, w in res.items() for k, v in w.items() if "ring" not in k and "non-text" not in k))
print(json.dumps(report, indent=1, ensure_ascii=False, default=float))
