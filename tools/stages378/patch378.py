"""第3.78版：41〜60面の作りなおし（Fable が「打ちを先に決めて その線の上に敵と仕掛けを置く」やり方で設計し、本物の物理で確かめた。データは stages378.json）。
  ・作りなおした面（rev 12）：stages378.json の stages（41〜60面の20面と、第3.77版の残りの直し＝22面〔敵の置き方〕・26面〔坂の道を2マス幅に〕）。ボス（b05・b06）は変えない。
    33・39面は 地図・rev はそのまま、ホールインワンのルートと★3 の課題だけ「かべではねてから敵をたおす」に入れかえる（routeOnly）
    面の番号・id・仕掛けが初めて出る順（41 キックパネル・43 わたあめ・51 回転台）・パー 2 は同じ
  ・STAGES の形・名前・HIO_ROUTES・★3 の課題（STAGE_CH）・名札の一言（INTRO_GIM）を入れかえる
  ・記録：第3.75〜3.77版と同じ。rev が変わるので、作りなおした面のベスト・★・HIO・ルートの印・得点は「クリア済み（次の面は開いたまま）」だけ残して新しく始まる。
    消える前に、前の記録を ichinyan-bowl-arch-s60-v378 に、前のゴーストを ichinyan-bowl-ghost-arch378 に写して残す（消さない）。
    お知らせはホームで1回だけ（ichinyan-bowl-s60-note）。前の版のお知らせがまだの端末では 1つにまとめる。コイン・きせかえ・開いた面・カレンダーはさわらない
    第3.77版の控えの関数（s40bArchive）は「もう rev 11 の記録」を写さない（同じ面を また直したときに 前の版のお知らせが出なおすのを防ぐ）
  ・みんなの最高得点：版のない古い点を使わない面（TS_REV_NEED）に、作りなおした 1〜10・20・30・60面を足す
  ・引き継ぎコード：新しいキーは ichinyan-bowl-* に入る。ゴーストの控えは端末の中だけ（XF_SKIP）
物理・判定・点・ほかの遊びは変えない。
使い方: python3 patch378.py   （ichinyan-bowl.v377.html ＋ stages378.json → ichinyan-bowl.v378.html）"""
import sys, pathlib, json, re
HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / 'ichinyan-bowl.v377.html'
OUT = HERE / 'ichinyan-bowl.v378.html'
DATA = json.loads((HERE / 'stages378.json').read_text(encoding='utf-8'))
ST = DATA['stages']
s = SRC.read_text(encoding='utf-8')
J = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':'))


def once(old, new, what):
    global s
    n = s.count(old)
    if n != 1:
        sys.exit('%s: %d' % (what, n))
    s = s.replace(old, new)


# ================= 1. STAGES（作りなおした面だけ） =================
for d in ST:
    if d.get('routeOnly'): continue   # 33・39面：地図・rev はそのまま（ルートと★3 の課題だけ）
    i0 = s.index('  { id: "%s", name:' % d['id']); i1 = s.index('\n  { id: "', i0 + 10) + 1
    head = '  { id: "%s", name: "%s", par: %d, rev: %d, hio: [%s, %s], minRegion: %d' % (d['id'], d['name'], d['par'], d['rev'], d['hio'][0], d['hio'][1], d['minRegion'])
    if d.get('newGimmick'): head += ', newGimmick: "%s"' % d['newGimmick']
    if d.get('needAbil'): head += ', needAbil: "%s"' % d['needAbil']
    t = head + ', map: [\n' + ''.join('    "%s",\n' % r for r in d['map']) + '  ]'
    if d.get('h'): t += ', h: [\n' + ''.join('    "%s",\n' % r for r in d['h']) + '  ]'
    s = s[:i0] + t + ' },   // 第3.78版：作りなおした（kyuppoke-src/patch378.py・stages378.json）\n' + s[i1:]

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

# ================= 4. 名札の一言（入れかえる面だけ） =================
for d in ST:
    if d.get('intro'):
        s, n = re.subn(r'\n  %s: "[^"]*",' % d['id'], '\n  %s: "%s",' % (d['id'], d['intro']), s)
        if n != 1: sys.exit('INTRO_GIM %s: %d' % (d['id'], n))

# ================= 5. 英語 =================
once('const EN = {\n', 'const EN = {\n  // 第3.78版：作りなおした面の新しい名前・一言・お知らせ\n  ' + ', '.join('%s: %s' % (json.dumps(k, ensure_ascii=False), json.dumps(v, ensure_ascii=False)) for k, v in DATA['en'].items()) + ',\n', 'EN')

# ================= 6. 記録（前の記録を写して残す）・お知らせ =================
# 第3.77版の控え：もう rev 11（第3.77版の面）の記録は そちらには写さない（第3.78版で また直した面は 第3.78版の控えだけに入る。前のお知らせも出しなおさない）
once('for (const id of S40B_IDS) { const r = raw.stages[id]; if (r && typeof r === "object" && !Array.isArray(r) && Number.isFinite(r.best) && r.best >= 1 && (Number.isInteger(r.rev) ? r.rev : 1) !== STAGE_REV.get(id)) { old[id] = r; n++; }',
     'for (const id of S40B_IDS) { const r = raw.stages[id]; if (r && typeof r === "object" && !Array.isArray(r) && Number.isFinite(r.best) && r.best >= 1 && (Number.isInteger(r.rev) ? r.rev : 1) !== STAGE_REV.get(id) && !(r.rev >= 11)) { old[id] = r; n++; }', 'S40B rec')
once('for (const id of S40B_IDS) { const r = db.s[id]; if (r && r.r !== STAGE_REV.get(id)) { old[id] = r; n++; }', 'for (const id of S40B_IDS) { const r = db.s[id]; if (r && r.r !== STAGE_REV.get(id) && !(r.r >= 11)) { old[id] = r; n++; }', 'S40B ghost')
IDS = J([d['id'] for d in ST if not d.get('routeOnly')])
once('function loadSave() {\n  let raw = null; try { raw = JSON.parse(Store.getItem(SAVE_KEY)); } catch (e) {}\n',
     r"""// ---------- 第3.78版：41〜60面の作りなおし（と 第3.77版の残りの直し）。第3.77版と同じ形で、前の記録を消える前に写して残す ----------
const S60_IDS = """ + IDS + r""", S60_ARCH_KEY = "ichinyan-bowl-arch-s60-v378", S60_GH_ARCH_KEY = "ichinyan-bowl-ghost-arch378", S60_NOTE_KEY = "ichinyan-bowl-s60-note";
const S60 = { n: 0, gh: 0 };
function s60Archive(raw) {
  try {
    if (!raw || typeof raw !== "object" || Array.isArray(raw) || !raw.stages || typeof raw.stages !== "object" || Array.isArray(raw.stages)) return 0;
    const old = {}; let n = 0;
    for (const id of S60_IDS) { const r = raw.stages[id]; if (r && typeof r === "object" && !Array.isArray(r) && Number.isFinite(r.best) && r.best >= 1 && (Number.isInteger(r.rev) ? r.rev : 1) !== STAGE_REV.get(id)) { old[id] = r; n++; } }
    if (!n) return 0;
    let a = null; try { a = JSON.parse(Store.getItem(S60_ARCH_KEY)); } catch (e) {}
    if (!a || typeof a !== "object" || Array.isArray(a) || !a.stages || typeof a.stages !== "object" || Array.isArray(a.stages)) a = { v: 1, at: Date.now(), stages: {} };
    for (const id in old) { const p = a.stages[id], q = old[id];
      if (!p || !Number.isFinite(p.best) || q.best < p.best || (q.best === p.best && (q.bestScore || 0) > (p.bestScore || 0))) { a.stages[id] = Object.assign({}, q); if (p && p.hio === true) a.stages[id].hio = true; }
      else if (q.hio === true) p.hio = true; }
    if (Array.isArray(raw.pk)) { const pk = [...new Set((Array.isArray(a.pk) ? a.pk : []).concat(raw.pk.filter(id => S60_IDS.includes(id))))]; if (pk.length) a.pk = pk; }
    Store.setItem(S60_ARCH_KEY, JSON.stringify(a));
    try { if (Store.getItem(S60_NOTE_KEY) !== "1") Store.setItem(S60_NOTE_KEY, "0"); } catch (e) {}
    S60.n += n; return n;
  } catch (e) { return 0; }
}
function s60GhostArchive(db) {
  try {
    const old = {}; let n = 0;
    for (const id of S60_IDS) { const r = db.s[id]; if (r && r.r !== STAGE_REV.get(id)) { old[id] = r; n++; } }
    if (!n) return 0;
    let a = null; try { a = JSON.parse(Store.getItem(S60_GH_ARCH_KEY)); } catch (e) {}
    if (!a || typeof a !== "object" || Array.isArray(a) || !a.s || typeof a.s !== "object" || Array.isArray(a.s)) a = { v: 1, s: {} };
    for (const id in old) if (!a.s[id] || old[id].n < a.s[id].n) a.s[id] = old[id];
    Store.setItem(S60_GH_ARCH_KEY, JSON.stringify(a));
    for (const id in old) delete db.s[id];
    Store.setItem(GHOST_KEY, JSON.stringify(db));
    S60.gh += n; return n;
  } catch (e) { return 0; }
}
function loadSave() {
  let raw = null; try { raw = JSON.parse(Store.getItem(SAVE_KEY)); } catch (e) {}
  s60Archive(raw);   // 第3.78版：normSave が 作りなおした面の前の記録を消す前に写す
""", 'loadSave')
once('  s40bGhostArchive(db);   // 第3.77版：作りなおした面の前のゴースト（第3.76版の控えより先に見る）\n', '  s60GhostArchive(db);   // 第3.78版：作りなおした面の前のゴースト（前の版の控えより先に見る）\n  s40bGhostArchive(db);   // 第3.77版：作りなおした面の前のゴースト（第3.76版の控えより先に見る）\n', 'ghLoad')
once('"ichinyan-bowl-ghost-arch376", "ichinyan-bowl-ghost-arch377"];', '"ichinyan-bowl-ghost-arch376", "ichinyan-bowl-ghost-arch377", "ichinyan-bowl-ghost-arch378"];', 'XF_SKIP')
# お知らせ：s40NoteMaybe を入れかえる（第3.76・3.77・3.78版・1〜20面のどれがまだでも 1つにまとめて1回）。41〜60面の記録が無い端末では 第3.77版と同じ文
a = s.index('function s40NoteMaybe() {'); b = s.index('\n}\n', a) + 3
s = s[:a] + r"""function s40NoteMaybe() {
  let v = null, w = null, x = null; try { v = Store.getItem(S40_NOTE_KEY); w = Store.getItem(S40B_NOTE_KEY); x = Store.getItem(S60_NOTE_KEY); } catch (e) {}
  if ((v !== "0" && w !== "0" && x !== "0") || G.screen !== "home" || SPOT.on || !$("lbPop").hidden || !$("s20Pop").hidden || devOpen()) return false;
  let both = false; try { both = Store.getItem(S20_NOTE_KEY) === "0"; } catch (e) {}
  try { if (v === "0") Store.setItem(S40_NOTE_KEY, "1"); if (w === "0") Store.setItem(S40B_NOTE_KEY, "1"); if (x === "0") Store.setItem(S60_NOTE_KEY, "1"); if (both) Store.setItem(S20_NOTE_KEY, "1"); } catch (e) {}
  const ps = $("s20Pop").querySelectorAll("p"), mid = v === "0" || w === "0";
  const t = x === "0" ? (both ? S60_TX.t3 : mid ? S60_TX.t2 : S60_TX.t) : both ? S40B_TX.t2 : S40B_TX.t, p = x === "0" ? (both ? S60_TX.p3 : mid ? S60_TX.p2 : S60_TX.p) : both ? S40B_TX.p2 : S40B_TX.p;
  $("s20Title").textContent = t; if (ps[0]) ps[0].textContent = p; if (ps[1]) ps[1].textContent = S40_TX.s;
  $("s20Pop").hidden = false; loopWake();
  try { $("s20Go").focus({ preventScroll: true }); } catch (e) {}
  return true;
}
// 第3.78版：お知らせの文字（41〜60面が新しくなった。前の版のお知らせがまだなら まとめる）
const S60_TX = """ + J(DATA['tx']) + r""";
clrSafe("s60-nb", () => { if (S60.n) { const q = nbLoad(); for (const id of S60_IDS) if (save.stages[id]) q.rec[id] = nbRecSig(save.stages[id]); nbSave(); } });
Object.assign(window.__game, { S60, S60_IDS, S60_ARCH_KEY, S60_GH_ARCH_KEY, S60_NOTE_KEY, s60Archive, s60GhostArchive });   // 第3.78版（テスト用の窓口）
""" + s[b:]
# ================= 7. みんなの最高得点：版のない古い点を使わない面に、作りなおした 1〜10・20・30・60面を足す =================
once('const TS_REV_NEED = new Set([11, 12,', 'const TS_REV_NEED = new Set([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20, 30, 60, 11, 12,', 'TS_REV_NEED')
OUT.write_text(s, encoding='utf-8')
print('ok', OUT, len(s))
