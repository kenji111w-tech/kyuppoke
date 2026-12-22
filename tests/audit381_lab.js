window.LAB = (() => {
  const g = __game, G = g.G;
  const OPTS = { roll: {fly:false,curve:0,spin:0}, fly: {fly:true,curve:0,spin:0}, top: {fly:true,curve:0,spin:1}, back: {fly:true,curve:0,spin:-1},
    cl: {fly:false,curve:-1,spin:0}, cr: {fly:false,curve:1,spin:0}, fcl: {fly:true,curve:-1,spin:0}, fcr: {fly:true,curve:1,spin:0} };
  function load(st) { g.loadMap(st.map, st.h); G.phase = 'aim'; G.timer = 0; }
  function settle(max) { let n = 0, tr = [];
    for (;;) { while (G.phase === 'roll' && n < (max||1500)) { g.update(1/60); n++; }
      if (G.phase === 'splash' || G.phase === 'ob') { tr.push(G.phase); while ((G.phase === 'splash' || G.phase === 'ob') && n < 6000) { g.update(1/60); n++; } }
      if (G.phase === 'aim') { g.update(1/60); n++; if (G.phase === 'roll' && n < (max||1500)) continue; }
      break; }
    return { n, tr }; }
  function shot(a, p, o) { const r = a * Math.PI / 180; g.shoot({ x: Math.cos(r), y: Math.sin(r) }, p, Object.assign({}, typeof o === 'string' ? OPTS[o] : o)); return settle(); }
  function wait(sec) { for (let t = 0; t < sec - 1e-9; t += 1/60) g.update(1/60); }
  // HIO scan: returns list of [a, p] hits
  function scan(st, o, a0, a1, da, p0, p1, dp, w) { const hits = [];
    for (let a = a0; a <= a1 + 1e-9; a += da) for (let p = p0; p <= p1 + 1e-9; p += dp) { load(st); if (w) wait(w); const pp = Math.round(p * 100) / 100; shot(a, pp, o);
      if (G.phase === 'sink' && G.strokes === 1) hits.push([a, pp]); }
    return hits; }
  function state() { return { phase: G.phase, strokes: G.strokes, stock: G.stock, alive: G.enemies.filter(e => e.alive).length, ball: [G.ball.x, G.ball.y, G.ball.z].map(v => Math.round(v * 100) / 100), cup: G.cup ? [G.cup.x, G.cup.y] : null }; }
  return { load, shot, settle, scan, state, wait, OPTS };
})();
LAB.trace = function (st, a, p, o, w) { const g = __game, G = g.G; LAB.load(st); if (w) LAB.wait(w); const r = a * Math.PI / 180; g.shoot({ x: Math.cos(r), y: Math.sin(r) }, p, Object.assign({}, typeof o === 'string' ? LAB.OPTS[o] : o));
  const out = []; let n = 0, alive = G.enemies.filter(e => e.alive).length; const b = G.ball;
  while (n < 3000) { if (G.phase !== 'roll') { g.update(1/60); n++; if (G.phase !== 'roll') break; }
    g.update(1/60); n++; const al = G.enemies.filter(e => e.alive).length;
    if (n % 6 === 0 || al !== alive || G.phase !== 'roll') out.push([+(n/60).toFixed(2), +b.x.toFixed(2), +b.y.toFixed(2), +b.z.toFixed(2), +Math.hypot(b.vx, b.vy).toFixed(1), b.air ? 'A' : '_', al, G.phase]);
    alive = al; if (G.phase === 'sink' || G.phase === 'ob' || G.phase === 'splash') break; }
  return out; };
LAB.near = function (st, a, p, o) { const g = __game, G = g.G; LAB.load(st); const r = a * Math.PI / 180; g.shoot({ x: Math.cos(r), y: Math.sin(r) }, p, Object.assign({}, typeof o === 'string' ? LAB.OPTS[o] : o));
  const m = new Map(), seq = []; let n = 0; const b = G.ball; let dist = 0, px = b.x, py = b.y;
  while (n < 12000 && G.phase === 'roll') { g.update(1/240); n++; dist += Math.hypot(b.x - px, b.y - py); px = b.x; py = b.y; const i = Math.floor(b.x), j = Math.floor(b.y), d = Math.hypot(b.x - i - .5, b.y - j - .5), k = i + ',' + j + ',' + seq.filter(s => s.k === i + ',' + j).length;
    const last = seq[seq.length - 1];
    if (last && last.i === i && last.j === j) { if (d < last.d) { last.d = d; last.v = Math.hypot(b.vx, b.vy); last.air = b.air; last.s = dist; } }
    else seq.push({ k: i + ',' + j, i, j, d, v: Math.hypot(b.vx, b.vy), air: b.air, s: dist }); }
  return { seq: seq.filter(s => s.d < 0.2).map(s => [s.i, s.j, +s.d.toFixed(2), +s.v.toFixed(1), s.air ? 'A' : '_', +s.s.toFixed(1)]), end: [+b.x.toFixed(2), +b.y.toFixed(2)], phase: G.phase }; };
LAB.pairs = function (st, o, a0, a1, da, p0, p1, dp) { const g = __game, G = g.G, pm = new Map();
  for (let a = a0; a <= a1 + 1e-9; a += da) for (let p = p0; p <= p1 + 1e-9; p += dp) { const pp = Math.round(p * 100) / 100; LAB.load(st); const r = a * Math.PI / 180; g.shoot({ x: Math.cos(r), y: Math.sin(r) }, pp, Object.assign({}, LAB.OPTS[o]));
    const b = G.ball, fh = new Map(), ct = new Map(), nb0 = G.bumpers.length; let n = 0, bn = -1;
    while (n < 2400 && G.phase === 'roll') { g.update(1/120); n++; const i = Math.floor(b.x), j = Math.floor(b.y), k = i + ',' + j, d = Math.hypot(b.x - i - .5, b.y - j - .5), gz = g.groundAt(b.x, b.y);
      if (bn < 0 && G.bumpers.length < nb0) bn = n; if (gz == null) continue; if (d < 0.55 && b.z - gz < 0.3 && !fh.has(k)) fh.set(k, n);
      if (d < 0.27 && !b.air && Math.hypot(b.vx, b.vy) < 3.1) { if (!ct.has(k)) ct.set(k, []); ct.get(k).push(n); } }
    if (G.phase !== 'aim') continue;
    for (const [rk, rn] of fh) for (const [ck, cl] of ct) { if (rk === ck) continue; const fc = fh.get(ck); if (fc !== undefined && fc <= rn) continue; if (!cl.some(x => x > rn && (!nb0 || (bn >= 0 && x > bn)))) continue;
      const key = rk + '>' + ck; if (!pm.has(key)) pm.set(key, []); pm.get(key).push([a, pp]); } }
  return [...pm.entries()].sort((x, y) => y[1].length - x[1].length).slice(0, 600); };
// ---- 仕上げの確かめ用 ----
LAB.route = function (st, a, p, o, w) { const g = __game, G = g.G; LAB.load(st); if (w) LAB.wait(w); const b = G.ball, pts = [[b.x, b.y, b.z]]; const r = a * Math.PI / 180;
  g.shoot({ x: Math.cos(r), y: Math.sin(r) }, p, Object.assign({}, LAB.OPTS[o])); let n = 0;
  while (G.phase === 'roll' && n < 2000) { g.update(0.05); n++; if (G.phase === 'roll') pts.push([b.x, b.y, b.z]); }
  const hio = G.phase === 'sink' && G.strokes === 1; if (hio) pts.push([G.cup.x, G.cup.y, G.cup.z]);
  const s = G.chs || {}; return { hio, pts: pts.map(q => q.map(v => Math.round(v * 100) / 100)), chs: { maxChain: s.maxChain, bank: s.bank, curve: s.curve, spin: s.spin, fly: s.fly, killTiles: s.killTiles, water: s.water, ob: s.ob, hurt: s.hurt }, score: G.score }; };
LAB.rng = function (seed) { let s = seed >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
// ふつうの人のつもりの bot：のこりの敵（カップ）へまっすぐ＋少しずらした向き・強さ4つ・ころがし（とフライ）を物理で試して、いちばん良い打ちを選び、手のぶれ（向き±3°・強さ±0.03）をのせて打つ
LAB.bot = function (st, lv, seed, noiseA, noiseP) { const g = __game, G = g.G, rnd = LAB.rng(seed), hist = [];
  const gauss = () => { let u = 0; for (let i = 0; i < 4; i++) u += rnd(); return (u - 2) * 1.732; };
  const replay = () => { LAB.load(st); for (const h of hist) { LAB.shot(h[0], h[1], h[2]); if (G.phase !== 'aim') return false; } return true; };
  const targets = () => { const t = G.enemies.filter(e => e.alive).map(e => [e.x, e.y]); if (G.cup) t.push([G.cup.x, G.cup.y]); return t; };
  const nearest = () => { const b = G.ball; let d = 1e9; for (const [x, y] of targets()) d = Math.min(d, Math.hypot(x - b.x, y - b.y)); return d; };
  LAB.load(st); let guard = 0;
  while (guard++ < 12) { if (G.phase !== 'aim' || G.missPending >= 0 || G.stock <= 0) break;
    const b = G.ball, ts = targets(), cands = []; const os = lv >= 1 ? ['roll', 'fly'] : ['roll'];
    for (const [x, y] of ts) { const a0 = Math.atan2(y - b.y, x - b.x) * 180 / Math.PI; for (const da of [0, -6, 6, -14, 14]) for (const p of [0.22, 0.36, 0.5, 0.64, 0.8]) for (const o of os) cands.push([a0 + da, p, o]); }
    for (let a = 0; a < 360; a += 30) cands.push([a, 0.6, 'roll']);
    const k0 = G.enemies.filter(e => e.alive).length, stock0 = G.stock; let best = null;
    for (const c of cands) { if (!replay()) break; LAB.shot(c[0], c[1], c[2]);
      const cleared = G.phase === 'sink' || G.screen === 'clear', k1 = G.enemies.filter(e => e.alive).length;
      const sc = (cleared ? 1000 : 0) + 100 * (k0 - k1) - 40 * Math.max(0, stock0 - 1 + (k0 - k1) - G.stock) - (cleared ? 0 : nearest()) * 3 - Math.abs(c[1] - 0.5);
      if (!best || sc > best.sc) best = { sc, c }; }
    if (!best) break;
    const shot = [best.c[0] + gauss() * noiseA, Math.max(0.1, Math.min(1, Math.round((best.c[1] + (rnd() * 2 - 1) * noiseP) * 100) / 100)), best.c[2]];
    if (!replay()) break; LAB.shot(shot[0], shot[1], shot[2]); hist.push(shot);
    if (G.phase === 'sink' || G.screen === 'clear') return { clear: true, strokes: G.strokes }; }
  return { clear: false, strokes: hist.length }; };
// ---- s40: 倒した順（sig）つきの打ち ----
LAB.sshot = function (a, p, o) { const g = __game, G = g.G; const r = a * Math.PI / 180; const oo = Object.assign({}, typeof o === 'string' ? LAB.OPTS[o] : o);
  const st0 = G.stock, dead0 = G.enemies.map(e => !e.alive); let sig = '', n = 0, tr = '';
  g.shoot({ x: Math.cos(r), y: Math.sin(r) }, p, oo);
  const chk = () => { for (let i = 0; i < G.enemies.length; i++) { const e = G.enemies[i]; if (!e.alive && !dead0[i] && !e.cupped) { dead0[i] = true; sig += i; } } };
  for (;;) { while (G.phase === 'roll' && n < 1800) { g.update(1/60); n++; chk(); }
    if (G.phase === 'splash' || G.phase === 'ob') { tr += G.phase[0]; while ((G.phase === 'splash' || G.phase === 'ob') && n < 6000) { g.update(1/60); n++; } }
    if (G.phase === 'aim') { g.update(1/60); n++; if (G.phase === 'roll' && n < 1800) continue; }
    break; }
  chk();
  const hio = G.phase === 'sink' || G.screen === 'clear';
  return { sig, tr, hio, hurt: (G.chs && G.chs.hurt) || 0, stock: G.stock, phase: G.phase, t: n / 60, x: G.ball.x, y: G.ball.y }; };
// 1打目の全部の打ち：[a,p,sig,flag] （flag: 1 HIO, 2 池/OB, 4 ハチダマ/トゲ床）
LAB.scan2 = function (st, o, a0, a1, da, p0, p1, dp, w) { const G = __game.G, out = [];
  for (let a = a0; a <= a1 + 1e-9; a += da) for (let p = p0; p <= p1 + 1e-9; p += dp) { LAB.load(st); if (w) LAB.wait(w); const pp = Math.round(p * 100) / 100; const r = LAB.sshot(a, pp, o);
    const clear = r.hio && G.strokes === 1; if (!r.sig && !clear) continue;
    out.push([+a.toFixed(2), pp, r.sig, (clear ? 1 : 0) | (r.tr ? 2 : 0) | (r.hurt ? 4 : 0)]); }
  return out; };
// 2打目：1打目 first=[a,p,o] のあと、bot と同じ候補でクリアできる打ちの数
LAB.second = function (st, first, w) { const g = __game, G = g.G; const re = () => { LAB.load(st); if (w) LAB.wait(w); LAB.shot(first[0], first[1], first[2]); return G.phase === 'aim' && G.stock > 0; };
  if (!re()) return { ok: 0, n: 0 };
  const b = G.ball, ts = G.enemies.filter(e => e.alive).map(e => [e.x, e.y]); if (G.cup) ts.push([G.cup.x, G.cup.y]); const cands = [];
  for (const [x, y] of ts) { const a0 = Math.atan2(y - b.y, x - b.x) * 180 / Math.PI; for (const da of [0, -4, 4, -10, 10]) for (const p of [0.18, 0.26, 0.36, 0.5, 0.64, 0.8]) for (const o of ['roll', 'fly']) cands.push([a0 + da, p, o]); }
  let ok = 0, best = null; for (const c of cands) { if (!re()) break; LAB.shot(c[0], c[1], c[2]); if (G.phase === 'sink' || G.screen === 'clear') { ok++; if (!best) best = c; } }
  return { ok, n: cands.length, best }; };
// おやつ：a,p ごとに、もらってから t 秒で使う HIO
LAB.scanAb = function (st, o, a0, a1, da, p0, p1, dp, t0, t1, dt) { const G = __game.G, out = [];
  for (let a = a0; a <= a1 + 1e-9; a += da) for (let p = p0; p <= p1 + 1e-9; p += dp) { const pp = Math.round(p * 100) / 100;
    LAB.load(st); const r0 = LAB.sshot(a, pp, o); if (!G.ability && !(r0.hio)) continue;
    for (let t = t0; t <= t1 + 1e-9; t += dt) { LAB.load(st); const oo = Object.assign({}, LAB.OPTS[o], { ab: +t.toFixed(2) }); const r = LAB.sshot(a, pp, oo); if (r.hio && G.strokes === 1 && G.abilityUsed) out.push([+a.toFixed(2), pp, +t.toFixed(2), r.sig]); } }
  return out; };
LAB.routeAb = function (st, a, p, o, ab) { const g = __game, G = g.G; LAB.load(st); const b = G.ball, pts = [[b.x, b.y, b.z]]; const r = a * Math.PI / 180;
  g.shoot({ x: Math.cos(r), y: Math.sin(r) }, p, Object.assign({}, LAB.OPTS[o], ab != null ? { ab } : {})); let n = 0, abp = null;
  while (G.phase === 'roll' && n < 2000) { const u = G.abilityUsed; g.update(0.05); n++; if (!u && G.abilityUsed && !abp) abp = [b.x, b.y, b.z]; if (G.phase === 'roll') pts.push([b.x, b.y, b.z]); }
  const hio = G.phase === 'sink' && G.strokes === 1; if (hio) pts.push([G.cup.x, G.cup.y, G.cup.z]);
  const s = G.chs || {}; const R = q => q.map(v => Math.round(v * 100) / 100);
  return { hio, pts: pts.map(R), abp: abp ? R(abp) : null, used: !!G.abilityUsed, chs: { maxChain: s.maxChain, bank: s.bank, curve: s.curve, spin: s.spin, fly: s.fly, abil: s.abil, killTiles: s.killTiles, water: s.water, ob: s.ob, hurt: s.hurt }, score: G.score }; };
// ---- s40: 敵を置く場所さがし（敵なしの地図で、2体たおして3体目で止まる打ちの数がいちばん多い置き方） ----
LAB.place = function (st, o, da, dp, top, a0, a1) { const g = __game, G = g.G, W = st.map[0].length, H0 = st.map.length;
  const map = st.map.concat(['#r#r' + '#'.repeat(W - 4), '#'.repeat(W)]), hh = st.h ? st.h.concat([st.h[H0 - 1], st.h[H0 - 1]]) : undefined, s2 = { map, h: hh };
  const T = new Map(); let px = 0, py = 0;
  for (let a = a0 || 0; a <= (a1 == null ? 359.99 : a1) + 1e-9; a += da) for (let p = 0.2; p <= 1 + 1e-9; p += dp) { const pp = Math.round(p * 100) / 100; LAB.load(s2); const b = G.ball; px = b.x; py = b.y; const st0 = G.stock;
    const r = a * Math.PI / 180; g.shoot({ x: Math.cos(r), y: Math.sin(r) }, pp, Object.assign({}, LAB.OPTS[o]));
    const fh = new Map(), fw = new Map(), ct = new Map(); let n = 0;
    while (n < 2400 && G.phase === 'roll') { g.update(1/120); n++; const i = Math.floor(b.x), j = Math.floor(b.y); if (j < 0 || j >= H0 || i < 0 || i >= W) continue; const gz = g.groundAt(b.x, b.y); if (gz == null) continue;
      for (let dj = -1; dj <= 1; dj++) for (let di = -1; di <= 1; di++) { const ii = i + di, jj = j + dj; if (jj < 0 || jj >= H0 || ii < 0 || ii >= W || st.map[jj][ii] !== '.') continue; const k = ii + ',' + jj, d = Math.hypot(b.x - ii - .5, b.y - jj - .5), gk = g.groundAt(ii + .5, jj + .5);
        const dz = b.z - gk; if (d < 0.7 && Math.abs(dz) < 0.45 && !fw.has(k)) fw.set(k, n); if (d < 0.5 && Math.abs(dz) < 0.25 && !fh.has(k)) fh.set(k, n);
        if (d < 0.25 && !b.air && Math.hypot(b.vx, b.vy) < 3.0) { if (!ct.has(k)) ct.set(k, n); else ct.set(k, Math.max(ct.get(k), n)); } } }
    if (G.phase !== 'aim' || G.stock !== st0 - 1) continue;
    const used = Object.keys((G.chs && G.chs.shotTiles) || {}).sort().join('+') + (G.shotScore && G.shotScore.walls ? ' w' + G.shotScore.walls : '') + (G.shotScore && G.shotScore.bumpers ? ' b' : '');
    const cells = [...fh.keys()].filter(k => { const [i, j] = k.split(',').map(Number); return Math.hypot(i + .5 - px, j + .5 - py) >= 1.9; });
    for (const [ck, cn] of ct) { const cw = fw.get(ck); const [ci, cj] = ck.split(',').map(Number); if (Math.hypot(ci + .5 - px, cj + .5 - py) < 2.5) continue;
      const pre = cells.filter(k => k !== ck && fh.get(k) < cn);
      for (let x = 0; x < pre.length; x++) for (let y = x + 1; y < pre.length; y++) { const e1 = pre[x], e2 = pre[y], kt = Math.max(fh.get(e1), fh.get(e2)); if (cw <= kt) continue;
        const [i1, j1] = e1.split(',').map(Number), [i2, j2] = e2.split(',').map(Number); if (Math.hypot(i1 - i2, j1 - j2) < 2 || Math.hypot(i1 - ci, j1 - cj) < 2 || Math.hypot(i2 - ci, j2 - cj) < 2) continue;
        const key = (e1 < e2 ? e1 + '|' + e2 : e2 + '|' + e1) + '|' + ck; let v = T.get(key); if (!v) { v = { n: 0, u: {}, s: [] }; T.set(key, v); } v.n++; v.u[used] = (v.u[used] || 0) + 1; if (v.s.length < 40) v.s.push([a, pp]); } } }
  return [...T.entries()].sort((x, y) => y[1].n - x[1].n).slice(0, top || 60).map(([k, v]) => [k, v.n, v.u, v.s[Math.floor(v.s.length / 2)]]); };
// ---- s40b: 打ちを先に決めて その線の上に敵を置く（敵がもう置いてある地図・おやつ・4体・打ち方いろいろ） ----
LAB.placeN = function (st, o, da, dp, top, k, ab, a0, a1, p0) { const g = __game, G = g.G, W = st.map[0].length, H0 = st.map.length;
  const map = st.map.concat(['#r#r' + '#'.repeat(W - 4), '#'.repeat(W)]), hh = st.h ? st.h.concat([st.h[H0 - 1], st.h[H0 - 1]]) : undefined, s2 = { map, h: hh };
  const T = new Map(); let px = 0, py = 0;
  for (let a = a0 || 0; a <= (a1 == null ? 359.99 : a1) + 1e-9; a += da) for (let p = p0 || 0.2; p <= 1 + 1e-9; p += dp) { const pp = Math.round(p * 100) / 100; LAB.load(s2); const b = G.ball; px = b.x; py = b.y;
    const nPre = G.enemies.length - 2; const oo = Object.assign({}, typeof o === 'string' ? LAB.OPTS[o] : o); if (ab != null) oo.ab = ab;
    const r = a * Math.PI / 180; g.shoot({ x: Math.cos(r), y: Math.sin(r) }, pp, oo);
    const fh = new Map(), fw = new Map(), ct = new Map(); let n = 0, tPre = 0, aliveP = nPre;
    while (n < 2400 && G.phase === 'roll') { g.update(1/120); n++; if (aliveP) { let al = 0; for (let q = 0; q < nPre; q++) if (G.enemies[q].alive) al++; if (al < aliveP) { aliveP = al; tPre = n; } }
      const i = Math.floor(b.x), j = Math.floor(b.y); if (j < 0 || j >= H0 || i < 0 || i >= W) continue; const gz = g.groundAt(b.x, b.y); if (gz == null) continue;
      for (let dj = -1; dj <= 1; dj++) for (let di = -1; di <= 1; di++) { const ii = i + di, jj = j + dj; if (jj < 0 || jj >= H0 || ii < 0 || ii >= W || st.map[jj][ii] !== '.') continue; const key = ii + ',' + jj, d = Math.hypot(b.x - ii - .5, b.y - jj - .5), gk = g.groundAt(ii + .5, jj + .5);
        const dz = b.z - gk; if (d < 0.7 && Math.abs(dz) < 0.45 && !fw.has(key)) fw.set(key, n); if (d < (k >= 3 ? 0.4 : 0.5) && Math.abs(dz) < 0.25 && !fh.has(key)) fh.set(key, n);
        if (d < 0.25 && !b.air && Math.hypot(b.vx, b.vy) < 3.0) { if (!ct.has(key)) ct.set(key, n); else ct.set(key, Math.max(ct.get(key), n)); } } }
    if (G.phase !== 'aim' || aliveP || (G.chs && G.chs.hurt) || (ab != null && !G.abilityUsed)) continue;
    const used = Object.keys((G.chs && G.chs.shotTiles) || {}).sort().join('+') + (G.shotScore && G.shotScore.walls ? ' w' + G.shotScore.walls : '') + (G.shotScore && G.shotScore.bank ? ' k' + G.shotScore.bank : '') + (G.shotScore && G.shotScore.bumpers ? ' b' : '');
    const cells = [...fh.keys()].filter(c => { const [i, j] = c.split(',').map(Number); return Math.hypot(i + .5 - px, j + .5 - py) >= 1.9; });
    const far = (x, y) => { const [i1, j1] = x.split(',').map(Number), [i2, j2] = y.split(',').map(Number); return Math.hypot(i1 - i2, j1 - j2) >= 2; };
    for (const [ck, cn] of ct) { const cw = fw.get(ck); const [ci, cj] = ck.split(',').map(Number); if (Math.hypot(ci + .5 - px, cj + .5 - py) < 2.5 || cw <= tPre) continue;
      const pre = cells.filter(c => c !== ck && fh.get(c) < cn && fh.get(c) < cw && far(c, ck)).sort();
      const add = (ks) => { const key = ks.join('|') + '|' + ck; let v = T.get(key); if (!v) { v = { n: 0, u: {}, s: [] }; T.set(key, v); } v.n++; v.u[used] = (v.u[used] || 0) + 1; if (v.s.length < 60) v.s.push([a, pp]); };
      if (k === 1) for (const e1 of pre) add([e1]);
      else if (k === 2) { for (let x = 0; x < pre.length; x++) for (let y = x + 1; y < pre.length; y++) if (far(pre[x], pre[y])) add([pre[x], pre[y]]); }
      else for (let x = 0; x < pre.length; x++) for (let y = x + 1; y < pre.length; y++) if (far(pre[x], pre[y])) for (let z = y + 1; z < pre.length; z++) if (far(pre[x], pre[z]) && far(pre[y], pre[z])) add([pre[x], pre[y], pre[z]]); } }
  return [...T.entries()].sort((x, y) => y[1].n - x[1].n).slice(0, top || 60).map(([key, v]) => [key, v.n, v.u, v.s[Math.floor(v.s.length / 2)]]); };
// 1打目の全部の打ち（打ち方 o は名前か、おやつの時刻つきの形）
LAB.scan3 = function (st, o, da, dp, ab, a0, a1) { const G = __game.G, out = []; const oo = Object.assign({}, typeof o === 'string' ? LAB.OPTS[o] : o); if (ab != null) oo.ab = ab;
  for (let a = a0 || 0; a <= (a1 == null ? 359.99 : a1) + 1e-9; a += da) for (let p = 0.1; p <= 1 + 1e-9; p += dp) { LAB.load(st); const pp = Math.round(p * 100) / 100; const r = LAB.sshot(a, pp, oo);
    const clear = r.hio && G.strokes === 1; if (!r.sig && !clear) continue;
    out.push([+a.toFixed(2), pp, r.sig, (clear ? 1 : 0) | (r.tr ? 2 : 0) | (r.hurt ? 4 : 0) | (G.abilityUsed ? 8 : 0)]); }
  return out; };
// おやつを取ったときの飾り（.abFly の DOM とアニメ）が、物理だけ回す確かめでは消えずにたまる → 面を読むたびに消す・アニメは作らない
(() => { const ld = LAB.load; LAB.load = function (st) { document.querySelectorAll('.abFly').forEach(e => e.remove()); return ld(st); };
  Element.prototype.animate = function () { return { cancel() {}, finish() {} }; }; })();
// おやつを持ったまま回すと、おやつのボタンを毎コマ書きなおして とてもおそい・メモリがふえる → 確かめの間だけ ボタンの中身を書かない
(() => { for (const id of ['abilityBtn', 'abilityChip']) { const el = document.getElementById(id); if (!el) continue;
  try { Object.defineProperty(el, 'innerHTML', { get() { return ''; }, set(v) {}, configurable: true }); Object.defineProperty(el, 'textContent', { get() { return ''; }, set(v) {}, configurable: true }); el.setAttribute = function () {}; el.style.display = 'none'; } catch (e) {} } })();
// おやつの面の bot：ころがしの候補に「おやつを t 秒で食べる」（0.3・0.6・0.9 秒）も入れる。ほかは LAB.bot と同じ
LAB.botAb = function (st, lv, seed, noiseA, noiseP) { const g = __game, G = g.G, rnd = LAB.rng(seed), hist = [];
  const gauss = () => { let u = 0; for (let i = 0; i < 4; i++) u += rnd(); return (u - 2) * 1.732; };
  const O = (o, ab) => Object.assign({}, LAB.OPTS[o], ab != null ? { ab } : {});
  const replay = () => { LAB.load(st); for (const h of hist) { LAB.shot(h[0], h[1], h[2]); if (G.phase !== 'aim') return false; } return true; };
  const targets = () => { const t = G.enemies.filter(e => e.alive).map(e => [e.x, e.y]); if (G.cup) t.push([G.cup.x, G.cup.y]); return t; };
  const nearest = () => { const b = G.ball; let d = 1e9; for (const [x, y] of targets()) d = Math.min(d, Math.hypot(x - b.x, y - b.y)); return d; };
  const snack = /[gjzp]/.test(st.map.join(''));
  LAB.load(st); let guard = 0;
  while (guard++ < 12) { if (G.phase !== 'aim' || G.missPending >= 0 || G.stock <= 0) break;
    const b = G.ball, ts = targets(), cands = []; const os = lv >= 1 ? ['roll', 'fly'] : ['roll'];
    for (const [x, y] of ts) { const a0 = Math.atan2(y - b.y, x - b.x) * 180 / Math.PI; for (const da of [0, -6, 6, -14, 14]) for (const p of [0.22, 0.36, 0.5, 0.64, 0.8]) for (const o of os) { cands.push([a0 + da, p, O(o)]); if (snack && o === 'roll') for (const ab of [0.3, 0.6, 0.9]) cands.push([a0 + da, p, O(o, ab)]); } }
    for (let a = 0; a < 360; a += 30) cands.push([a, 0.6, O('roll')]);
    const k0 = G.enemies.filter(e => e.alive).length, stock0 = G.stock; let best = null;
    for (const c of cands) { if (!replay()) break; LAB.shot(c[0], c[1], c[2]);
      const cleared = G.phase === 'sink' || G.screen === 'clear', k1 = G.enemies.filter(e => e.alive).length;
      const sc = (cleared ? 1000 : 0) + 100 * (k0 - k1) - 40 * Math.max(0, stock0 - 1 + (k0 - k1) - G.stock) - (cleared ? 0 : nearest()) * 3 - Math.abs(c[1] - 0.5);
      if (!best || sc > best.sc) best = { sc, c }; }
    if (!best) break;
    const oo = Object.assign({}, best.c[2]); if (oo.ab != null) oo.ab = Math.max(0.05, +(oo.ab + (rnd() * 2 - 1) * 0.08).toFixed(2));
    const shot = [best.c[0] + gauss() * noiseA, Math.max(0.1, Math.min(1, Math.round((best.c[1] + (rnd() * 2 - 1) * noiseP) * 100) / 100)), oo];
    if (!replay()) break; LAB.shot(shot[0], shot[1], shot[2]); hist.push(shot);
    if (G.phase === 'sink' || G.screen === 'clear') return { clear: true, strokes: G.strokes }; }
  return { clear: false, strokes: hist.length }; };
// 第3.81版：一直線の合格の線（監査 docs/stages-audit-380.md）
window.GATE = (() => { const g = __game, G = g.G;
  const O = c => typeof c === 'string' ? Object.assign({}, LAB.OPTS[c]) : Object.assign({}, c);
  const hioShot = (st, a, p, o) => { LAB.load(st); LAB.shot(a, p, O(o)); return G.phase === 'sink' && G.strokes === 1; };
  // (a) 敵1体のまん中へ まっすぐ（ころがし・強さ 0.2〜1.0 を 0.02 きざみ）で HIO になる強さの数（敵ごと）
  function direct(st, o) { LAB.load(st); const b = G.ball, sx = b.x, sy = b.y, ens = G.enemies.map(e => [e.x, e.y]), out = [];
    for (const [x, y] of ens) { const a = Math.atan2(y - sy, x - sx) * 180 / Math.PI; let n = 0; for (let p = 0.2; p <= 1 + 1e-9; p += 0.02) if (hioShot(st, a, Math.round(p * 100) / 100, o || 'roll')) n++;
      out.push({ a: +(((a % 360) + 360) % 360).toFixed(1), d: +Math.hypot(x - sx, y - sy).toFixed(2), n }); }
    return out; }
  // (b)(c) 形だけ：いちばん近い敵の向き・一列度（スタートから敵のどれかへ引いた線から、ほかの敵がいちばん外れる長さ。その最小）
  function geo(st) { LAB.load(st); const b = G.ball, sx = b.x, sy = b.y, ens = G.enemies.map(e => [e.x, e.y]); let near = null, nd = 1e9, col = 1e9;
    for (const [x, y] of ens) { const d = Math.hypot(x - sx, y - sy); if (d < nd) { nd = d; near = Math.atan2(y - sy, x - sx) * 180 / Math.PI; }
      const dx = (x - sx) / d, dy = (y - sy) / d; let m = 0; for (const [u, v] of ens) m = Math.max(m, Math.abs((u - sx) * dy - (v - sy) * dx)); col = Math.min(col, m); }
    return { near: +(((near % 360) + 360) % 360).toFixed(1), col: +col.toFixed(2), n: ens.length, start: [sx, sy] }; }
  // 照準そのまま：向き dir（度）で 強さ 0.1〜1.0 を 0.02 きざみ。HIO の強さの数
  function aimHio(st, a, o) { let n = 0; for (let p = 0.1; p <= 1 + 1e-9; p += 0.02) if (hioShot(st, a, Math.round(p * 100) / 100, o || 'roll')) n++; return n; }
  // 本物の面の始まり（startStage）での 最初の照準の向き（度）と、その向きで HIO になる強さの数
  function defAim(i, boss) { const c = boss ? g.BOSS_STAGES[i] : g.STAGES[i]; g.startStage(c, boss ? -5 : i); G.phase = 'aim'; G.timer = 0; const d = g.defaultAimDir(), a = Math.atan2(d.y, d.x) * 180 / Math.PI;
    const st = { map: c.map, h: c.h }; let n = 0, ps = [];
    if (!boss) for (let p = 0.1; p <= 1 + 1e-9; p += 0.02) { const pp = Math.round(p * 100) / 100; if (hioShot(st, a, pp, 'roll')) { n++; ps.push(pp); } }
    return { id: c.id, a: +(((a % 360) + 360) % 360).toFixed(1), n, ps: ps.length ? [ps[0], ps[ps.length - 1]] : null }; }
  // (d) おやつなしの HIO（打ち方ごとの数）
  function noSnack(st, list) { const out = {}; for (const [o, da, dp] of list) { const rows = LAB.scan2(st, o, 0, 359.9, da, 0.1, 1.0, dp, 0); const h = rows.filter(r => r[3] & 1); out[o] = { n: h.length, ex: h.slice(0, 5).map(r => r.slice(0, 2)) }; } return out; }
  return { direct, geo, aimHio, defAim, noSnack, hioShot }; })();
