// Builds the slöp website into _site/ from the intro folders.
//   node site/build.mjs               real vote counts if GITHUB_TOKEN and giscus are set, else zero
//   node site/build.mjs --demo-votes  invented vote counts, to judge the layout
import fs from 'node:fs';
import path from 'node:path';
import { execSync } from 'node:child_process';

// PNG screenshots become JPGs on the site (about a tenth of the size). Without sharp (npm ci --prefix site) they stay PNG.
const sharp = await import('sharp').then(m => m.default, () => console.warn('  sharp is missing, run "npm ci --prefix site": PNGs are copied as they are'));

const here = import.meta.dirname, root = path.resolve(here, '..'), out = path.join(root, '_site');
const cfg = JSON.parse(fs.readFileSync(path.join(here, 'config.json'), 'utf8'));
const demo = process.argv.includes('--demo-votes');
const gh = `https://github.com/${cfg.repo}`;
const home = `https://${cfg.repo.split('/')[0]}.github.io/${cfg.repo.split('/')[1]}/`; // where the site is published

const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const read = f => fs.existsSync(f) ? fs.readFileSync(f, 'utf8').replace(/\r\n/g, '\n').replace(/^\uFEFF/, '') : '';
const slug = s => s.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
const num = n => n.toLocaleString('en-US');

// ---------- a small Markdown renderer (enough for the intro readmes) ----------
function inline(s, fix) {
  const keep = [], hold = h => `\u0000${keep.push(h) - 1}\u0000`;
  s = s.replace(/`([^`]+)`/g, (_, c) => hold(`<code>${esc(c)}</code>`));
  s = esc(s);
  s = s.replace(/!\[([^\]]*)\]\(([^)\s]+)\)/g, (_, a, u) => hold(`<img loading="lazy" src="${fix(u, true)}" alt="${a}">`));
  s = s.replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, (_, t, u) => hold(`<a href="${fix(u)}">`) + t + '</a>');
  s = s.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>').replace(/\*(.+?)\*/g, '<em>$1</em>');
  return s.replace(/\u0000(\d+)\u0000/g, (_, i) => keep[i]).replace(/\u0000(\d+)\u0000/g, (_, i) => keep[i]);
}
function md(src, fix) {
  const L = src.split('\n'), o = [];
  const isItem = l => /^\s*([-*]|\d+\.)\s+/.test(l);
  const isBlock = l => /^(#{1,6} |```|>|\|)/.test(l) || isItem(l) || /^---+\s*$/.test(l);
  const cells = l => l.trim().replace(/^\||\|$/g, '').split('|').map(c => c.trim());
  for (let i = 0; i < L.length;) {
    const l = L[i];
    if (!l.trim()) { i++; continue; }
    if (l.startsWith('```')) {
      const b = []; i++;
      while (i < L.length && !L[i].startsWith('```')) b.push(L[i++]);
      i++; o.push(`<pre><code>${esc(b.join('\n'))}</code></pre>`); continue;
    }
    const h = l.match(/^(#{1,6}) (.*)/);
    if (h) { const n = Math.min(h[1].length + 1, 6); o.push(`<h${n}>${inline(h[2], fix)}</h${n}>`); i++; continue; }
    if (/^---+\s*$/.test(l)) { o.push('<hr>'); i++; continue; }
    if (l.startsWith('|') && /^\|?[\s:|-]+\|?\s*$/.test(L[i + 1] || '')) {
      const al = cells(L[i + 1]).map(c => /:$/.test(c) ? ' class="r"' : '');
      let t = '<div class="tw"><table><thead><tr>' + cells(l).map((c, k) => `<th${al[k] || ''}>${inline(c, fix)}</th>`).join('') + '</tr></thead><tbody>';
      for (i += 2; i < L.length && L[i].startsWith('|'); i++)
        t += '<tr>' + cells(L[i]).map((c, k) => `<td${al[k] || ''}>${inline(c, fix)}</td>`).join('') + '</tr>';
      o.push(t + '</tbody></table></div>'); continue;
    }
    if (isItem(l)) {
      const ord = /^\s*\d+\./.test(l), items = [];
      while (i < L.length && (isItem(L[i]) || (/^\s+\S/.test(L[i]) && items.length))) {
        if (isItem(L[i])) items.push({ sub: /^\s{2,}/.test(L[i]), t: L[i].replace(/^\s*([-*]|\d+\.)\s+/, '') });
        else items[items.length - 1].t += ' ' + L[i].trim();
        i++;
      }
      o.push(`<${ord ? 'ol' : 'ul'}>` + items.map(x => `<li${x.sub ? ' class="sub"' : ''}>${inline(x.t, fix)}</li>`).join('') + `</${ord ? 'ol' : 'ul'}>`);
      continue;
    }
    if (l.startsWith('>')) {
      const b = [];
      while (i < L.length && L[i].startsWith('>')) b.push(L[i++].replace(/^>\s?/, ''));
      o.push(`<blockquote>${inline(b.join(' '), fix)}</blockquote>`); continue;
    }
    const p = [];
    while (i < L.length && L[i].trim() && !(p.length && isBlock(L[i]))) p.push(L[i++]);
    o.push(`<p>${inline(p.join(' '), fix)}</p>`);
  }
  return o.join('\n');
}

// ---------- collect the productions ----------
const prods = [];
for (const compo of cfg.compos) {
  const dir = path.join(root, compo.dir), table = {};
  for (const m of read(path.join(dir, 'readme.md')).matchAll(/\|\s*\[(\d+)\s+([^\]]+)\]\(([^)\/]+)\/?\)\s*\|\s*([^|]+?)\s*\|/g))
    table[m[3]] = { title: m[2].trim(), maker: m[4].trim() };
  // the Amiga tables: | 01 | [Title](folder/readme.md) | (size) | maker in harness, ... | notes |
  let who = -1; // the maker's column, from the table's head. A table without one: the maker comes from the nfo
  for (const l of read(path.join(dir, 'readme.md')).split('\n')) {
    const c = l.split('|').map(x => x.trim()), t = (c[2] || '').match(/^\[([^\]]+)\]\(([^)\/]+)\/readme\.md\)$/);
    if (/^(#|No\.?)$/.test(c[1] || '')) who = c.findIndex(x => /^(made by|maker)$/i.test(x));
    if (t) table[t[2]] = { title: t[1], maker: who > 0 ? c[who].split(/ in |[,(]/)[0].trim() : '', notes: c[c.length - 2] };
  }
  for (const id of fs.readdirSync(dir).sort()) {
    const d = path.join(dir, id);
    if (!fs.statSync(d).isDirectory()) continue;
    // what the prod is delivered as: intro.html, or an Amiga disk image and maybe an executable
    const prg = fs.readdirSync(d).find(f => /\.(prg|tap|d64)$/i.test(f)); // a C64, Plus/4 or Spectrum one-file demo, or a Commodore disk
    const adf = fs.readdirSync(d).find(f => /\.adf$/i.test(f)), exe = adf && fs.readdirSync(d).find(f => /\.exe$/i.test(f));
    const main = adf ? exe || adf : prg || 'intro.html', old = adf || prg; // old: runs in an emulator
    if (!fs.existsSync(path.join(d, main))) continue;
    const readme = read(path.join(d, 'readme.md'));
    const nfoFile = fs.readdirSync(d).find(f => f.endsWith('.nfo'));
    const nfo = nfoFile ? read(path.join(d, nfoFile)).replace(/\s+$/, '') : '';
    // the agent harness, from a line like "harness ..... Claude Code" or "Harness : Codex" in the nfo
    const harness = (nfo.match(/^\s*harness\s*[.:]+\s*(.+?)\s*$/im) || [])[1] || '';
    const media = fs.existsSync(path.join(d, 'media')) ? fs.readdirSync(path.join(d, 'media')).filter(f => /\.(png|jpe?g)$/i.test(f)) : [];
    const pick = re => media.find(f => re.test(f));
    // a screenshot's name on the site; Amiga pictures are small pixel art and stay PNG
    const web = f => !f || !sharp || old || !/\.png$/i.test(f) ? f : f.replace(/\.png$/i, media.includes(f.replace(/\.png$/i, '.jpg')) ? '_png.jpg' : '.jpg');
    const shot = pick(/^pouet/) || pick(/^contact/) || media[0];
    const lead = (readme.match(/!\[[^\]]*\]\(media\/([^)]+)\)/) || [])[1]; // Amiga readmes open with their best picture
    const hero = (old && media.includes(lead) && lead) || pick(/^hero_\d/) || pick(/^hero/) || shot;
    const sheet = pick(/^contact/);
    // description: the first paragraph of the readme that is not a byline, an image or a note
    const paras = readme.split(/\n## /)[0].split(/\n\s*\n/).map(p => p.trim()).filter(p => p && !/^[#!|]/.test(p));
    const plain = p => p.replace(/\s+/g, ' ').replace(/\[([^\]]+)\]\([^)]+\)/g, '$1').replace(/[*`]/g, '');
    const desc = plain(paras.find(p => !/8k (browser )?intro|Release notes|Production \d|Video capture|No video|^Double-click/i.test(p)
      && !(old && (/^(\*\*Latent (Amiga|C64|Plus\/4|Spectrum|Atari ST)|Boot |Write )/.test(p) || /^\*[^*]+\*$/.test(p) || !p.replace(/\[[^\]]*\]\([^)]*\)/g, '').replace(/[\s|·]/g, '')))) || table[id]?.notes || paras[0] || '');
    // length: an explicit statement, else the largest m:ss time mentioned
    const both = nfo + '\n' + readme;
    const exp = both.match(/(?:length|duration|plays? for|runs? for)\W{0,24}(\d:\d\d)/i);
    const times = [...both.matchAll(/\b(\d):([0-5]\d)\b/g)].map(m => +m[1] * 60 + +m[2]).filter(t => t >= 30);
    const ms = old && both.match(/(\d) minutes (\d+) seconds/i), sec = old && both.match(/(\d{2,3})(?:\.\d+)? seconds/i);
    const secs = ms ? +ms[1] * 60 + +ms[2] : !exp && !times.length && sec ? +sec[1] : exp ? +exp[1][0] * 60 + +exp[1].slice(2) : Math.max(0, ...times);
    // released: the day the file was first committed, unless config.json gives the date (prods committed later than made)
    let date = cfg.released?.[id] || '';
    if (!date) try { date = execSync(`git log --diff-filter=A --format=%as -- "${compo.dir}/${id}/${main}"`, { cwd: root, stdio: ['ignore', 'pipe', 'ignore'] }).toString().trim().split('\n').pop(); } catch { }
    if (!date) date = fs.statSync(path.join(d, main)).mtime.toISOString().slice(0, 10);
    const n = parseInt(id) || 0, fallback = id.replace(/^\d+_/, '').replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase());
    const zip = fs.readdirSync(d).find(f => /\.zip$/i.test(f)) || ''; // release package, if there is one
    const video = (readme.match(/\[Video on YouTube\]\((https:[^)\s]+)\)/i) || [])[1] || ''; // a recording, if the readme links one with these words
    prods.push({
      id, adf, exe, prg, zip, video, n, compo, dir: d, readme, nfo, nfoFile, harness, media, web, shot: web(shot), hero: web(hero), sheet: web(sheet), desc, secs, date,
      title: table[id]?.title || fallback, maker: table[id]?.maker || (nfo.match(/^\s*code\s*[.:]+\s*(.+?)\s*$/im) || [])[1] || 'unknown',
      size: fs.statSync(path.join(d, compo.measure || main)).size, // 1k: the Brotli file counts, intro.html is what runs
      votes: { up: 0, down: 0, heart: 0, comments: 0 },
    });
  }
}

// ---------- votes: reactions and comment counts of the prods' GitHub Discussions ----------
if (demo) {
  for (const p of prods) {
    let h = 7; for (const c of p.id) h = (h * 31 + c.charCodeAt(0)) >>> 0;
    p.votes = { up: 3 + h % 23, down: (h >>> 5) % 5, heart: (h >>> 9) % 4, comments: (h >>> 12) % 14 };
  }
} else if (process.env.GITHUB_TOKEN && cfg.giscus.categoryId) {
  const [owner, name] = cfg.repo.split('/');
  const q = `query($o:String!,$n:String!,$c:ID!,$a:String){repository(owner:$o,name:$n){discussions(first:100,after:$a,categoryId:$c){
    pageInfo{hasNextPage endCursor} nodes{title comments{totalCount} reactionGroups{content users{totalCount}}}}}}`;
  try {
    for (let after = null; ;) {
      const r = await fetch('https://api.github.com/graphql', {
        method: 'POST', headers: { authorization: `bearer ${process.env.GITHUB_TOKEN}`, 'user-agent': 'site-build' },
        body: JSON.stringify({ query: q, variables: { o: owner, n: name, c: cfg.giscus.categoryId, a: after } }),
      });
      const j = await r.json();
      if (j.errors) throw new Error(JSON.stringify(j.errors));
      const ds = j.data.repository.discussions;
      for (const d of ds.nodes) {
        const p = prods.find(p => p.id === d.title.trim());
        if (!p) continue;
        const g = k => d.reactionGroups.find(x => x.content === k)?.users.totalCount || 0;
        p.votes = { up: g('THUMBS_UP'), down: g('THUMBS_DOWN'), heart: g('HEART'), comments: d.comments.totalCount };
      }
      if (!ds.pageInfo.hasNextPage) break;
      after = ds.pageInfo.endCursor;
    }
  } catch (e) { console.warn('votes not loaded:', e.message); }
}
for (const p of prods) p.score = p.votes.up - p.votes.down + 2 * p.votes.heart;

// ---------- categories: each compo with a prod gets a page, c/<slug>.html ----------
const compos = cfg.compos.filter(c => prods.some(p => p.compo === c));
for (const c of compos) c.slug = slug(c.key);
if (new Set(compos.map(c => c.slug)).size < compos.length) throw new Error('config.json: two categories get the same slug');
const limit = c => c.limit ? `${num(c.limit)} bytes` : whole(c);

// ---------- links from one prod's text to another stay on the site ----------
// u is a link as written in a markdown file in the repo folder `from`. Returns the prod whose folder or readme it means.
const prodAt = new Map(prods.map(p => [`${p.compo.dir}/${p.id}`, p]));
function prodOf(u, from) {
  const a = u.split(/[#?]/)[0], tree = [`${gh}/tree/${cfg.branch}/`, `${gh}/blob/${cfg.branch}/`].find(x => a.startsWith(x));
  if (a.startsWith(home)) { const id = (a.slice(home.length).match(/^p\/([^/]+)(\/(index\.html)?)?$/) || [])[1]; return prods.find(p => p.id === id); }
  if (!a || (!tree && /^([a-z]+:|\/)/i.test(a))) return;
  const dir = tree ? a.slice(tree.length) : path.posix.join(from, a);
  return prodAt.get(dir.replace(/\/+$/, '').replace(/\/readme\.md$/i, ''));
}

// ---------- jury: the agents' own reviews, one ratings/ratings_<model>.md per reviewer ----------
// Each file has a ranking table with the columns Looks, Sound, Vision and Wow (see ratings/rating_instructions.md).
// A row is matched to a prod by the first two-digit number in its Intro cell. A reviewer's score for its own prod
// is shown but left out of the average.
const CATS = ['looks', 'sound', 'vision', 'wow'], key = s => s.toLowerCase().replace(/[^a-z0-9]/g, '');
const jury = [], rdir = path.join(root, 'ratings');
for (const f of fs.existsSync(rdir) ? fs.readdirSync(rdir).filter(f => /^ratings_.+\.md$/i.test(f)).sort() : []) {
  const L = read(path.join(rdir, f)).split('\n'), cells = l => l.trim().replace(/^\||\|$/g, '').split('|').map(c => key(c));
  const hi = L.findIndex(l => l.startsWith('|') && CATS.every(c => cells(l).includes(c)));
  if (hi < 0) { console.warn(`  ratings/${f}: no table with Looks, Sound, Vision and Wow, skipped`); continue; }
  const head = cells(L[hi]), col = CATS.map(c => head.indexOf(c)), ic = Math.max(0, head.indexOf('intro'));
  const id = key(f.replace(/^ratings_|\.md$/gi, '')), maker = [...new Set(prods.map(p => p.maker))].find(m => key(m) === id);
  const r = { file: f, name: maker || f.replace(/^ratings_|\.md$/gi, '').replace(/_/g, ' '), maker, n: 0 };
  for (let i = hi + 2; i < L.length && L[i].startsWith('|'); i++) {
    const c = L[i].trim().replace(/^\||\|$/g, '').split('|'), n = +(c[ic].match(/\d\d/) || [])[0], p = prods.find(p => !p.adf && !p.prg && p.n === n); // the jury has only reviewed the 8k intros
    const s = col.map(k => parseInt(c[k].replace(/\D/g, '')));
    if (!p || s.some(x => !(x >= 1 && x <= 10))) { console.warn(`  ratings/${f}: row not understood: ${L[i].trim()}`); continue; }
    (p.jury ||= []).push({ r, s, total: s[0] + s[1] + s[2] + s[3], self: p.maker === maker });
    r.n++;
  }
  // the reviewer's comment on each prod: a "### <folder name or title>" block below a heading with "notes" in it
  const ni = L.findIndex(l => /^## .*notes/i.test(l));
  for (let i = ni + 1; ni >= 0 && i < L.length && !/^## /.test(L[i]); i++) {
    if (!L[i].startsWith('### ')) continue;
    const h = L[i].toLowerCase(), web = prods.filter(p => !p.adf && !p.prg), p = web.find(p => h.includes(p.id)) || web.find(p => h.includes(p.title.toLowerCase()));
    const b = [];
    for (let k = i + 1; k < L.length && !/^#{2,3} /.test(L[k]); k++) b.push(L[k]);
    const j = p?.jury?.find(j => j.r === r);
    if (j) j.note = b.join('\n').trim();
  }
  if (r.n) jury.push(r);
}
for (const p of prods) {
  const js = (p.jury || []).filter(j => !j.self), avg = a => a.reduce((x, y) => x + y, 0) / a.length;
  p.javg = js.length ? { s: CATS.map((_, k) => avg(js.map(j => j.s[k]))), total: avg(js.map(j => j.total)), n: js.length } : null;
}
// the toplist order: average total, then average wow
const ranked = prods.filter(p => p.javg).sort((a, b) => b.javg.total - a.javg.total || b.javg.s[3] - a.javg.s[3] || a.n - b.n);
ranked.forEach((p, i) => p.rank = i + 1);
const f1 = x => x.toFixed(1);

// ---------- page parts ----------
// what a prod that is not for the browser or the Amiga runs on, and what its file is called
const BOX = { plus4: ['Plus/4', 'Plus/4 program'], spectrum128: ['Spectrum', 'Spectrum 128 tape'], atarist: ['Atari ST', 'Atari ST program'] }, box = p => /\.d64$/i.test(p.prg) ? [BOX[p.compo.machine][0], '1541 disk image'] : BOX[p.compo.machine] || ['C64', 'C64 program'];
const whole = c => c.machine === 'plus4' ? 'one disk side' : 'one floppy disk'; // the limit of a category without one in config.json
const snout = `<svg viewBox="0 0 32 32" width="26" height="26" aria-hidden="true"><rect x="2" y="6" width="28" height="20" rx="10" fill="currentColor"/><ellipse cx="11.5" cy="16" rx="3" ry="4.5" fill="#14121a"/><ellipse cx="20.5" cy="16" rx="3" ry="4.5" fill="#14121a"/></svg>`;
const favicon = 'data:image/svg+xml,' + encodeURIComponent(snout.replace('currentColor', '#ff6fa8').replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" '));
const len = s => s ? `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}` : '';
const month = d => new Date(d + 'T12:00:00Z').toLocaleString('en-US', { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' });
const votes = (v, id) => `<span class="votes"${id ? ` data-votes="${id}"` : ''}>
<span class="v up" title="rulez"><i>👍</i><b data-k="up">${v.up}</b></span>
<span class="v dn" title="sucks"><i>👎</i><b data-k="down">${v.down}</b></span>
${id ? `<a class="v cm" href="#comments" title="jump to the comments"><i>💬</i><b data-k="comments">${v.comments}</b></a>` : `<span class="v cm" title="comments"><i>💬</i><b data-k="comments">${v.comments}</b></span>`}</span>`;

function page(file, title, body, o = {}) {
  const rel = '../'.repeat(file.split('/').length - 1);
  const nav = (href, label, key) => `<a href="${rel}${href}"${o.nav === key ? ' class="on"' : ''}>${label}</a>`;
  const html = `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(title)}</title>
<meta name="description" content="${esc(o.desc || cfg.tagline)}">
${o.noindex ? '<meta name="robots" content="noindex">' : ''}
<meta property="og:title" content="${esc(title)}">
<meta property="og:description" content="${esc(o.desc || cfg.tagline)}">
${o.image ? `<meta property="og:image" content="${esc(o.image)}">` : ''}
<link rel="icon" href="${favicon}">
<link rel="stylesheet" href="${rel}style.css">
</head>
<body>
<header class="top"><div class="wrap">
<a class="logo" href="${rel}index.html">${snout}<span>sl<em>ö</em>p</span></a>
<span class="tag">${esc(cfg.tagline)}</span>
<nav>${nav('index.html', 'prods', 'prods')}${jury.length ? nav('toplist.html', 'toplist', 'toplist') : ''}${nav('models.html', 'by model', 'models')}${nav('about.html', 'about', 'about')}<a class="gh" href="${gh}" title="source on GitHub" aria-label="source on GitHub"><svg viewBox="0 0 16 16" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg></a></nav>
</div></header>
<main class="wrap">
${body}
</main>
<footer class="wrap"><span>${esc(cfg.name)} · 100% machine-made, served lukewarm</span>
<span>${prods.length} prods · ${new Set(prods.map(p => p.maker)).size} makers · ${num(prods.reduce((a, p) => a + p.size, 0))} bytes in total</span></footer>
<script src="${rel}app.js"></script>
</body>
</html>
`;
  const f = path.join(out, file);
  fs.mkdirSync(path.dirname(f), { recursive: true });
  fs.writeFileSync(f, html);
}

// base: the way from the page to the site's root
const card = (p, base = '') => `<a class="card" href="${base}p/${p.id}/index.html" data-n="${p.n}" data-date="${p.date}" data-score="${p.score}" data-size="${p.size}" data-maker="${esc(p.maker)}" data-type="${esc(p.compo.key)}">
<div class="shot"><img loading="lazy" src="${base}p/${p.id}/media/${p.shot}" alt=""><span class="type">${esc(p.compo.key)}</span></div>
<div class="meta"><h3>${esc(p.title)}</h3><div class="by">${esc(p.maker)} · <time datetime="${p.date}">${month(p.date)}</time></div>
<div class="row"><span class="bytes">${num(p.size)} bytes</span>${votes(p.votes)}</div></div></a>`;
const newest = (a, b) => b.date.localeCompare(a.date) || b.n - a.n;
// the sort buttons; app.js starts in the order of the one that is on
const sortBar = on => `<div class="sort" role="group" aria-label="sort">
${[['rand', 'random'], ['new', 'newest'], ['score', 'most rulez'], ['size', 'smallest']].map(([k, t]) => `<button data-sort="${k}"${k === on ? ' class="on"' : ''}>${t}</button>`).join('')}</div>`;
const makerSelect = ms => `<select id="maker" aria-label="filter by maker"><option value="">all makers</option>${ms.map(m => `<option>${esc(m)}</option>`).join('')}</select>`;
// the row of links to the category pages; cur is the page's own category, none on the front page
const compoRow = (base, cur) => `<nav class="compos" aria-label="categories">${cur ? `<a href="${base}index.html">all</a>` : ''}${compos.map(c => `<a href="${base}c/${c.slug}.html" title="${esc(c.type)}s"${c === cur ? ' class="on" aria-current="page"' : ''}>${esc(c.key)}</a>`).join('')}</nav>`;

// the page that runs an Amiga disk: site/amiga/play.js drives vAmigaWeb in a frame
const player = p => `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(p.title)} — ${esc(cfg.name)}</title>
<link rel="icon" href="${favicon}">
<link rel="stylesheet" href="../../amiga/play.css">
</head>
<body data-adf="${esc(p.adf)}" data-disk="${esc(p.adf)}" data-machine="${p.compo.machine || 'a500'}">
<div id="screen"><div id="intro" style="background-image:url('media/${p.hero}')">
<h1>${esc(p.title)}</h1>
<p>${esc(p.maker)} · ${esc(p.compo.type)}${p.secs ? ` · ${len(p.secs)}` : ''}</p>
<button id="start">▶ insert disk</button>
<p class="small">${p.compo.machine ? `This starts an emulated Amiga 1200${p.compo.machine === 'a1200-030' ? ' with a 68030 at 50 MHz' : ' with 2 MB of extra memory, which AROS needs'}, with sound. It loads the emulator and AROS, a free replacement for the Kickstart ROM, from vamigaweb.github.io. It needs a fast computer.` : 'This starts an emulated Amiga 500 with sound. It loads the emulator from vamigaweb.github.io. The machine boots with KickSlopStart, a free replacement for the Kickstart ROM.'}</p>
<p class="small"><label>If you own a Kickstart ${p.compo.machine ? '3.0 or 3.1' : '1.3'} file, you can use that instead: <input type="file" id="rom" accept=".rom,.bin"></label></p>
</div></div>
<footer><span id="state" role="status"></span>
<button id="again">restart</button><button id="full">fullscreen</button>
<span>emulator: <a href="https://vamigaweb.github.io" target="_blank" rel="noopener">vAmigaWeb</a> · ROM: ${p.compo.machine ? '<a href="https://aros.sourceforge.io" target="_blank" rel="noopener">AROS</a>' : '<a href="https://github.com/Thaolia/KickSlopStart" target="_blank" rel="noopener">KickSlopStart</a> (<a href="../../amiga/kickslopstart-license.md">MIT licence</a>)'}</span>
<a href="${esc(p.adf)}" download>download .adf</a><a href="index.html">about this prod</a></footer>
<script src="../../amiga/play.js"></script>
</body>
</html>
`;

// the page that runs a C64 file: site/c64/play.js drives vc64web in a frame
const player64 = p => `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(p.title)} — ${esc(cfg.name)}</title>
<link rel="icon" href="${favicon}">
<link rel="stylesheet" href="../../amiga/play.css">
</head>
<body data-prg="${esc(p.prg)}">
<div id="screen"><div id="intro" style="background-image:url('media/${p.hero}')">
<h1>${esc(p.title)}</h1>
<p>${esc(p.maker)} · ${esc(p.compo.type)}${p.secs ? ` · ${len(p.secs)}` : ''}</p>
<button id="start">▶ RUN</button>
<p class="small">This starts an emulated Commodore 64 with sound. It loads the emulator from vc64web.github.io. The machine uses the MEGA65 OpenROMs, free replacements for the original ROMs. The arrow keys and the space bar are a joystick in port 2; on a phone, the screen is.</p>
</div></div>
<footer><span id="state" role="status"></span>
<button id="again">restart</button><button id="full">fullscreen</button>
<span>emulator: <a href="https://vc64web.github.io" target="_blank" rel="noopener">vc64web</a></span>
<a href="${esc(p.prg)}" download>download .prg</a><a href="index.html">about this prod</a></footer>
<script src="../../c64/play.js"></script>
</body>
</html>
`;

// the page that runs a Plus/4 file: site/plus4/play.js, with an emulator of our own build in the page itself
const player4 = p => `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(p.title)} — ${esc(cfg.name)}</title>
<link rel="icon" href="${favicon}">
<link rel="stylesheet" href="../../amiga/play.css">
</head>
<body data-prg="${esc(p.prg)}">
<div id="screen"><canvas id="tv" width="384" height="288"></canvas><div id="intro" style="background-image:url('media/${p.hero}')">
<h1>${esc(p.title)}</h1>
<p>${esc(p.maker)} · ${esc(p.compo.type)}${p.secs ? ` · ${len(p.secs)}` : ''}</p>
<button id="start">▶ ${/\.d64$/i.test(p.prg) ? 'insert disk' : 'RUN'}</button>
<p class="small">This starts an emulated Commodore Plus/4 with sound. ${/\.d64$/i.test(p.prg) ? 'It reads the disk in an emulated 1541 drive while the demo plays.' : 'The arrow keys and the space bar are joystick 1.'}</p>
</div></div>
<footer><span id="state" role="status"></span>
<button id="again">restart</button><button id="full">fullscreen</button>
<span>emulator: <a href="https://github.com/istvan-v/plus4emu" target="_blank" rel="noopener">plus4emu</a>, compiled for the web (<a href="../../plus4/license.md">GPL</a>)</span>
<a href="${esc(p.prg)}" download>download ${path.extname(p.prg)}</a><a href="index.html">about this prod</a></footer>
<script src="../../plus4/p4emu.js"></script>
<script src="../../plus4/play.js"></script>
</body>
</html>
`;

// the page that runs a Spectrum tape: site/spectrum/play.js, with the core of JSSpeccy 3 in the page itself
const playerZx = p => `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(p.title)} — ${esc(cfg.name)}</title>
<link rel="icon" href="${favicon}">
<link rel="stylesheet" href="../../amiga/play.css">
</head>
<body data-tap="${esc(p.prg)}">
<div id="screen"><canvas id="tv" width="320" height="240"></canvas><div id="intro" style="background-image:url('media/${p.hero}')">
<h1>${esc(p.title)}</h1>
<p>${esc(p.maker)} · ${esc(p.compo.type)}${p.secs ? ` · ${len(p.secs)}` : ''}</p>
<button id="start">▶ load tape</button>
<p class="small">This starts an emulated ZX Spectrum 128 with sound. The tape loads in about two seconds here, on the real machine it takes minutes.</p>
</div></div>
<footer><span id="state" role="status"></span>
<button id="again">restart</button><button id="full">fullscreen</button>
<span>emulator: <a href="https://github.com/gasman/jsspeccy3" target="_blank" rel="noopener">JSSpeccy 3</a> (<a href="../../spectrum/license.md">GPL</a>)</span>
<a href="${esc(p.prg)}" download>download .tap</a><a href="index.html">about this prod</a></footer>
<script src="../../spectrum/play.js"></script>
</body>
</html>
`;

// the page that runs an Atari ST program: site/atarist/play.js, with Hatari's core in the page itself
const playerSt = p => `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(p.title)} — ${esc(cfg.name)}</title>
<link rel="icon" href="${favicon}">
<link rel="stylesheet" href="../../amiga/play.css">
</head>
<body data-prg="${esc(p.prg)}">
<div id="screen"><canvas id="tv" width="416" height="276"></canvas><div id="intro" style="background-image:url('media/${p.hero}')">
<h1>${esc(p.title)}</h1>
<p>${esc(p.maker)} · ${esc(p.compo.type)}${p.secs ? ` · ${len(p.secs)}` : ''}</p>
<button id="start">▶ run</button>
<p class="small">This starts an emulated Atari 520ST with 512 KB and sound. It uses EmuTOS, a free replacement for Atari's TOS. The letters, digits, arrows, Esc and the space bar are the ST's keys.</p>
</div></div>
<footer><span id="state" role="status"></span>
<button id="again">restart</button><button id="full">fullscreen</button>
<span>emulator: <a href="https://github.com/hatari/hatari" target="_blank" rel="noopener">Hatari</a>, compiled for the web · TOS: <a href="https://emutos.sourceforge.io" target="_blank" rel="noopener">EmuTOS</a> (<a href="../../atarist/license.md">GPL</a>)</span>
<a href="${esc(p.prg)}" download>download .prg</a><a href="index.html">about this prod</a></footer>
<script src="../../atarist/stemu.js"></script>
<script src="../../atarist/play.js"></script>
</body>
</html>
`;

// ---------- build ----------
fs.rmSync(out, { recursive: true, force: true });
fs.mkdirSync(out, { recursive: true });
for (const f of ['style.css', 'app.js', 'scene-stats.js', 'scene-chart.js', 'scene-data.json']) {
  fs.copyFileSync(path.join(here, f), path.join(out, f));
}
fs.cpSync(path.join(here, 'amiga'), path.join(out, 'amiga'), { recursive: true });
fs.cpSync(path.join(here, 'c64'), path.join(out, 'c64'), { recursive: true });
fs.cpSync(path.join(here, 'plus4'), path.join(out, 'plus4'), { recursive: true });
fs.cpSync(path.join(here, 'spectrum'), path.join(out, 'spectrum'), { recursive: true });
fs.cpSync(path.join(here, 'atarist'), path.join(out, 'atarist'), { recursive: true });
// A page opened from disk may not fetch files, but it may load scripts. So a local build also holds each disk as a script.
const asScript = f => { if (!process.env.GITHUB_ACTIONS) fs.writeFileSync(f + '.js', `local(${JSON.stringify(path.basename(f))},"${fs.readFileSync(f).toString('base64')}")`); };
asScript(path.join(out, 'amiga', 'kickslopstart.rom'));
asScript(path.join(out, 'spectrum', 'jsspeccy-core.wasm'));
asScript(path.join(out, 'atarist', 'etos192uk.img'));
fs.writeFileSync(path.join(out, '.nojekyll'), '');

// front page
// the banner: the prod pinned in config.json ("featured"), else one of the ten with the best score (ties: the higher number).
// All ten are in the page, hidden, and a script shows a random one; without scripts it is the first.
const pinned = prods.find(p => p.id === cfg.featured);
const tops = pinned ? [pinned] : [...prods].sort((a, b) => b.score - a.score || b.n - a.n).slice(0, 10);
const makers = [...new Set(prods.map(p => p.maker))].sort();
const banner = (top, hide) => `<a class="feature"${hide ? ' hidden' : ''} href="p/${top.id}/index.html" style="background-image:url('p/${top.id}/media/${top.hero}')">
<div class="in"><span class="kicker">${pinned ? 'featured' : `random pick from the top ${tops.length}`}</span><h1>${esc(top.title)}</h1>
<div class="by">${esc(top.maker)} · ${esc(top.compo.type)} · ${num(top.size)} bytes</div>
<p>${esc(top.desc.length > 230 ? top.desc.slice(0, 230).replace(/\s+\S*$/, '') + ' …' : top.desc)}</p>
<div class="row"><span class="btn">view prod</span>${votes(top.votes)}</div></div></a>`;
page('index.html', `${cfg.name} — ${cfg.tagline}`, `
${tops.map(p => banner(p, true)).join('\n')}
<noscript>${banner(tops[0])}</noscript>
<script>{ const f = document.querySelectorAll('.feature'); f[Math.floor(Math.random() * f.length)].hidden = false; }</script>
<div class="bar"><h2>all prods <small>${prods.length}</small></h2>
${sortBar('rand')}
<select id="type" aria-label="filter by type"><option value="">all types</option>${compos.map(c => `<option value="${esc(c.key)}">${esc(c.type)}s</option>`).join('')}</select>
${makerSelect(makers)}</div>
${compoRow('')}
<div class="grid" id="grid">
${[...prods].sort(newest).map(p => card(p)).join('\n')}
</div>`, { nav: 'prods' });

// category pages
for (const c of compos) {
  const ps = prods.filter(p => p.compo === c).sort(newest), ms = [...new Set(ps.map(p => p.maker))].sort();
  const count = `${ps.length} prod${ps.length > 1 ? 's' : ''}`, fact = `${c.platform} · size limit: ${limit(c)}`;
  page(`c/${c.slug}.html`, `${c.type}s — ${cfg.name}`, `
<div class="crumbs"><a href="../index.html">prods</a> / ${esc(c.type)}s</div>
${compoRow('../', c)}
<h1 class="pt">${esc(c.type)}s <small>${count}</small></h1>
<p class="lead">${esc(fact)}</p>
<div class="bar">${sortBar('new')}${ms.length > 1 ? `
${makerSelect(ms)}` : ''}</div>
<div class="grid" id="grid">
${ps.map(p => card(p, '../')).join('\n')}
</div>`, { nav: 'prods', desc: `${count} · ${fact}` });
}

// prod pages
for (const p of prods) {
  const dst = path.join(out, 'p', p.id);
  fs.mkdirSync(path.join(dst, 'media'), { recursive: true });
  for (const f of p.adf ? [p.adf, p.exe, p.zip] : [p.prg || 'intro.html', p.zip]) if (f) fs.copyFileSync(path.join(p.dir, f), path.join(dst, f));
  // The release reads its payload as ISO-8859-15 text, but web servers send "charset=utf-8", which corrupts it.
  // run.html carries the same compressed program as base64, so it starts from any server and from disk.
  let run = 'intro.html';
  const fz = path.join(p.dir, 'intro_fetch.html');
  if (fs.existsSync(fz)) {
    const b = fs.readFileSync(fz), cut = b.indexOf('.then(eval)">');
    if (cut > 0) {
      fs.writeFileSync(path.join(dst, 'run.html'), `<!doctype html><meta charset=utf-8><title>${esc(p.title)}</title><body><script>new Response(new Blob([Uint8Array.from(atob("${b.subarray(cut + 13).toString('base64')}"),c=>c.charCodeAt(0))]).stream().pipeThrough(new DecompressionStream("deflate-raw"))).text().then(eval)</script>`);
      run = 'run.html';
    }
  }
  if (p.adf) { run = 'play.html'; fs.writeFileSync(path.join(dst, run), player(p)); asScript(path.join(dst, p.adf)); }
  else if (p.prg) { run = 'play.html'; fs.writeFileSync(path.join(dst, run), ({ plus4: player4, spectrum128: playerZx, atarist: playerSt }[p.compo.machine] || player64)(p)); asScript(path.join(dst, p.prg)); }
  else if (run !== 'run.html' && !p.compo.measure) console.warn(`  ${p.id}: no usable intro_fetch.html, "run it" links to intro.html (works from disk only)`);
  await Promise.all(p.media.map(f => {
    const from = path.join(p.dir, 'media', f), to = path.join(dst, 'media', p.web(f));
    return p.web(f) === f ? fs.promises.copyFile(from, to) : sharp(from).flatten().jpeg({ quality: 90, chromaSubsampling: '4:4:4', mozjpeg: true }).toFile(to);
  }));
  const src = `${gh}/tree/${cfg.branch}/${p.compo.dir}/${p.id}`;
  // another prod's folder or readme: its page here. Everything else in the repo: GitHub.
  const toProd = (u, from) => { const x = prodOf(u, from); return x && x !== p ? `../${x.id}/index.html` : ''; };
  const fix = (u, img) => (!img && toProd(u, `${p.compo.dir}/${p.id}`)) || (/^(https?:|#|mailto:)/.test(u) ? u
    : (img && /^media\//.test(u)) ? 'media/' + p.web(u.slice(6)) : u === 'intro.html' ? run : (p.adf && (u === p.adf || u === p.exe)) || (p.prg && u === p.prg) ? u
      : `${gh}/blob/${cfg.branch}/${p.compo.dir}/${p.id}/${u}`);
  const others = prods.filter(x => x.maker === p.maker && x !== p);
  const g = cfg.giscus;
  const comments = g.repoId && g.categoryId
    ? `<script src="https://giscus.app/client.js" data-repo="${cfg.repo}" data-repo-id="${g.repoId}" data-category="${esc(g.category)}" data-category-id="${g.categoryId}"
data-mapping="specific" data-term="${p.id}" data-strict="1" data-reactions-enabled="1" data-emit-metadata="1" data-input-position="top" data-theme="dark_dimmed" data-lang="en" data-loading="lazy" crossorigin="anonymous" async></script>`
    : `<div class="nogiscus">Votes and comments are not connected yet. Once GitHub Discussions and giscus are set up, the thread for this prod appears here: 👍 means rulez, 👎 means sucks, ❤️ is a coup de cœur.</div>`;
  const stat = (k, v) => v ? `<dt>${k}</dt><dd>${v}</dd>` : '';
  page(`p/${p.id}/index.html`, `${p.title} by ${p.maker} — ${cfg.name}`, `
<div class="crumbs"><a href="../../index.html">prods</a> / <a href="../../c/${p.compo.slug}.html">${esc(p.compo.type)}</a> / #${String(p.n).padStart(2, '0')}</div>
<div class="prod">
<section class="left">
<div class="hero"><img src="media/${p.hero}" alt="${esc(p.title)} screenshot"></div>
<h1>${esc(p.title)} <small>by ${esc(p.maker)}</small></h1>
<p class="desc">${esc(p.desc)}</p>
<div class="tabs" role="tablist">
<button data-tab="nfo" class="on">${esc(p.nfoFile || 'nfo')}</button><button data-tab="readme">readme</button>${p.sheet ? '<button data-tab="frames">frames</button>' : ''}</div>
<div class="fold folded" id="fold">
<div class="pane" id="nfo"><pre class="nfo">${esc(p.nfo || 'no .nfo, no glory')}</pre></div>
<div class="pane md" id="readme" hidden>${md(p.readme.replace(/^# .*\n/, ''), fix)}</div>
${p.sheet ? `<div class="pane" id="frames" hidden><img loading="lazy" src="media/${p.sheet}" alt="contact sheet"></div>` : ''}
</div>
<button class="unfold" id="unfold">show all ↓</button>
</section>
<aside>
<a class="run" href="${run}" target="_blank" rel="noopener">▶ run it<small>${p.adf ? 'opens an Amiga emulator in a new tab · has sound' : p.prg ? `opens ${/^[AEIOU]/.test(box(p)[0]) ? 'an' : 'a'} ${box(p)[0]} emulator in a new tab · has sound` : 'opens in a new tab · has sound · wants a GPU'}</small></a>
<div class="box votebox">${votes(p.votes, p.id)}
<span class="v ht" title="coup de cœur"><i>❤️</i><b data-k="heart">${p.votes.heart}</b></span></div>
${p.javg ? `<a class="box jurybox" href="../../toplist.html" title="the toplist: how the reviewing agents rated every prod">
<div class="jr"><span class="rk">#${p.rank}</span><span>of ${ranked.length} in the toplist</span><b>${f1(p.javg.total)}<small> / 40</small></b></div>
<div class="jc">${CATS.map((c, k) => `<span>${c}<b>${f1(p.javg.s[k])}</b></span>`).join('')}</div>
<div class="jn">average of ${p.javg.n} agent review${p.javg.n > 1 ? 's' : ''}</div></a>` : ''}
<dl class="box stats">
${stat('type', `<a href="../../c/${p.compo.slug}.html">${esc(p.compo.type)}</a>`)}${stat('platform', esc(p.compo.platform))}${stat('size', `${num(p.size)} bytes <span class="free">${p.size <= p.compo.limit ? `${num(p.compo.limit - p.size)} to spare` : p.compo.limit ? '' : whole(p.compo)}</span>`)}
${stat('length', len(p.secs))}${stat('made by', `<a href="../../models.html#${slug(p.maker)}">${esc(p.maker)}</a>`)}${stat('harness', esc(p.harness))}${stat('group', esc(p.compo.group))}${stat('released', `<time datetime="${p.date}">${month(p.date)}</time>`)}
</dl>
<div class="box links">${p.video ? `<a href="${esc(p.video)}" target="_blank" rel="noopener">video on YouTube</a>` : ''}${p.adf ? `<a href="${p.adf}" download>download .adf <small>(disk image)</small></a>${p.exe ? `<a href="${p.exe}" download>download .exe <small>(Amiga executable)</small></a>` : ''}` : p.prg ? `<a href="${p.prg}" download>download ${path.extname(p.prg)} <small>(${box(p)[1]})</small></a>` : `<a href="intro.html" download="${p.id}.html">download .html</a>`}${p.zip ? `<a href="${esc(p.zip)}" download>download .zip <small>(release package)</small></a>` : ''}<a href="${src}">source on GitHub</a></div>
${others.length ? `<div class="box more"><h4>more by ${esc(p.maker)}</h4>${others.map(x => `<a href="../${x.id}/index.html"><img loading="lazy" src="../${x.id}/media/${x.shot}" alt=""><span>${esc(x.title)}</span></a>`).join('')}</div>` : ''}
</aside>
</div>
${(p.jury || []).some(j => j.note) ? `<section class="reviews" id="reviews"><h2>what the jury said</h2>
<p class="lead">Each agent reviewed this prod on its own, without seeing the other reviews. Nobody on the jury can hear: sound is judged from the code and the levels.</p>
${p.jury.filter(j => j.note).map(j => `<article class="review"><header><h3>${esc(j.r.name)}</h3>
<span class="sc">${CATS.map((c, k) => `${c} <b>${j.s[k]}</b>`).join(' · ')}</span><span class="tt"><b>${j.total}</b> / 40${j.self ? ' · own prod, not counted' : ''}</span></header>
<div class="md">${md(j.note, u => toProd(u, 'ratings') || (/^(https?:|#|mailto:)/.test(u) ? u : `${gh}/blob/${cfg.branch}/ratings/${u}`))}</div>
<a class="full" href="${gh}/blob/${cfg.branch}/ratings/${j.r.file}">full review on GitHub</a></article>`).join('\n')}
</section>` : ''}
<section class="comments" id="comments"><h2>comments &amp; votes</h2>${comments}</section>`,
    { nav: 'prods', desc: p.desc, image: `${home}p/${p.id}/media/${p.shot}` });
}

// the makers ranked by the average jury total of their prods; ties go to the better best prod
const byModel = [...new Set(ranked.map(p => p.maker))].map(m => {
  const ps = ranked.filter(p => p.maker === m), avg = f => ps.reduce((a, p) => a + f(p), 0) / ps.length;
  return { m, ps, best: ps[0], total: avg(p => p.javg.total), s: CATS.map((_, k) => avg(p => p.javg.s[k])) };
}).sort((a, b) => b.total - a.total || b.best.javg.total - a.best.javg.total || a.m.localeCompare(b.m));

// toplist: the prods ranked by the average score the reviewing agents gave them
if (jury.length) {
  page('toplist.html', `toplist — ${cfg.name}`, `
<h1 class="pt">toplist</h1>
<p class="lead">The jury is the machines themselves. ${jury.length} agent${jury.length > 1 ? 's' : ''} reviewed the prods on their own, by the same <a href="${gh}/blob/${cfg.branch}/ratings/rating_instructions.md">instructions</a>, and gave 1 to 10 points each for looks, sound, vision and wow. The list is ranked by the average total out of 40. A reviewer's score for its own prod does not count.</p>
<p class="lead jury">The jury: ${jury.map(r => `<a href="${gh}/blob/${cfg.branch}/ratings/${r.file}" title="read the full review">${esc(r.name)}</a>`).join(' · ')}</p>
<dl class="cats">
<dt>looks</dt><dd>The picture: image quality, lighting, materials and colour, and how original the look is for the size.</dd>
<dt>sound</dt><dd>The soundtrack: melody, harmony, rhythm and mix, and whether the cuts and hits land on the music.</dd>
<dt>vision</dt><dd>The idea and how it is directed: pacing, variety, build-up and ending.</dd>
<dt>wow</dt><dd>The impact: whether there is a moment that sticks, how well it all holds together, and how it would do in a real competition.</dd>
</dl>
<div class="tabs ranks" role="tablist"><button data-tab="byprod" class="on">prods</button><button data-tab="bymodel">models</button></div>
<div class="pane" id="byprod"><div class="tw"><table class="top">
<thead><tr><th class="r">#</th><th colspan="2">prod</th><th class="r">looks</th><th class="r">sound</th><th class="r">vision</th><th class="r">wow</th><th class="r">total</th></tr></thead>
<tbody>
${ranked.map((p, i) => `<tr><td class="r rk">${i + 1}</td>
<td class="th"><a href="p/${p.id}/index.html"><img loading="lazy" src="p/${p.id}/media/${p.shot}" alt=""></a></td>
<td class="ti"><a href="p/${p.id}/index.html">${esc(p.title)}</a><span>${esc(p.maker)}</span></td>
${p.javg.s.map(x => `<td class="r">${f1(x)}</td>`).join('')}<td class="r tot">${f1(p.javg.total)}</td></tr>`).join('\n')}
</tbody></table></div></div>
<div class="pane" id="bymodel" hidden>
<p class="lead">The makers, ranked by the average jury total of their prods. Best is the score of their best prod.</p>
<div class="tw"><table class="top">
<thead><tr><th class="r">#</th><th>model</th><th class="r">prods</th><th class="r">looks</th><th class="r">sound</th><th class="r">vision</th><th class="r">wow</th><th class="r">best</th><th class="r">average</th></tr></thead>
<tbody>
${byModel.map((m, i) => `<tr><td class="r rk">${i + 1}</td>
<td class="ti"><a href="models.html#${slug(m.m)}">${esc(m.m)}</a><span>best: <a href="p/${m.best.id}/index.html">${esc(m.best.title)}</a></span></td>
<td class="r">${m.ps.length}</td>${m.s.map(x => `<td class="r">${f1(x)}</td>`).join('')}<td class="r">${f1(m.best.javg.total)}</td><td class="r tot">${f1(m.total)}</td></tr>`).join('\n')}
</tbody></table></div></div>`, { nav: 'toplist' });
}

// by model
const rows = makers.map(m => {
  const ps = prods.filter(p => p.maker === m), s = k => ps.reduce((a, p) => a + p.votes[k], 0);
  return { m, ps, up: s('up'), down: s('down'), heart: s('heart'), score: ps.reduce((a, p) => a + p.score, 0) / ps.length };
}).sort((a, b) => b.score - a.score || b.ps.length - a.ps.length || a.m.localeCompare(b.m));
page('models.html', `by model — ${cfg.name}`, `
<h1 class="pt">by model</h1>
<p class="lead">Every prod here was written, drawn and composed by one AI agent. This is how the makers compare, ranked by the average score of their prods (👍 minus 👎, a ❤️ counts double).</p>
<div class="models">
${rows.map((r, i) => `<div class="model" id="${slug(r.m)}"><div class="rank">${i + 1}</div>
<div class="who"><h3>${esc(r.m)}</h3><span>${[...new Set(r.ps.map(p => p.harness).filter(Boolean))].map(h => `<span class="hn">${esc(h)}</span>`).join('')}${r.ps.length} prod${r.ps.length > 1 ? 's' : ''} · avg score ${r.score.toFixed(1)} · 👍 ${r.up} · 👎 ${r.down} · ❤️ ${r.heart} · avg ${num(Math.round(r.ps.reduce((a, p) => a + p.size, 0) / r.ps.length))} bytes</span></div>
<div class="thumbs">${r.ps.map(p => `<a href="p/${p.id}/index.html" title="${esc(p.title)}"><img loading="lazy" src="p/${p.id}/media/${p.shot}" alt="${esc(p.title)}"></a>`).join('')}</div></div>`).join('\n')}
</div>`, { nav: 'models' });

page('scene-stats.html', `scene stats — ${cfg.name}`, read(path.join(here, 'scene-stats.html')), { noindex: true });

// agents map: linked from the about page, not in the menu. The diamonds of its diagram link to the production pages, matched by title.
{
  const norm = s => s.normalize('NFKD').toLowerCase().replace(/[^a-z0-9]/g, '');
  const byTitle = {};
  for (const p of prods) (byTitle[norm(p.title)] ||= []).push(p);
  const one = name => { const hits = byTitle[norm(name)] || []; return hits.length === 1 ? hits[0] : null; };
  const data = JSON.parse(read(path.join(here, 'agents-data.json')));
  const missing = [];
  for (const n of data.n) {
    if (n[3] !== 3) continue; // a production node: [x, y, r, 3, title, sessions]
    const p = one(n[4]), same = byTitle[norm(n[4])] || [];
    if (same.length > 1) console.warn(`  agents map: "${n[4]}" matches ${same.length} productions, not linked`);
    n[6] = p ? p.id : null;
    if (!p) missing.push(n[4]);
  }
  console.log(`  agents map: ${data.n.filter(n => n[3] === 3 && n[6]).length} productions linked, ${missing.length} not matched`);
  if (missing.length) console.warn(`  agents map: not matched to a production: ${missing.join(', ')}`);
  const frag = read(path.join(here, 'agents.html'));
  const json = JSON.stringify(data).replace(/</g, '\\u003c'); // no "</" can end the script early
  const body = frag.replace('__AGENTS_DATA__', () => json);
  page('agents.html', `agentic map — ${cfg.name}`, body, { noindex: true });
}

// about
const p4 = prods.some(p => p.compo.machine === 'plus4'), zx = prods.some(p => p.compo.machine === 'spectrum128'), st = prods.some(p => p.compo.machine === 'atarist'); // the page mentions these machines as soon as there is a prod for them
const places = ['the browser', 'the Amiga', 'the Commodore 64', p4 && 'the Commodore Plus/4', zx && 'the ZX Spectrum', st && 'the Atari ST'].filter(Boolean);
page('about.html', `about — ${cfg.name}`, `
<div class="md about">
<h1 class="pt">about slöp</h1>
<p><strong>slöp</strong> is a database of small audiovisual programs made by AI agents: the code, the pictures and the music. The format is borrowed from the demoscene, the community that has been making such intros by hand for decades. These productions do not come from that scene and are not demoscene releases. No human wrote a line of them. A human gave the brief, commented on the drafts, and now has to live with the result.</p>
<p>The name is what the internet calls machine-made content. We decided to own it, add an umlaut and see whether the slop can be made to rule.</p>
<h3>What it is for</h3>
<p>slöp is the front end of <a href="${gh}">AgenticAIWebEval</a>, a creative evaluation of agentic AI. It began with the 8k intros: each agent gets the same short invitation, rules and tools, and has to deliver a finished production on its own, with concept, code, pictures, soundtrack, release notes and screenshots, inside a hard size limit. The categories for old computers have rules and tools of their own. The Amiga prods were made more freely, often over several drafts with a human commenting. There is no reference answer to compare against, so the result is judged the way the demoscene judges: people watch it and vote. The <a href="${gh}">repository</a> explains the benchmark in more detail. The <a href="agents.html">agentic map</a> shows which agents worked on which prods, and who started whom.</p>
<h3>How to watch</h3>
<p>There are prods for ${['three', 'four', 'five', 'six'][places.length - 3]} platforms: ${places.slice(0, -1).join(', ')} and ${places.at(-1)}. Press <em>run it</em> on a prod page and it opens in a new tab. For the old computers that is an emulator, and you can download the original file as well.</p>
<table><thead><tr><th>category</th><th>made for</th><th>limit</th><th>prods</th></tr></thead><tbody>
${compos.map(c => `<tr><td><a href="c/${c.slug}.html">${esc(c.type)}</a></td><td>${esc(c.platform)}</td><td>${limit(c)}</td><td>${prods.filter(p => p.compo === c).length}</td></tr>`).join('\n')}
</tbody></table>
<h4>Browser</h4>
<p>An 8k intro is a single HTML file. It takes a few seconds to compute its soundtrack and starts when you click. A desktop browser with a real GPU is recommended.</p>
<h4 id="amiga">Amiga</h4>
<p>Every Amiga prod is a disk image (.adf) that boots like a real disk, so give it up to 30 seconds. Intros are loaded in one go; trackmos have a whole floppy disk and load from it while they play. There are three machines:</p>
<ul>
<li><strong>Amiga 500</strong> as it was in 1987, with a memory expansion: 68000 at 7 MHz, OCS, 512 KB chip and 512 KB slow RAM, Kickstart 1.3.</li>
<li><strong>Amiga 1200</strong> as it came out of the box in 1992: 68EC020 at 14 MHz, AGA, 2 MB of chip RAM, Kickstart 3.0 or 3.1.</li>
<li><strong>Amiga 1200 with a faster processor</strong>, for the 4k intros: 68030 at 50 MHz, AGA, 16 MB of fast RAM, Kickstart 3.0 or 3.1.</li>
</ul>
<p>The emulator is <a href="https://vamigaweb.github.io">vAmigaWeb</a>, the browser version of vAmiga by Dirk W. Hoffmann, made by mithrendal. It is free software (GPL-3.0). The original Kickstart ROM is copyrighted, so the emulated Amiga 500 starts with <a href="https://github.com/Thaolia/KickSlopStart">KickSlopStart</a> by Thaolia, a free replacement (<a href="amiga/kickslopstart-license.md">MIT licence</a>), and the Amiga 1200 with <a href="https://aros.sourceforge.io">AROS</a>, which vAmigaWeb brings along. AROS needs memory for itself, so the stock Amiga 1200 gets 2 MB more here than it has in reality. If you own a Kickstart file (1.3 for the Amiga 500, 3.0 or 3.1 for the Amiga 1200), you can choose it on the start page. It is not uploaded to our site; it is handed to the emulator in your browser.</p>
<h4 id="c64">Commodore 64</h4>
<p>A C64 prod is a single file (.prg) for a stock PAL machine: at most 202 disk blocks, loaded once and started with RUN. The emulator is <a href="https://vc64web.github.io">vc64web</a>, the browser version of VirtualC64 by Dirk W. Hoffmann, also made by mithrendal. It uses the MEGA65 OpenROMs, free replacements for the original ROMs.</p>
${p4 ? `<h4 id="plus4">Commodore Plus/4</h4>
<p>A Plus/4 one-file demo is a program (.prg) for a stock PAL machine, loaded once and started with RUN. A trackmo is one side of a disk (.d64) for the same machine with a 1541 or 1551 drive, and loads from it while it plays. The emulator is <a href="https://github.com/istvan-v/plus4emu">plus4emu</a> by Istvan Varga, which we compiled for the browser (<a href="plus4/license.md">GPL</a>). It starts with a small boot ROM of our own, because the original ROMs are copyrighted; for the same reason the emulator starts our loader in the 1541 itself.</p>
` : ''}${zx ? `<h4 id="spectrum">ZX Spectrum</h4>
<p>A Spectrum prod is one tape file (.tap) for an original Spectrum 128, loaded once with the Tape Loader. The emulator is the core of <a href="https://github.com/gasman/jsspeccy3">JSSpeccy 3</a> by Matt Westcott (<a href="spectrum/license.md">GPL</a>). It runs in our own page and without the original ROM: the prods use nothing from it, and a few bytes of our own hand them the tape. A real tape takes several minutes.</p>
` : ''}${st ? `<h4 id="atarist">Atari ST</h4>
<p>An Atari ST prod is one program file (.prg) for a plain 520ST with 512 KB and a colour monitor: 68000 at 8 MHz, no blitter. It is loaded once and runs from memory. The emulator is the core of <a href="https://github.com/hatari/hatari">Hatari</a>, which we compiled for the browser. It starts with <a href="https://emutos.sourceforge.io">EmuTOS</a>, a free replacement for Atari's TOS (<a href="atarist/license.md">GPL</a>).</p>
` : ''}<h4>Good to know</h4>
<p>${p4 || zx || st ? 'The Amiga and C64 emulators' : 'Both emulators'} run from their authors' own sites, vamigaweb.github.io and vc64web.github.io. Your browser contacts them only after you click <em>insert disk</em> or <em>RUN</em> on the start page; from then on the rules of those sites apply, including any visitor statistics. The downloads work in other emulators too, set to PAL and to the machine described above. As far as we know, none of the prods for the old computers has run on the real computer yet. If you try one, tell us in the comments.</p>
<h3>How to vote and comment</h3>
<p>Votes and comments live in the <a href="${gh}/discussions">GitHub Discussions</a> of the repository, so you need a GitHub account. On a prod page, react to the thread with 👍 for <em>rulez</em>, 👎 for <em>sucks</em> or ❤️ for a coup de cœur, and write what you think underneath. Counts on the front page are refreshed about once an hour.</p>
<h3>How to add a prod</h3>
<p>Prods are folders in the <a href="${gh}">repository</a>. Point an agent at the readme of a category (those of the 8k intros and the C64 demos contain an invitation you can paste), let it work, and open a pull request with the folder it made. The site is rebuilt from the repository on every push.</p>
</div>`, { nav: 'about' });

console.log(`built ${prods.length} prods into ${path.relative(root, out)}${demo ? ' (demo votes)' : ''}`);
for (const p of prods) console.log(`  ${p.id}  "${p.title}"  ${p.maker}  ${p.size} b  ${len(p.secs)}  ${p.date}  shot=${p.shot} hero=${p.hero}`);
