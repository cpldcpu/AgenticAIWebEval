// Source audit of the known Latent loader patterns. No builds or writes.
import { readdirSync, readFileSync, existsSync, statSync } from 'node:fs';

const root = new URL('../', import.meta.url);
const rows = [];
for (const base of [root, new URL('no-distribution/', root)]) {
  if (!existsSync(base)) continue;
  for (const dir of readdirSync(base).filter(name => /^\d+_/.test(name))) {
    const folder = new URL(dir + '/', base);
    for (const src of readdirSync(folder).filter(name => /^src(_.*)?$/.test(name))) {
      const file = new URL(src + '/main.js', folder);
      if (!existsSync(file)) continue;
      const variant = src.slice(3);
      const html = new URL('intro' + variant + '.html', folder);
      const source = readFileSync(file, 'utf8');
      const flags = [];
      if (source.includes('FRAME_PACER()')) flags.push('shared cap');
      else if (source.includes('requestAnimationFrame')) flags.push('check cap');
      else flags.push('inspect manually');
      if (/fr\(\(q - z\) \/ 1e3\);\s*requestAnimationFrame\(L\);\s*};/.test(source))
        flags.push('unconditional loop');
      if (source.includes('++frames')) flags.push('adaptive resolution');
      rows.push({demo: dir + variant, free: existsSync(html) ? 8192 - statSync(html).size : '-', flags: flags.join(', ')});
    }
  }
}
console.table(rows.sort((a,b) => a.demo.localeCompare(b.demo)));
