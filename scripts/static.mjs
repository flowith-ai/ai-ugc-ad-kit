// Still ads from film frames: node scripts/static.mjs --out ../stills
import { chromium } from 'playwright-core';
import { execFileSync } from 'node:child_process';
import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os';
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const out = path.resolve(process.argv[process.argv.indexOf('--out') + 1]); fs.mkdirSync(out, { recursive: true });
const S = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/static.json'), 'utf8'));
const exe = path.join(os.homedir(), 'Library/Caches/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-mac-arm64/chrome-headless-shell');
const b = await chromium.launch({ executablePath: process.env.CHROME || (fs.existsSync(exe) ? exe : undefined) });
for (const p of S.picks) {
  const frame = path.join(ROOT, 'build', `still-${p.id}.png`);
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-ss', String(p.t), '-i', path.join(ROOT, 'build/base-9x16.mp4'), '-frames:v', '1', frame]);
  for (const [w, h] of S.sizes) for (const lang of ['en', 'zh']) {
    const pg = await b.newPage({ viewport: { width: w, height: h } });
    await pg.goto('file://' + path.join(ROOT, 'motion/static.html'));
    await pg.evaluate(a => window.draw(...a), ['file://' + frame, p.focusY, p[lang], S.chip[lang], S.disclosure[lang], h]);
    await pg.screenshot({ path: path.join(out, `BENCHMILK_still_${p.id}_${w}x${h}_${lang.toUpperCase()}.jpg`), type: 'jpeg', quality: 92 });
    await pg.close();
  }
}
await b.close(); console.log('stills done');
