// Sweep internal supersampling and reflection bounces on the real dev renderer.
import { createRequire } from 'node:module';
import { writeFileSync } from 'node:fs';
const puppeteer = createRequire(new URL('../tools/build.mjs', import.meta.url))('puppeteer-core');
const browser = await puppeteer.launch({
  executablePath: process.env.BROWSER || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  headless: 'new', protocolTimeout: 600000,
  args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']
});
try {
  const page = await browser.newPage();
  await page.setViewport({ width: 1920, height: 1080 });
  await page.evaluateOnNewDocument(() => { window.CAP = 1; window.CAPW = 1920; window.CAPH = 1080; window.SS = 1; window.QUAL = 5; });
  await page.goto(new URL('dev.html', import.meta.url).href);
  await page.waitForFunction(() => window.fr && window.profile, { timeout: 120000 });
  const configs = [[.75,6],[1,6],[1.5,6],[2,6],[2.5,6],[3,6],[1,5],[1.5,5],[2,4],[2,5],[2.5,4],[2.5,5],[3,4],[3,5]];
  const report = [];
  for (const [ss, q] of configs) {
    const rows = await page.evaluate((ss, q) => {
      profile(ss, q);
      const px = new Uint8Array(4), times = [10, 24, 36, 50], out = [];
      for (let i = 0; i < 3; i++) { fr(10 + i / 60); gl.readPixels(0, 0, 1, 1, 6408, 5121, px); }
      for (const t of times) {
        const a = [];
        for (let i = 0; i < 12; i++) {
          const t0 = performance.now();
          fr(t + i / 60); gl.readPixels(0, 0, 1, 1, 6408, 5121, px);
          a.push(performance.now() - t0);
        }
        a.sort((x, y) => x - y);
        out.push({ t, median: +a[6].toFixed(2), max: +a[11].toFixed(2) });
      }
      gl.bindFramebuffer(36160, fbo);
      const status = gl.checkFramebufferStatus(36160);
      gl.bindFramebuffer(36160, null);
      return { out, status, error: gl.getError() };
    }, ss, q);
    const row = { ss, q, ...rows }; report.push(row);
    console.log(`SS ${ss} Q ${q} fbo ${rows.status} err ${rows.error} ` + rows.out.map(r => `t${r.t} ${r.median}/${r.max}ms`).join('  '));
  }
  writeFileSync(new URL('profile.json', import.meta.url), JSON.stringify(report, null, 2));
} finally { await browser.close(); }
