"""A 30 s, 120 BPM backing track made in code (no samples, no library music).
usage: python beat.py out.wav [seconds] [bpm]
kick on every beat, clap on 2 and 4, closed hats on 8ths, a sub-bass line, a soft pad,
a short noise riser before each section change and a clean stop at the end."""
import sys, wave
import numpy as np

out = sys.argv[1]; dur = float(sys.argv[2]) if len(sys.argv) > 2 else 30.0
bpm = float(sys.argv[3]) if len(sys.argv) > 3 else 120.0
SR = 48000; beat = 60 / bpm; n = int(dur * SR)
mix = np.zeros(n, np.float32); rng = np.random.default_rng(7)
t_ = lambda d: np.arange(int(d * SR)) / SR

def add(sig, at, gain=1.0):
    i = int(at * SR); j = min(n, i + len(sig))
    if i < n: mix[i:j] += gain * sig[:j - i]

def kick():
    t = t_(0.35); f = 45 + 110 * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)

def clap():
    t = t_(0.18); nz = rng.standard_normal(len(t))
    nz = np.convolve(nz, np.ones(6) / 6, 'same') - np.convolve(nz, np.ones(40) / 40, 'same')  # band-ish
    return nz * np.exp(-t * 22)

def hat(open_=False):
    t = t_(0.12 if open_ else 0.04); nz = rng.standard_normal(len(t))
    nz = nz - np.convolve(nz, np.ones(8) / 8, 'same')  # high-pass
    return nz * np.exp(-t * (18 if open_ else 70))

def bass(freq, d):
    t = t_(d); env = np.minimum(1, t / 0.01) * np.exp(-t * 2.2)
    return (np.sin(2 * np.pi * freq * t) + 0.25 * np.sin(4 * np.pi * freq * t)) * env

def pad(freqs, d):
    t = t_(d); env = np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.4)
    return sum(np.sin(2 * np.pi * f * t + k) for k, f in enumerate(freqs)) / len(freqs) * env

def riser(d):
    t = t_(d); nz = rng.standard_normal(len(t)); nz = nz - np.convolve(nz, np.ones(4) / 4, 'same')
    return nz * (t / d) ** 2

# section starts (seconds) — keep in sync with data/showcase.json
sections = [0.0, 2.0, 9.5, 15.5, 21.5, 26.5]
roots = [55.0, 55.0, 43.65, 49.0, 41.2, 55.0]          # A1 A1 F1 G1 E1 A1
chords = [[220, 261.6, 329.6], [220, 261.6, 329.6], [174.6, 220, 261.6], [196, 246.9, 293.7], [164.8, 207.7, 246.9], [220, 261.6, 329.6]]
nb = int(dur / beat)
end_stop = 26.5  # drums stop for the end card; pad rings out
for b in range(nb):
    at = b * beat
    if at >= end_stop: break
    sec = max(i for i, s in enumerate(sections) if at >= s - 1e-6)
    add(kick(), at, 0.9)
    if b % 2 == 1: add(clap(), at, 0.35)
    add(hat(), at + beat / 2, 0.18); add(hat(), at, 0.10)
    if b % 4 == 3: add(hat(True), at + beat / 2, 0.12)
    add(bass(roots[sec], beat * 0.9), at, 0.45 if b % 2 == 0 else 0.30)
for i, s in enumerate(sections):
    e = sections[i + 1] if i + 1 < len(sections) else dur
    add(pad([f / 2 for f in chords[i]], e - s), s, 0.10 if i < 5 else 0.16)
    if 0 < i < 5: add(riser(1.0), s - 1.0, 0.08)
add(kick(), end_stop, 1.0)  # one last hit on the end card
mix *= 0.5 / max(1e-6, np.abs(mix).max())
fade = int(0.8 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
with wave.open(out, 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
print('wrote', out, round(dur, 2), 's')
