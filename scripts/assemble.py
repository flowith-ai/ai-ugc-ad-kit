"""Cut the Muse clips into one 9:16 base film (no text) + a fixed audio track.
usage: python assemble.py data/edit.json out_dir
writes base.mp4 (1080x1920, video only) and base.wav (48 kHz mono, before loudness)."""
import json, subprocess, sys, os
import numpy as np

SR = 48000
edl = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
root = os.path.dirname(os.path.dirname(os.path.abspath(sys.argv[1])))
P = lambda p: os.path.join(root, p)

def load_audio(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()

def fade(x, ms=10):
    n = min(len(x) // 2, int(SR * ms / 1000))
    if n:
        r = np.linspace(0, 1, n, dtype=np.float32); x[:n] *= r; x[-n:] *= r[::-1]
    return x

def beep(at_len):
    t = np.arange(int(SR * 0.09)) / SR
    tone = 0.28 * np.sin(2 * np.pi * 2400 * t).astype(np.float32); tone = fade(tone, 6)
    gap = np.zeros(int(SR * 0.07), np.float32)
    return np.concatenate([tone, gap, tone])

S = lambda s: int(round(s * SR))
fixes = edl.get('audioFixes', [])
tracks = []
for seg in edl['segments']:
    a = load_audio(P(seg['src']))
    full = a.copy()
    for f in [f for f in fixes if f['seg'] == seg['id']]:
        if f['type'] == 'move':
            piece = full[S(f['from'][0]):S(f['from'][1])].copy(); fade(piece, 15)
            d0, d1 = S(f['duckFrom'][0]), min(len(a), S(f['duckFrom'][1]))
            env = np.ones(d1 - d0, np.float32) * f['duck']; k = min(len(env) // 2, S(0.03))
            env[:k] = np.linspace(1, f['duck'], k); env[-k:] = np.linspace(f['duck'], 1, k)
            a[d0:d1] *= env
            f['_piece'] = piece
        elif f['type'] == 'duck':  # turn a short sound down (e.g. a murmur that could read as a word)
            d0, d1 = S(f['range'][0]), min(len(a), S(f['range'][1]))
            env = np.ones(d1 - d0, np.float32) * f['gain']; k = min(len(env) // 2, S(0.04))
            env[:k] = np.linspace(1, f['gain'], k); env[-k:] = np.linspace(f['gain'], 1, k)
            a[d0:d1] *= env
    seg_len = S(seg['out'] - seg['in']) + S(seg.get('hold', 0))
    body = a[S(seg['in']):S(seg['out'])] * np.float32(10 ** (seg.get('gainDb', 0) / 20))
    track = np.zeros(seg_len + S(1.0), np.float32)
    track[:len(body)] = fade(body.copy(), 8)
    for f in [f for f in fixes if f['seg'] == seg['id']]:
        if f['type'] == 'move':
            at = S(f['to'] - seg['in']); pc = f['_piece']
            track[at:at + len(pc)] += pc
        elif f['type'] == 'beep':
            b = beep(0); at = S(f['at'] - seg['in']); track[at:at + len(b)] += b
        elif f['type'] == 'holdAudio':
            amb = full[S(f['from'][0]):S(f['from'][1])].copy()
            n = min(len(amb), S(seg['hold'])); amb = amb[:n]
            amb *= np.linspace(1, 0, n, dtype=np.float32) ** 1.5
            at = S(seg['out'] - seg['in']); track[at:at + n] += amb * 0.7
    tracks.append(track[:seg_len])
audio = np.concatenate(tracks)
import wave
with wave.open(os.path.join(out, 'base.wav'), 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(audio, -1, 1) * 32767).astype(np.int16).tobytes())

# video: trim, fill 1080x1920, 24 fps, hold the last frame of a segment with a blur fade-in
fps = edl['fps']; inputs = []; parts = []
for i, seg in enumerate(edl['segments']):
    inputs += ['-i', P(seg['src'])]
    ch = (f"[{i}:v]trim={seg['in']}:{seg['out']},setpts=PTS-STARTPTS,fps={fps},"
          f"scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1")
    if seg.get('hold'):
        dur = seg['out'] - seg['in']
        ch += f",tpad=stop_mode=clone:stop_duration={seg['hold']}"
        if seg.get('holdBlur'):
            ch += (f",split[s{i}a][s{i}b];[s{i}b]boxblur=28:2,eq=brightness=-0.10,format=yuva420p,"
                   f"fade=t=in:st={dur - 0.05}:d=0.35:alpha=1[s{i}c];[s{i}a][s{i}c]overlay")
    parts.append(ch + f"[v{i}]")
fc = ';'.join(parts) + ';' + ''.join(f'[v{i}]' for i in range(len(parts))) + f"concat=n={len(parts)}:v=1:a=0,format=yuv420p[v]"
subprocess.run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', fc, '-map', '[v]',
                '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-pix_fmt', 'yuv420p', os.path.join(out, 'base.mp4')], check=True)
print('total', round(len(audio) / SR, 3), 's')
