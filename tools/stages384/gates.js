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
