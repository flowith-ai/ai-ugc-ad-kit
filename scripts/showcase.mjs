// Render the 30 s kit launch film: motion/showcase.html frame by frame + the code-made beat, normalised to -14 LUFS.
//   node scripts/showcase.mjs --ratio 9x16 --out ../showcase_9x16.mp4        (--stills 1,5,12 for preview frames)
import { chromium } from 'playwright-core';
import { spawn, execFileSync } from 'node:child_process';
import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os';

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const args = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => (v.startsWith('--') ? a.concat([[v.slice(2), arr[i + 1]]]) : a), []));
const ratio = args.ratio || '9x16', SIZE = { '9x16': [1080, 1920], '16x9': [1920, 1080] }[ratio];
const data = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/showcase.json'), 'utf8'));
const fps = data.fps, N = Math.round(data.duration * fps), B = p => path.join(ROOT, 'build-showcase', p);
const ff = (...a) => execFileSync('ffmpeg', ['-v', 'error', '-y', ...a], { stdio: 'inherit' });
function chromePath() {
  if (process.env.CHROME) return process.env.CHROME;
  const c = path.join(os.homedir(), 'Library/Caches/ms-playwright');
  for (const d of fs.existsSync(c) ? fs.readdirSync(c).sort().reverse() : []) {
    const p = path.join(c, d, 'chrome-headless-shell-mac-arm64/chrome-headless-shell');
    if (d.startsWith('chromium_headless_shell') && fs.existsSync(p)) return p;
  }
}
// audio once: beat -> -14 LUFS with a true-peak limiter
const aud = B('audio.m4a');
if (!args.stills && !fs.existsSync(aud)) {
  execFileSync(process.env.PYTHON || 'python3',  // needs numpy; set PYTHON=/path/to/venv/bin/python if needed
    [path.join(ROOT, 'scripts/beat.py'), B('beat.wav'), String(data.duration), String(data.bpm)], { stdio: 'inherit' });
  const lufs = f => { const m = execFileSync('sh', ['-c', `ffmpeg -hide_banner -nostats -i "${f}" -af ebur128 -f null - 2>&1`]).toString(); return parseFloat(m.slice(m.lastIndexOf('Summary:')).match(/I:\s+(-?[\d.]+) LUFS/)[1]); };
  let gain = -14 - lufs(B('beat.wav'));
  for (let k = 0; k < 3; k++) {
    ff('-i', B('beat.wav'), '-af', `volume=${gain.toFixed(2)}dB,aresample=192000,alimiter=limit=0.84:attack=2:release=40:level=false,aresample=48000`, '-ac', '2', '-c:a', 'aac', '-b:a', '192k', aud);
    const got = lufs(aud); if (Math.abs(got + 14) <= 0.3) break; gain += -14 - got;
  }
}
const browser = await chromium.launch({ executablePath: chromePath(), args: ['--allow-file-access-from-files'] });
const page = await browser.newPage({ viewport: { width: SIZE[0], height: SIZE[1] } });
await page.goto('file://' + path.join(ROOT, 'motion/showcase.html'));
await page.evaluate(([d, o]) => window.setup(d, o), [data, { ratio }]);
const shot = () => page.screenshot({ type: 'png' });
if (args.stills) {
  fs.mkdirSync(args.out, { recursive: true });
  for (const s of args.stills.split(',').map(Number)) {
    await page.evaluate(t => window.renderAt(t), s); await page.waitForTimeout(30);
    fs.writeFileSync(path.join(args.out, `${ratio}-${s.toFixed(2)}.png`), await shot());
  }
  await browser.close(); process.exit(0);
}
const enc = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'png', '-i', '-', '-i', aud,
  '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-r', String(fps),
  '-c:a', 'copy', '-shortest', '-movflags', '+faststart', path.resolve(args.out)], { stdio: ['pipe', 'inherit', 'inherit'] });
for (let i = 0; i < N; i++) {
  await page.evaluate(t => window.renderAt(t), i / fps);
  await page.evaluate(() => Promise.all([...document.images].filter(im => !im.complete).map(im => new Promise(r => { im.onload = im.onerror = r; }))));
  const buf = await shot(); if (!enc.stdin.write(buf)) await new Promise(r => enc.stdin.once('drain', r));
}
enc.stdin.end(); await new Promise(r => enc.on('close', r)); await browser.close();
console.log(path.basename(args.out), N, 'frames');
