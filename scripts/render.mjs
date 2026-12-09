// Render one ad variant: base film (per ratio) + code overlay + loudness-normalised audio.
//   node scripts/render.mjs --ratio 9x16 --lang en --hook a --out ../out.mp4
//   node scripts/render.mjs --ratio 9x16 --lang en --hook a --stills 1,5.2,16 --out ../stills/   (preview frames)
// Needs: build/base.mp4 + build/base.wav from scripts/assemble.py, ffmpeg, a Chromium (CHROME env or Playwright cache).
import { chromium } from 'playwright-core';
import { spawn, execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const args = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => (v.startsWith('--') ? a.concat([[v.slice(2), arr[i + 1]]]) : a), []));
const ratio = args.ratio || '9x16', lang = args.lang || 'en', hook = args.hook || 'a';
const data = JSON.parse(fs.readFileSync(path.join(ROOT, args.data || 'data/benchmilk.json'), 'utf8'));
const SIZE = { '9x16': [1080, 1920], '1x1': [1080, 1080], '16x9': [1920, 1080] }[ratio];
const fps = data.fps, N = Math.round(data.duration * fps);
const B = p => path.join(ROOT, args.build || 'build', p);  // --build build-silent for another cut
const ff = (...a) => execFileSync('ffmpeg', ['-v', 'error', '-y', ...a], { stdio: 'inherit' });

function chromePath() {
  if (process.env.CHROME) return process.env.CHROME;
  const c = path.join(os.homedir(), 'Library/Caches/ms-playwright');
  for (const d of fs.existsSync(c) ? fs.readdirSync(c).sort().reverse() : []) {
    const p = path.join(c, d, 'chrome-headless-shell-mac-arm64/chrome-headless-shell');
    if (d.startsWith('chromium_headless_shell') && fs.existsSync(p)) return p;
  }
  return undefined; // let playwright-core try its default
}

// base film for this ratio (video only)
function base() {
  const out = B(`base-${ratio}.mp4`);
  if (fs.existsSync(out) && fs.statSync(out).mtimeMs > fs.statSync(B('base.mp4')).mtimeMs) return out;
  if (ratio === '9x16') { fs.copyFileSync(B('base.mp4'), out); return out; }
  const fc = ratio === '1x1'
    // keep source rows 14%–80% (face to tub), fill the sides with a blurred copy
    ? '[0:v]split[a][b];[a]crop=1080:1080:0:420,boxblur=30:2,eq=brightness=-0.14[bg];' +
      '[b]crop=1080:1267:0:269,scale=-2:1080:flags=lanczos[fg];[bg][fg]overlay=(W-w)/2:0,setsar=1[v]'
    : '[0:v]split[a][b];[a]scale=1920:-2,crop=1920:1080:0:(ih-1080)/2,boxblur=40:2,eq=brightness=-0.22[bg];' +
      '[b]scale=-2:1080:flags=lanczos[fg];[bg][fg]overlay=(W-w)/2:0,setsar=1[v]';
  ff('-i', B('base.mp4'), '-filter_complex', fc, '-map', '[v]', '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', out);
  return out;
}

// audio: measure integrated loudness, apply plain gain to -14 LUFS, then a true-peak limiter at -1.5 dBTP
function audio() {
  const out = B('audio.m4a');
  if (fs.existsSync(out) && fs.statSync(out).mtimeMs > fs.statSync(B('base.wav')).mtimeMs) return out;
  const lufs = f => {
    const m = execFileSync('sh', ['-c', `ffmpeg -hide_banner -nostats -i "${f}" -af ebur128 -f null - 2>&1`]).toString();
    return parseFloat(m.slice(m.lastIndexOf('Summary:')).match(/I:\s+(-?[\d.]+) LUFS/)[1]);
  };
  // the limiter takes a little off the loud words, so measure the result and correct the gain (twice at most)
  let gain = -14 - lufs(B('base.wav'));
  for (let k = 0; k < 3; k++) {
    ff('-i', B('base.wav'), '-af', `volume=${gain.toFixed(2)}dB,aresample=192000,alimiter=limit=0.84:attack=2:release=40:level=false,aresample=48000`,
       '-ac', '2', '-c:a', 'aac', '-b:a', '192k', out);
    const got = lufs(out);
    if (Math.abs(got + 14) <= 0.3) break;
    gain += -14 - got;
  }
  return out;
}

// build the base film first: a long synchronous ffmpeg run would stall the browser connection
const baseVid = base();
const browser = await chromium.launch({ executablePath: chromePath() });
const page = await browser.newPage({ viewport: { width: SIZE[0], height: SIZE[1] } });
await page.goto('file://' + path.join(ROOT, args.overlay || 'motion/overlay.html'));  // --overlay motion/overlay-clean.html
await page.evaluate(([d, o]) => window.setup(d, o), [data, { ratio, lang, hook }]);
const shot = () => page.screenshot({ omitBackground: true, type: 'png' });

if (args.stills) {
  fs.mkdirSync(args.out, { recursive: true });
  for (const s of args.stills.split(',').map(Number)) {
    await page.evaluate(t => window.renderAt(t), s);
    const ov = path.join(os.tmpdir(), `ov-${s}.png`); fs.writeFileSync(ov, await shot());
    ff('-ss', String(s), '-i', baseVid, '-i', ov, '-filter_complex', '[0:v][1:v]overlay=0:0', '-frames:v', '1',
       path.join(args.out, `${ratio}-${lang}-${hook}-${s.toFixed(2)}.jpg`));
  }
  await browser.close(); process.exit(0);
}

const aud = audio();
fs.mkdirSync(path.dirname(path.resolve(args.out)), { recursive: true });
const enc = spawn('ffmpeg', ['-v', 'error', '-y', '-i', baseVid, '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'png', '-i', '-',
  '-i', aud, '-filter_complex', '[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]', '-map', '[v]', '-map', '2:a',
  '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-r', String(fps),
  '-c:a', 'copy', '-shortest', '-movflags', '+faststart', path.resolve(args.out)], { stdio: ['pipe', 'inherit', 'inherit'] });
const t0 = Date.now();
for (let i = 0; i < N; i++) {
  await page.evaluate(t => window.renderAt(t), i / fps);
  const buf = await shot();
  if (!enc.stdin.write(buf)) await new Promise(r => enc.stdin.once('drain', r));
}
enc.stdin.end();
await new Promise(r => enc.on('close', r));
await browser.close();
console.log(`${path.basename(args.out)}  ${N} frames  ${((Date.now() - t0) / 1000).toFixed(1)} s`);
