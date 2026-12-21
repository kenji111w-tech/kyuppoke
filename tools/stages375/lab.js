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
