// The packer: LZ with bit-coded lengths, in the manner of ZX0 by Einar Saukas (format and code are our own).
// Stream: literals first. Bits are read from the top of a byte that is fetched when needed; whole bytes lie between them.
//   literals   gamma(n), n bytes
//   next bit   after literals: 0 = match at the last offset, 1 = match at a new offset
//              after a match:  0 = literals,                 1 = match at a new offset
//   last offset  gamma(length)
//   new offset   gamma(high + 1), low byte, gamma(length - 1)   with high:low = offset - 1; high + 1 = 256 ends the stream
//   gamma      value starts at 1; while the next bit is 0, append the bit after it
const gbits = n => 2 * (31 - Math.clz32(n)) + 1;

export function pack(src, depth = 400) {
  const n = src.length, INF = 1e15;
  // two arrivals per position: [0] after literals, [1] after a match. off = last offset, from/len/kind = how we got here
  const mk = () => ({ cost: new Float64Array(n + 1).fill(INF), off: new Int32Array(n + 1), len: new Int32Array(n + 1), kind: new Uint8Array(n + 1), prev: new Uint8Array(n + 1) });
  const L = mk(), M = mk(), head = new Int32Array(65536).fill(-1), next = new Int32Array(n).fill(-1);
  const matchLen = (i, o, max) => { let k = 0; while (k < max && src[i + k] === src[i + k - o]) k++; return k; };
  M.cost[0] = -1; M.off[0] = 0;                              // the first literals have no flag bit
  const relaxM = (i, len, cost, off, kind, prev) => { const e = i + len; if (cost < M.cost[e]) { M.cost[e] = cost; M.off[e] = off; M.len[e] = len; M.kind[e] = kind; M.prev[e] = prev; } };
  for (let i = 0; i < n; i++) {
    // literals: start a run after a match, or extend the run that ends here
    if (M.cost[i] < INF) { const c = M.cost[i] + 1 + 1 + 8; if (c < L.cost[i + 1]) { L.cost[i + 1] = c; L.off[i + 1] = M.off[i]; L.len[i + 1] = 1; } }
    if (i && L.cost[i] < INF) { const r = L.len[i], c = L.cost[i] + 8 + gbits(r + 1) - gbits(r); if (c < L.cost[i + 1]) { L.cost[i + 1] = c; L.off[i + 1] = L.off[i]; L.len[i + 1] = r + 1; } }
    if (i) {
      const max = n - i;
      if (L.cost[i] < INF && L.off[i] > 0) { const o = L.off[i], m = matchLen(i, o, max); for (let k = 1; k <= m; k++) relaxM(i, k, L.cost[i] + 1 + gbits(k), o, 0, 0); }
      const best = Math.min(L.cost[i], M.cost[i]), prev = L.cost[i] <= M.cost[i] ? 0 : 1;
      if (max >= 2) {
        const h = src[i] | src[i + 1] << 8; let done = 1;
        for (let p = head[h], d = 0; p >= 0 && d < depth && done < max; p = next[p], d++) {
          if (done > 1 && src[p + done] !== src[i + done]) continue;          // cannot be longer than what we have
          const o = i - p, m = matchLen(i, o, max); if (m <= done) continue;
          const c = best + 1 + gbits(((o - 1) >> 8) + 1) + 8;
          for (let k = done + 1; k <= m; k++) relaxM(i, k, c + gbits(k - 1), o, 1, prev);
          done = m;                                                            // nearer offsets come first, so they keep the short lengths
        }
      }
    }
    if (i + 1 < n) { const h = src[i] | src[i + 1] << 8; next[i] = head[h]; head[h] = i; }
  }
  const steps = [];
  for (let i = n, s = L.cost[n] <= M.cost[n] ? 0 : 1; i > 0;) {
    if (s === 0) { steps.push({ lit: true, at: i - L.len[i], len: L.len[i] }); i -= L.len[i]; s = 1; }
    else { const len = M.len[i], kind = M.kind[i], p = M.prev[i]; steps.push({ at: i - len, len, off: M.off[i], rep: kind === 0 }); i -= len; s = p; }
  }
  steps.reverse();
  const data = [], trace = []; let bitPos = -1, mask = 0;
  const bit = b => { if (!mask) { mask = 128; bitPos = data.length; data.push(0); } if (b) data[bitPos] |= mask; mask >>= 1; };
  const gamma = v => { for (let k = 30 - Math.clz32(v); k >= 0; k--) { bit(0); bit(v >> k & 1); } bit(1); };
  steps.forEach((s, i) => {
    if (s.lit) { if (i) bit(0); gamma(s.len); for (let k = 0; k < s.len; k++) data.push(src[s.at + k]); }
    else if (s.rep) { bit(0); gamma(s.len); }
    else { bit(1); gamma(((s.off - 1) >> 8) + 1); data.push(s.off - 1 & 255); gamma(s.len - 1); }
    trace.push([data.length, s.at + s.len]);
  });
  bit(1); gamma(256);
  // each entry: bytes certainly still unread start at [0] once [1] bytes are written; one byte earlier covers the bit buffer
  return { data: Uint8Array.from(data), trace: trace.map(([r, w], i) => [Math.max(0, i ? Math.min(r, data.length) - 1 : r - 1), w]) };
}

export function unpack(d) {
  let p = 0, buf = 0, left = 0; const out = [];
  const bit = () => { if (!left) { buf = d[p++]; left = 8; } return buf >> --left & 1; };
  const gamma = () => { let v = 1; while (!bit()) v = v << 1 | bit(); return v; };
  for (let off = 0, lit = true; ;) {
    if (lit) { for (let n = gamma(); n--;) out.push(d[p++]); if (!bit()) { for (let n = gamma(); n--;) out.push(out[out.length - off]); if (!bit()) continue; } }
    const h = gamma(); if (h > 255) return Uint8Array.from(out);
    off = (h - 1) * 256 + d[p++] + 1;
    for (let n = gamma() + 1; n--;) out.push(out[out.length - off]);
    lit = !bit();
    if (!lit) lit = false;
  }
}
