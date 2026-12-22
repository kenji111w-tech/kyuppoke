// 第3.77版：21〜40面の確かめ用の bot（stages20_bot.js のあとに読む）。おやつの面では ころがしの候補に「おやつを t 秒で食べる」も入れる
// おやつを持ったまま回すと、おやつのボタンを毎コマ書きなおして とてもおそい・メモリがふえる → 確かめの間だけ ボタンの中身を書かない
(() => { for (const id of ['abilityBtn', 'abilityChip']) { const el = document.getElementById(id); if (!el) continue;
  try { Object.defineProperty(el, 'innerHTML', { get() { return ''; }, set(v) {}, configurable: true }); Object.defineProperty(el, 'textContent', { get() { return ''; }, set(v) {}, configurable: true }); el.setAttribute = function () {}; el.style.display = 'none'; } catch (e) {} } })();
// おやつの面の bot：ころがしの候補に「おやつを t 秒で食べる」（0.3・0.6・0.9 秒）も入れる。ほかは S20BOT.bot と同じ
S20BOT.botAb = function (st, lv, seed, noiseA, noiseP) { const g = __game, G = g.G, rnd = S20BOT.rng(seed), hist = [];
  const gauss = () => { let u = 0; for (let i = 0; i < 4; i++) u += rnd(); return (u - 2) * 1.732; };
  const O = (o, ab) => Object.assign({}, S20BOT.OPTS[o], ab != null ? { ab } : {});
  const replay = () => { S20BOT.load(st); for (const h of hist) { S20BOT.shot(h[0], h[1], h[2]); if (G.phase !== 'aim') return false; } return true; };
  const targets = () => { const t = G.enemies.filter(e => e.alive).map(e => [e.x, e.y]); if (G.cup) t.push([G.cup.x, G.cup.y]); return t; };
  const nearest = () => { const b = G.ball; let d = 1e9; for (const [x, y] of targets()) d = Math.min(d, Math.hypot(x - b.x, y - b.y)); return d; };
  const snack = /[gjzp]/.test(st.map.join(''));
  S20BOT.load(st); let guard = 0;
  while (guard++ < 12) { if (G.phase !== 'aim' || G.missPending >= 0 || G.stock <= 0) break;
    const b = G.ball, ts = targets(), cands = []; const os = lv >= 1 ? ['roll', 'fly'] : ['roll'];
    for (const [x, y] of ts) { const a0 = Math.atan2(y - b.y, x - b.x) * 180 / Math.PI; for (const da of [0, -6, 6, -14, 14]) for (const p of [0.22, 0.36, 0.5, 0.64, 0.8]) for (const o of os) { cands.push([a0 + da, p, O(o)]); if (snack && o === 'roll') for (const ab of [0.3, 0.6, 0.9]) cands.push([a0 + da, p, O(o, ab)]); } }
    for (let a = 0; a < 360; a += 30) cands.push([a, 0.6, O('roll')]);
    const k0 = G.enemies.filter(e => e.alive).length, stock0 = G.stock; let best = null;
    for (const c of cands) { if (!replay()) break; S20BOT.shot(c[0], c[1], c[2]);
      const cleared = G.phase === 'sink' || G.screen === 'clear', k1 = G.enemies.filter(e => e.alive).length;
      const sc = (cleared ? 1000 : 0) + 100 * (k0 - k1) - 40 * Math.max(0, stock0 - 1 + (k0 - k1) - G.stock) - (cleared ? 0 : nearest()) * 3 - Math.abs(c[1] - 0.5);
      if (!best || sc > best.sc) best = { sc, c }; }
    if (!best) break;
    const oo = Object.assign({}, best.c[2]); if (oo.ab != null) oo.ab = Math.max(0.05, +(oo.ab + (rnd() * 2 - 1) * 0.08).toFixed(2));
    const shot = [best.c[0] + gauss() * noiseA, Math.max(0.1, Math.min(1, Math.round((best.c[1] + (rnd() * 2 - 1) * noiseP) * 100) / 100)), oo];
    if (!replay()) break; S20BOT.shot(shot[0], shot[1], shot[2]); hist.push(shot);
    if (G.phase === 'sink' || G.screen === 'clear') return { clear: true, strokes: G.strokes }; }
  return { clear: false, strokes: hist.length }; };
