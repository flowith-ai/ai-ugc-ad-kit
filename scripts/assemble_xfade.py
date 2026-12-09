"""Build a base film from groups of clips: clips inside a group are joined with a short cross-fade
(used when a clip continues from the previous clip's last frame), groups are joined with a hard cut.
usage: python assemble_xfade.py data/edit-x.json out_dir   ->  out_dir/base.mp4 (1080x1920, video only), base.wav
edit: {"fps": 24, "xfade": 0.17, "groups": [[{"src": "...", "in": 0, "out": 5, "gainDb": 12}, ...], ...]}"""
import json, os, subprocess, sys
import numpy as np

SR = 48000
edl = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
root = os.path.dirname(os.path.dirname(os.path.abspath(sys.argv[1])))
P = lambda p: os.path.join(root, p)
fps, xf = edl['fps'], edl.get('xfade', 0.17)

def audio(c):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(c['in']), '-t', str(c['out'] - c['in']), '-i', P(c['src']),
                          '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32).copy() * np.float32(10 ** (c.get('gainDb', 0) / 20))
    n = int(round((c['out'] - c['in']) * SR)); a = np.pad(a, (0, max(0, n - len(a))))[:n]
    return a

tracks, inputs, chains, gl = [], [], [], []
k = 0
for g, group in enumerate(edl['groups']):
    # audio: equal-power cross-fade inside the group
    acc = audio(group[0]); nx = int(round(xf * SR)); ramp = np.linspace(0, 1, nx, dtype=np.float32)
    for c in group[1:]:
        b = audio(c)
        acc = np.concatenate([acc[:-nx], acc[-nx:] * np.cos(ramp * np.pi / 2) + b[:nx] * np.sin(ramp * np.pi / 2), b[nx:]])
    tracks.append(acc)
    # video: xfade chain inside the group
    labels, length = [], 0.0
    for j, c in enumerate(group):
        inputs += ['-i', P(c['src'])]
        lab = f'c{k}'
        chains.append(f"[{k}:v]trim={c['in']}:{c['out']},setpts=PTS-STARTPTS,fps={fps},"
                      f"scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,format=yuv420p[{lab}]")
        d = c['out'] - c['in']
        if j == 0:
            cur, length = lab, d
        else:
            nl = f'g{g}x{j}'
            chains.append(f"[{cur}][{lab}]xfade=transition=fade:duration={xf}:offset={length - xf:.4f}[{nl}]")
            cur, length = nl, length + d - xf
        k += 1
    gl.append((cur, length))
fc = ';'.join(chains) + ';' + ''.join(f'[{c}]' for c, _ in gl) + f'concat=n={len(gl)}:v=1:a=0,format=yuv420p[v]'
subprocess.run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', fc, '-map', '[v]', '-c:v', 'libx264', '-crf', '14',
                '-preset', 'medium', '-pix_fmt', 'yuv420p', '-r', str(fps), os.path.join(out, 'base.mp4')], check=True)
a = np.concatenate(tracks)
import wave
with wave.open(os.path.join(out, 'base.wav'), 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())
cuts = [0.0]
for _, L in gl[:-1]: cuts.append(round(cuts[-1] + L, 3))
print('total', round(len(a) / SR, 3), 's; group starts', cuts)
