"""第3.81版：「敵まで一直線」の直し その1（監査 docs/stages-audit-380.md の 0番と 直す順 1〜）。
  0. 最初の照準を「いちばん近い敵」に向けない。
     ・1〜3面（練習の面：n001〜n003）だけは これまでどおり いちばん近い敵（カップ）のほう（お手本・説明がそのまま通る）
     ・ほかの面・ボス：その面の1打目は 奥（↑＝地図の上）向き。ただし その先（±12°）に敵がいるときは 敵のいない向きへ 15°ずつ（右・左のじゅん）ずらす。
       2打目からは 前の打の向き（G.lastAim。面を始めるたびに消す）
     ・お手本（tutDemoShot）の「ルートが無いとき」は これまでどおり いちばん近い敵（nearAimDir）
  1. 作りなおした面（rev 15）：stages381.json の stages（一直線だった面）。面の番号・id・パー 2・仕掛けの順・名札の一言は同じ（名前は変える面もある）
     ・STAGES の形・名前・HIO_ROUTES・★3 の課題（STAGE_CH）を入れかえる
  2. 記録：第3.75〜3.80版と同じ。rev が変わる面だけ、ベスト・★・HIO・ルートの印・得点は「クリア済み（次の面は開いたまま）」だけ残して新しく始まる。
     消える前に、前の記録を ichinyan-bowl-arch-fix-v381 に、前のゴーストを ichinyan-bowl-ghost-arch381 に写して残す（消さない）。
     お知らせはホームで1回だけ（ichinyan-bowl-fix381-note）。前の版のお知らせがまだの端末では 1つにまとめる。コイン・きせかえ・開いた面・カレンダーはさわらない
     第3.80版の控えの関数（s100Archive）は「もう rev 14 の記録」を写さない
  ・引き継ぎコード：新しいキーは ichinyan-bowl-* に入る。ゴーストの控えは端末の中だけ（XF_SKIP）
物理・判定・点・ほかの遊びは変えない。
使い方: python3 patch381.py   （ichinyan-bowl.v380.html ＋ stages381.json → ichinyan-bowl.v381.html）"""
import sys, pathlib, json, re
HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / 'ichinyan-bowl.v380.html'
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / 'ichinyan-bowl.v381.html'
DATA = json.loads((HERE / 'stages381.json').read_text(encoding='utf-8'))
ST = DATA['stages']
s = SRC.read_text(encoding='utf-8')
J = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':'))


def once(old, new, what):
    global s
    n = s.count(old)
    if n != 1:
        sys.exit('%s: %d' % (what, n))
    s = s.replace(old, new)


# ================= 0. 最初の照準 =================
AIM0 = {'n010': 315, 'n015': 300, 'n016': 330, 'n018': 300, 'n038': 330}   # 決まりの向きが HIO の線に重なる面（s81/aim0.py）
once('''// 向きの初期値：いちばん近い敵（カップ）のほう
function defaultAimDir() {
  const b = G.ball;''', '''// いちばん近い敵（カップ）のほう（第3.80版までの 向きの初期値）
function nearAimDir() {
  const b = G.ball;''', 'nearAimDir')
once('''  return best || { x: 0, y: -1 };
}
function curAimDir() {''', '''  return best || { x: 0, y: -1 };
}
// 第3.81版：向きの初期値。1〜3面（練習）だけ いちばん近い敵。ほかは 1打目＝奥（↑。その先に敵がいれば 敵のいない向きへずらす）・2打目から＝前の打の向き（「照準そのままで強さだけ」で入る面をなくす）
const AIM_NEAR_IDS = ["n001", "n002", "n003"], AIM_CLEAR = 12;
// 下の決まりの向きが たまたま かべ打ちの HIO の線に重なる面は、向きを決めておく（度。s81/aim0.py で「決まりの次の候補のうち HIO にならない向き」を選んだ。tests/test_web_audit381.py が 100面を確かめる）
const AIM0 = AIM0_JSON;
function defaultAimDir() {
  if (G.courseIndex >= 0 && G.stage && AIM_NEAR_IDS.includes(G.stage.id)) return nearAimDir();
  const l = G.lastAim; if (l) return { x: l.x, y: l.y };
  const o0 = G.courseIndex >= 0 && G.stage ? AIM0[G.stage.id] : null; if (o0 != null) return { x: Math.cos(o0 * Math.PI / 180), y: Math.sin(o0 * Math.PI / 180) };
  // 1打目：奥（↑）。その先（±AIM_CLEAR°）に敵（カップ）がいるときは、敵のいない向きへ 15°ずつ（右・左のじゅん）ずらす
  const b = G.ball, ts = G.enemies.filter(e => e.alive).map(e => Math.atan2(e.y - b.y, e.x - b.x));
  if (G.cup) ts.push(Math.atan2(G.cup.y - b.y, G.cup.x - b.x));
  const free = a => ts.every(t => { let d = Math.abs(t - a) % (2 * Math.PI); if (d > Math.PI) d = 2 * Math.PI - d; return d >= AIM_CLEAR * Math.PI / 180; });
  for (let k = 0; k <= 12; k++) for (const sg of k ? [1, -1] : [1]) { const a = -Math.PI / 2 + sg * k * 15 * Math.PI / 180; if (free(a)) return { x: Math.cos(a), y: Math.sin(a) }; }
  return { x: 0, y: -1 };
}
function curAimDir() {'''.replace('AIM0_JSON', J(AIM0)), 'defaultAimDir')
once('const dir = rt ? { x: Math.cos(rt.a * Math.PI / 180), y: Math.sin(rt.a * Math.PI / 180) } : defaultAimDir();', 'const dir = rt ? { x: Math.cos(rt.a * Math.PI / 180), y: Math.sin(rt.a * Math.PI / 180) } : nearAimDir();', 'tutDemoShot')
once('  G.drag = null; G.aimDir = null; G.missPending = -1; G.physAcc = 0;\n', '  G.drag = null; G.aimDir = null; G.lastAim = null; G.missPending = -1; G.physAcc = 0;   // 第3.81版：前の打の向きは 面ごとに消す\n', 'startStage lastAim')
once('  G.drag = null; G.gdrag = null; G.press = null; G.boostWin = 0; G.abilityUsed = false; G.aimDir = null;\n', '  G.drag = null; G.gdrag = null; G.press = null; G.boostWin = 0; G.abilityUsed = false; G.aimDir = null;\n  if (!SANDBOX) { const dl = Math.hypot(dir.x, dir.y); if (dl > 0) G.lastAim = { x: dir.x / dl, y: dir.y / dl }; }   // 第3.81版：次の打の向きの初期値\n', 'shoot lastAim')
once('window.__game = { __scoreBounce: scoreBounce,', 'window.__game = { defaultAimDir, nearAimDir, AIM_NEAR_IDS, AIM0, AIM_CLEAR, __scoreBounce: scoreBounce,', '__game aim')

# ================= 1. STAGES（作りなおした面だけ。並びは変えない） =================
ORDER0 = re.findall(r'\n  \{ id: "(n\d+)", name:', s)
for d in ST:
    i0 = s.index('  { id: "%s", name:' % d['id']); i1 = min(s.index('\n  { id: "', i0 + 10), s.index('\n];', i0)) + 1
    head = '  { id: "%s", name: "%s", par: %d, rev: %d, hio: [%s, %s], minRegion: %d' % (d['id'], d['name'], d['par'], d['rev'], d['hio'][0], d['hio'][1], d['minRegion'])
    if d.get('newGimmick'): head += ', newGimmick: "%s"' % d['newGimmick']
    if d.get('needAbil'): head += ', needAbil: "%s"' % d['needAbil']
    t = head + ', map: [\n' + ''.join('    "%s",\n' % r for r in d['map']) + '  ]'
    if d.get('h'): t += ', h: [\n' + ''.join('    "%s",\n' % r for r in d['h']) + '  ]'
    s = s[:i0] + t + ' },   // 第3.81版：作りなおした（kyuppoke-src/patch381.py・stages381.json）\n' + s[i1:]
if re.findall(r'\n  \{ id: "(n\d+)", name:', s) != ORDER0: sys.exit('STAGES の並びが変わった')

# ================= 2. HIO_ROUTES =================
a = s.index('/*HIO_ROUTES*/const HIO_ROUTES = ') + len('/*HIO_ROUTES*/const HIO_ROUTES = '); b = s.index(';/*/HIO_ROUTES*/')
RT = json.loads(s[a:b])
for d in ST: RT[d['id']] = d['route']
s = s[:a] + J(RT) + s[b:]

# ================= 3. ★3 の課題 =================
a = s.index('const STAGE_CH = Object.freeze({') + len('const STAGE_CH = Object.freeze('); b = s.index('});', a) + 1
CH = json.loads(s[a:b])
for d in ST: CH[d['id']] = d['ch']
s = s[:a] + J(CH) + s[b:]

# ================= 4. 名札の一言（変える面だけ） =================
for d in ST:
    if d.get('intro'):
        s, n = re.subn(r'\n  %s: "[^"]*",' % d['id'], '\n  %s: "%s",' % (d['id'], d['intro']), s)
        if n != 1: sys.exit('INTRO_GIM %s: %d' % (d['id'], n))

# ================= 5. 英語 =================
once('const EN = {\n', 'const EN = {\n  // 第3.81版：作りなおした面の新しい名前・お知らせ\n  ' + ', '.join('%s: %s' % (json.dumps(k, ensure_ascii=False), json.dumps(v, ensure_ascii=False)) for k, v in DATA['en'].items()) + ',\n', 'EN')

# ================= 6. 記録（前の記録を写して残す）・お知らせ =================
# 第3.80版の控え：もう rev 14（第3.80版の面）の記録は そちらには写さない
once('for (const id of S100_IDS) { const r = raw.stages[id]; if (r && typeof r === "object" && !Array.isArray(r) && Number.isFinite(r.best) && r.best >= 1 && (Number.isInteger(r.rev) ? r.rev : 1) !== STAGE_REV.get(id)) { old[id] = r; n++; }',
     'for (const id of S100_IDS) { const r = raw.stages[id]; if (r && typeof r === "object" && !Array.isArray(r) && Number.isFinite(r.best) && r.best >= 1 && (Number.isInteger(r.rev) ? r.rev : 1) !== STAGE_REV.get(id) && !(r.rev >= 14)) { old[id] = r; n++; }', 'S100 rec')
once('for (const id of S100_IDS) { const r = db.s[id]; if (r && r.r !== STAGE_REV.get(id)) { old[id] = r; n++; }', 'for (const id of S100_IDS) { const r = db.s[id]; if (r && r.r !== STAGE_REV.get(id) && !(r.r >= 14)) { old[id] = r; n++; }', 'S100 ghost')
IDS = J([d['id'] for d in ST])
once('function loadSave() {\n  let raw = null; try { raw = JSON.parse(Store.getItem(SAVE_KEY)); } catch (e) {}\n',
     r"""// ---------- 第3.81版：一直線だった面の作りなおし。第3.80版と同じ形で、前の記録を消える前に写して残す ----------
const S381_IDS = """ + IDS + r""", S381_ARCH_KEY = "ichinyan-bowl-arch-fix-v381", S381_GH_ARCH_KEY = "ichinyan-bowl-ghost-arch381", S381_NOTE_KEY = "ichinyan-bowl-fix381-note";
const S381 = { n: 0, gh: 0 };
function s381Archive(raw) {
  try {
    if (!raw || typeof raw !== "object" || Array.isArray(raw) || !raw.stages || typeof raw.stages !== "object" || Array.isArray(raw.stages)) return 0;
    const old = {}; let n = 0;
    for (const id of S381_IDS) { const r = raw.stages[id]; if (r && typeof r === "object" && !Array.isArray(r) && Number.isFinite(r.best) && r.best >= 1 && (Number.isInteger(r.rev) ? r.rev : 1) !== STAGE_REV.get(id)) { old[id] = r; n++; } }
    if (!n) return 0;
    let a = null; try { a = JSON.parse(Store.getItem(S381_ARCH_KEY)); } catch (e) {}
    if (!a || typeof a !== "object" || Array.isArray(a) || !a.stages || typeof a.stages !== "object" || Array.isArray(a.stages)) a = { v: 1, at: Date.now(), stages: {} };
    for (const id in old) { const p = a.stages[id], q = old[id];
      if (!p || !Number.isFinite(p.best) || q.best < p.best || (q.best === p.best && (q.bestScore || 0) > (p.bestScore || 0))) { a.stages[id] = Object.assign({}, q); if (p && p.hio === true) a.stages[id].hio = true; }
      else if (q.hio === true) p.hio = true; }
    if (Array.isArray(raw.pk)) { const pk = [...new Set((Array.isArray(a.pk) ? a.pk : []).concat(raw.pk.filter(id => S381_IDS.includes(id))))]; if (pk.length) a.pk = pk; }
    Store.setItem(S381_ARCH_KEY, JSON.stringify(a));
    try { if (Store.getItem(S381_NOTE_KEY) !== "1") Store.setItem(S381_NOTE_KEY, "0"); } catch (e) {}
    S381.n += n; return n;
  } catch (e) { return 0; }
}
function s381GhostArchive(db) {
  try {
    const old = {}; let n = 0;
    for (const id of S381_IDS) { const r = db.s[id]; if (r && r.r !== STAGE_REV.get(id)) { old[id] = r; n++; } }
    if (!n) return 0;
    let a = null; try { a = JSON.parse(Store.getItem(S381_GH_ARCH_KEY)); } catch (e) {}
    if (!a || typeof a !== "object" || Array.isArray(a) || !a.s || typeof a.s !== "object" || Array.isArray(a.s)) a = { v: 1, s: {} };
    for (const id in old) if (!a.s[id] || old[id].n < a.s[id].n) a.s[id] = old[id];
    Store.setItem(S381_GH_ARCH_KEY, JSON.stringify(a));
    for (const id in old) delete db.s[id];
    Store.setItem(GHOST_KEY, JSON.stringify(db));
    S381.gh += n; return n;
  } catch (e) { return 0; }
}
function loadSave() {
  let raw = null; try { raw = JSON.parse(Store.getItem(SAVE_KEY)); } catch (e) {}
  s381Archive(raw);   // 第3.81版：normSave が 作りなおした面の前の記録を消す前に写す（前の版の控えより先）
""", 'loadSave')
once('  s100GhostArchive(db);   // 第3.80版：作りなおした面の前のゴースト（前の版の控えより先に見る）\n', '  s381GhostArchive(db);   // 第3.81版：作りなおした面の前のゴースト（前の版の控えより先に見る）\n  s100GhostArchive(db);   // 第3.80版：作りなおした面の前のゴースト（前の版の控えより先に見る）\n', 'ghLoad')
once('"ichinyan-bowl-ghost-arch379", "ichinyan-bowl-ghost-arch380"];', '"ichinyan-bowl-ghost-arch379", "ichinyan-bowl-ghost-arch380", "ichinyan-bowl-ghost-arch381"];', 'XF_SKIP')
# お知らせ：s40NoteMaybe に 第3.81版の分を足す（どれがまだでも 1つにまとめて1回）。第3.81版の分だけのときは「いくつかの面」の文
once('let v = null, w = null, x = null, y = null, z = null; try { v = Store.getItem(S40_NOTE_KEY);', 'let v = null, w = null, x = null, y = null, z = null, u = null; try { u = Store.getItem(S381_NOTE_KEY); v = Store.getItem(S40_NOTE_KEY);', 'note get')
once('if ((v !== "0" && w !== "0" && x !== "0" && y !== "0" && z !== "0") || G.screen !== "home"', 'if ((v !== "0" && w !== "0" && x !== "0" && y !== "0" && z !== "0" && u !== "0") || G.screen !== "home"', 'note cond')
once('if (z === "0") Store.setItem(S100_NOTE_KEY, "1"); if (both)', 'if (z === "0") Store.setItem(S100_NOTE_KEY, "1"); if (u === "0") Store.setItem(S381_NOTE_KEY, "1"); if (both)', 'note set')
once('  $("s20Title").textContent = t; if (ps[0]) ps[0].textContent = p; if (ps[1]) ps[1].textContent = S40_TX.s;\n  $("s20Pop").hidden = false; loopWake();\n  try { $("s20Go").focus({ preventScroll: true }); } catch (e) {}\n  return true;\n}\n// 第3.80版：お知らせの文字',
     '  const only381 = u === "0" && v !== "0" && w !== "0" && x !== "0" && y !== "0" && z !== "0";   // 第3.81版の分だけ（1〜20面のお知らせもまだなら「1〜100面」の文）\n  $("s20Title").textContent = only381 ? (both ? S100_TX.t[4] : S381_TX.t) : t; if (ps[0]) ps[0].textContent = only381 ? (both ? S100_TX.p[4] : S381_TX.p) : p; if (ps[1]) ps[1].textContent = S40_TX.s;\n  $("s20Pop").hidden = false; loopWake();\n  try { $("s20Go").focus({ preventScroll: true }); } catch (e) {}\n  return true;\n}\n// 第3.81版：お知らせの文字（一直線だった面を作りなおした）\nconst S381_TX = ' + J(DATA['tx']) + ';\nclrSafe("s381-nb", () => { if (S381.n) { const q = nbLoad(); for (const id of S381_IDS) if (save.stages[id]) q.rec[id] = nbRecSig(save.stages[id]); nbSave(); } });\nObject.assign(window.__game, { S381, S381_IDS, S381_ARCH_KEY, S381_GH_ARCH_KEY, S381_NOTE_KEY, s381Archive, s381GhostArchive });   // 第3.81版（テスト用の窓口）\n// 第3.80版：お知らせの文字', 'note text')
OUT.write_text(s, encoding='utf-8')
print('ok', OUT, len(s), 'stages', len(ST))
