// Self-check: render sample frames (args) to out/stills and tile them into out/sheet.jpg
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition, openBrowser} from '@remotion/renderer';
import {execFileSync} from 'node:child_process';
import fs from 'node:fs';
const frames = process.argv.slice(2).map(Number);
fs.rmSync('out/stills', {recursive: true, force: true});
fs.mkdirSync('out/stills', {recursive: true});
const serveUrl = await bundle({entryPoint: 'src/index.ts'});
const exe = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
const browser = await openBrowser('chrome', {browserExecutable: exe});
const composition = await selectComposition({serveUrl, id: 'Reveal', puppeteerInstance: browser});
for (const f of frames) {
  await renderStill({composition, serveUrl, frame: f, puppeteerInstance: browser, imageFormat: 'jpeg', jpegQuality: 85,
    output: `out/stills/${String(f).padStart(4, '0')}.jpg`});
  process.stdout.write(f + ' ');
}
await browser.close({silent: true});
const cols = Math.min(4, frames.length);
execFileSync('ffmpeg', ['-v', 'error', '-y', '-pattern_type', 'glob', '-i', 'out/stills/*.jpg', '-vf',
  `scale=960:-1,tile=${cols}x${Math.ceil(frames.length / cols)}`, '-q:v', '3', 'out/sheet.jpg']);
