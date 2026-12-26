// Frame time after warm-up: median and worst of 24 frames at 60 fps steps.
//   node tools/perf.mjs <introDir> <t1,t2,...> [height=1440] ["regex=>replacement"]
// The replacement changes the shader source on the fly, to see what one feature costs. Close other GPU programs first.
import { openDev } from './page.mjs';
const [, , dir, list, height = 1440, change = ''] = process.argv, [from, to] = change.split('=>');
const { browser, page } = await openDev(dir, Math.round(height * 16 / 9), page => page.evaluateOnNewDocument((from, to) => {
  if (to === undefined || to === null) return;
  const proto = WebGL2RenderingContext.prototype, source = proto.shaderSource;
  proto.shaderSource = function (s, text) { const changed = text.replace(new RegExp(from), to); if (changed !== text) window.hits = (window.hits || 0) + 1; source.call(this, s, changed); };
}, from, to));
try {
  if (to !== undefined) console.log('shaders changed:', await page.evaluate(() => window.hits || 0));
  for (const t of list.split(',').map(Number)) console.log('t=' + t, await page.evaluate(t => {
    const ms = [];
    warm(t, 20);
    for (let i = 1; i <= 24; i++) { const s = performance.now(); fr(t + i / 60); finish(); ms.push(performance.now() - s); }
    ms.sort((a, b) => a - b);
    return `median ${ms[12].toFixed(1)} ms, worst ${ms[23].toFixed(1)} ms`;
  }, t));
} finally { await browser.close(); }
