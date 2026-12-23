#!/usr/bin/env node
// scrollshot.mjs: checkpoint screenshots for a scroll-driven page.
// Usage: node scripts/scrollshot.mjs --url http://localhost:5173 --out shots
//        node scripts/scrollshot.mjs --self-test
import { mkdir, writeFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import path from 'node:path';

const CHECKPOINTS = [0, 25, 50, 75, 100];
const VIEWPORTS = [
  { name: 'desktop', width: 1440, height: 900 },
  { name: 'phone', width: 390, height: 844 },
];

export function stoppedBetween(hashes) {
  const stops = [];
  for (let i = 1; i < hashes.length; i++) {
    if (hashes[i] === hashes[i - 1]) stops.push([CHECKPOINTS[i - 1], CHECKPOINTS[i]]);
  }
  return stops;
}

function selfTest() {
  const moving = ['a', 'b', 'c', 'd', 'e'];
  const held = ['a', 'b', 'b', 'd', 'e'];
  const ok1 = stoppedBetween(moving).length === 0;
  const ok2 = JSON.stringify(stoppedBetween(held)) === JSON.stringify([[25, 50]]);
  console.log(`self-test moving: ${ok1 ? 'pass' : 'FAIL'}`);
  console.log(`self-test hold detected at 25 to 50: ${ok2 ? 'pass' : 'FAIL'}`);
  process.exit(ok1 && ok2 ? 0 : 1);
}

function arg(name, fallback) {
  const i = process.argv.indexOf(name);
  return i >= 0 && process.argv[i + 1] ? process.argv[i + 1] : fallback;
}

if (process.argv.includes('--self-test')) selfTest();
if (process.argv.includes('--help') || process.argv.includes('-h')) {
  console.log('Usage: node scripts/scrollshot.mjs --url <url> --out <dir>');
  console.log('       node scripts/scrollshot.mjs --self-test');
  console.log('Needs Playwright in the project: npm i -D playwright && npx playwright install chromium');
  process.exit(0);
}

const url = arg('--url', 'http://localhost:5173');
const out = arg('--out', 'shots');

let chromium;
try {
  ({ chromium } = await import('playwright'));
} catch {
  console.log('verdict: INCONCLUSIVE');
  console.log('reason: playwright is not installed in this project');
  console.log('fix: npm i -D playwright && npx playwright install chromium');
  process.exit(2);
}

await mkdir(out, { recursive: true });
const browser = await chromium.launch();
const report = { url, viewports: {}, errors: [] };

for (const vp of VIEWPORTS) {
  const page = await browser.newPage({ viewport: { width: vp.width, height: vp.height } });
  page.on('console', (m) => { if (m.type() === 'error') report.errors.push(`${vp.name}: ${m.text()}`); });
  page.on('pageerror', (e) => report.errors.push(`${vp.name}: ${e.message}`));
  await page.goto(url, { waitUntil: 'networkidle' });
  const hashes = [];
  const sideways = [];
  for (const pct of CHECKPOINTS) {
    await page.evaluate((p) => {
      const max = document.documentElement.scrollHeight - innerHeight;
      scrollTo(0, max * p / 100);
    }, pct);
    await page.waitForTimeout(350);
    const file = path.join(out, `${vp.name}-${pct}.png`);
    const buf = await page.screenshot({ path: file });
    hashes.push(createHash('sha256').update(buf).digest('hex'));
    sideways.push(await page.evaluate(() => document.documentElement.scrollWidth - innerWidth));
  }
  report.viewports[vp.name] = { hashes, sideways, stopped: stoppedBetween(hashes) };
  await page.close();
}

await browser.close();
await writeFile(path.join(out, 'report.json'), JSON.stringify(report, null, 2));
const stopped = Object.entries(report.viewports).flatMap(([k, v]) => v.stopped.map((s) => `${k} ${s[0]} to ${s[1]}`));
console.log(`shots: ${out} (${CHECKPOINTS.length} checkpoints x ${VIEWPORTS.length} viewports)`);
console.log(`console errors: ${report.errors.length ? report.errors.join(' | ') : 'none'}`);
console.log(`pinned stage stopped: ${stopped.length ? stopped.join(', ') + ' (explain holds, or FAIL)' : 'none'}`);
console.log('verdict: read the shots, then write PASS, FAIL or INCONCLUSIVE in checks.md format');
