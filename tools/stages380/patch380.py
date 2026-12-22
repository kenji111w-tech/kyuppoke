"""第3.80版：81〜100面の作りなおし（Fable が「打ちを先に決めて その線の上に敵と仕掛けを置く」やり方で設計し、本物の物理で確かめた。データは stages380.json）。
  ・作りなおした面（rev 14）：stages380.json の stages（81〜100面の20面。あれば 残りの直しの面も）。ボス（b09・b10）は変えない。
    面の番号・id（並びは n081 n086 n084 n082 n087 n083 n088 n085 n089 n090 n091 n092 n093 n096 n095 n094 n097 n099 n098 n100 のまま）・パー 2 は同じ。89面は needAbil stone のまま
  ・STAGES の形・名前・HIO_ROUTES・★3 の課題（STAGE_CH）を入れかえる（81〜100面に 名札の一言は無い＝仕掛けが初めて出る面が無い）
  ・記録：第3.75〜3.79版と同じ。rev が変わるので、作りなおした面のベスト・★・HIO・ルートの印・得点は「クリア済み（次の面は開いたまま）」だけ残して新しく始まる。
    消える前に、前の記録を ichinyan-bowl-arch-s100-v380 に、前のゴーストを ichinyan-bowl-ghost-arch380 に写して残す（消さない）。
    お知らせはホームで1回だけ（ichinyan-bowl-s100-note）。前の版のお知らせがまだの端末では 1つにまとめる。コイン・きせかえ・開いた面・カレンダーはさわらない
    第3.79版の控えの関数（s80Archive）は「もう rev 13 の記録」を写さない
  ・みんなの最高得点（TS_REV_NEED）：81〜100面を ぜんぶ入れる（作りなおす前の面の点を使わない）
  ・引き継ぎコード：新しいキーは ichinyan-bowl-* に入る。ゴーストの控えは端末の中だけ（XF_SKIP）
物理・判定・点・ほかの遊びは変えない。
使い方: python3 patch380.py   （ichinyan-bowl.v379.html ＋ stages380.json → ichinyan-bowl.v380.html）"""
import sys, pathlib, json, re
HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / 'ichinyan-bowl.v379.html'
OUT = HERE / 'ichinyan-bowl.v380.html'
DATA = json.loads((HERE / 'stages380.json').read_text(encoding='utf-8'))
ST = DATA['stages']
s = SRC.read_text(encoding='utf-8')
J = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':'))


def once(old, new, what):
    global s
    n = s.count(old)
    if n != 1:
        sys.exit('%s: %d' % (what, n))
    s = s.replace(old, new)


# ================= 1. STAGES（作りなおした面だけ。並びは変えない） =================
ORDER0 = re.findall(r'\n  \{ id: "(n\d+)", name:', s)
for d in ST:
    i0 = s.index('  { id: "%s", name:' % d['id']); i1 = min(s.index('\n  { id: "', i0 + 10), s.index('\n];', i0)) + 1   # 100面は STAGES の最後（次は「];」）
    head = '  { id: "%s", name: "%s", par: %d, rev: %d, hio: [%s, %s], minRegion: %d' % (d['id'], d['name'], d['par'], d['rev'], d['hio'][0], d['hio'][1], d['minRegion'])
    if d.get('newGimmick'): head += ', newGimmick: "%s"' % d['newGimmick']
    if d.get('needAbil'): head += ', needAbil: "%s"' % d['needAbil']
    t = head + ', map: [\n' + ''.join('    "%s",\n' % r for r in d['map']) + '  ]'
    if d.get('h'): t += ', h: [\n' + ''.join('    "%s",\n' % r for r in d['h']) + '  ]'
    s = s[:i0] + t + ' },   // 第3.80版：作りなおした（kyuppoke-src/patch380.py・stages380.json）\n' + s[i1:]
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

# ================= 4. 名札の一言（ある面だけ。61〜80面には無い） =================
for d in ST:
    if d.get('intro'):
        s, n = re.subn(r'\n  %s: "[^"]*",' % d['id'], '\n  %s: "%s",' % (d['id'], d['intro']), s)
        if n != 1: sys.exit('INTRO_GIM %s: %d' % (d['id'], n))

# ================= 5. 英語 =================
once('const EN = {\n', 'const EN = {\n  // 第3.80版：作りなおした面の新しい名前・お知らせ\n  ' + ', '.join('%s: %s' % (json.dumps(k, ensure_ascii=False), json.dumps(v, ensure_ascii=False)) for k, v in DATA['en'].items()) + ',\n', 'EN')

# ================= 6. 記録（前の記録を写して残す）・お知らせ =================
# 第3.79版の控え：もう rev 13（第3.79版の面）の記録は そちらには写さない
once('for (const id of S80_IDS) { const r = raw.stages[id]; if (r && typeof r === "object" && !Array.isArray(r) && Number.isFinite(r.best) && r.best >= 1 && (Number.isInteger(r.rev) ? r.rev : 1) !== STAGE_REV.get(id)) { old[id] = r; n++; }',
     'for (const id of S80_IDS) { const r = raw.stages[id]; if (r && typeof r === "object" && !Array.isArray(r) && Number.isFinite(r.best) && r.best >= 1 && (Number.isInteger(r.rev) ? r.rev : 1) !== STAGE_REV.get(id) && !(r.rev >= 13)) { old[id] = r; n++; }', 'S80 rec')
once('for (const id of S80_IDS) { const r = db.s[id]; if (r && r.r !== STAGE_REV.get(id)) { old[id] = r; n++; }', 'for (const id of S80_IDS) { const r = db.s[id]; if (r && r.r !== STAGE_REV.get(id) && !(r.r >= 13)) { old[id] = r; n++; }', 'S80 ghost')
IDS = J([d['id'] for d in ST])
once('function loadSave() {\n  let raw = null; try { raw = JSON.parse(Store.getItem(SAVE_KEY)); } catch (e) {}\n',
     r"""// ---------- 第3.80版：81〜100面の作りなおし。第3.79版と同じ形で、前の記録を消える前に写して残す ----------
const S100_IDS = """ + IDS + r""", S100_ARCH_KEY = "ichinyan-bowl-arch-s100-v380", S100_GH_ARCH_KEY = "ichinyan-bowl-ghost-arch380", S100_NOTE_KEY = "ichinyan-bowl-s100-note";
const S100 = { n: 0, gh: 0 };
function s100Archive(raw) {
  try {
    if (!raw || typeof raw !== "object" || Array.isArray(raw) || !raw.stages || typeof raw.stages !== "object" || Array.isArray(raw.stages)) return 0;
    const old = {}; let n = 0;
    for (const id of S100_IDS) { const r = raw.stages[id]; if (r && typeof r === "object" && !Array.isArray(r) && Number.isFinite(r.best) && r.best >= 1 && (Number.isInteger(r.rev) ? r.rev : 1) !== STAGE_REV.get(id)) { old[id] = r; n++; } }
    if (!n) return 0;
    let a = null; try { a = JSON.parse(Store.getItem(S100_ARCH_KEY)); } catch (e) {}
    if (!a || typeof a !== "object" || Array.isArray(a) || !a.stages || typeof a.stages !== "object" || Array.isArray(a.stages)) a = { v: 1, at: Date.now(), stages: {} };
    for (const id in old) { const p = a.stages[id], q = old[id];
      if (!p || !Number.isFinite(p.best) || q.best < p.best || (q.best === p.best && (q.bestScore || 0) > (p.bestScore || 0))) { a.stages[id] = Object.assign({}, q); if (p && p.hio === true) a.stages[id].hio = true; }
      else if (q.hio === true) p.hio = true; }
    if (Array.isArray(raw.pk)) { const pk = [...new Set((Array.isArray(a.pk) ? a.pk : []).concat(raw.pk.filter(id => S100_IDS.includes(id))))]; if (pk.length) a.pk = pk; }
    Store.setItem(S100_ARCH_KEY, JSON.stringify(a));
    try { if (Store.getItem(S100_NOTE_KEY) !== "1") Store.setItem(S100_NOTE_KEY, "0"); } catch (e) {}
    S100.n += n; return n;
  } catch (e) { return 0; }
}
function s100GhostArchive(db) {
  try {
    const old = {}; let n = 0;
    for (const id of S100_IDS) { const r = db.s[id]; if (r && r.r !== STAGE_REV.get(id)) { old[id] = r; n++; } }
    if (!n) return 0;
    let a = null; try { a = JSON.parse(Store.getItem(S100_GH_ARCH_KEY)); } catch (e) {}
    if (!a || typeof a !== "object" || Array.isArray(a) || !a.s || typeof a.s !== "object" || Array.isArray(a.s)) a = { v: 1, s: {} };
    for (const id in old) if (!a.s[id] || old[id].n < a.s[id].n) a.s[id] = old[id];
    Store.setItem(S100_GH_ARCH_KEY, JSON.stringify(a));
    for (const id in old) delete db.s[id];
    Store.setItem(GHOST_KEY, JSON.stringify(db));
    S100.gh += n; return n;
  } catch (e) { return 0; }
}
function loadSave() {
  let raw = null; try { raw = JSON.parse(Store.getItem(SAVE_KEY)); } catch (e) {}
  s100Archive(raw);   // 第3.80版：normSave が 作りなおした面の前の記録を消す前に写す
""", 'loadSave')
once('  s80GhostArchive(db);   // 第3.79版：作りなおした面の前のゴースト（前の版の控えより先に見る）\n', '  s100GhostArchive(db);   // 第3.80版：作りなおした面の前のゴースト（前の版の控えより先に見る）\n  s80GhostArchive(db);   // 第3.79版：作りなおした面の前のゴースト（前の版の控えより先に見る）\n', 'ghLoad')
once('"ichinyan-bowl-ghost-arch378", "ichinyan-bowl-ghost-arch379"];', '"ichinyan-bowl-ghost-arch378", "ichinyan-bowl-ghost-arch379", "ichinyan-bowl-ghost-arch380"];', 'XF_SKIP')
# お知らせ：s40NoteMaybe を入れかえる（第3.76〜3.80版・1〜20面のどれがまだでも 1つにまとめて1回）。81〜100面の記録が無い端末では 第3.79版と同じ文
a = s.index('function s40NoteMaybe() {'); b = s.index('\n}\n', a) + 3
s = s[:a] + r"""function s40NoteMaybe() {
  let v = null, w = null, x = null, y = null, z = null; try { v = Store.getItem(S40_NOTE_KEY); w = Store.getItem(S40B_NOTE_KEY); x = Store.getItem(S60_NOTE_KEY); y = Store.getItem(S80_NOTE_KEY); z = Store.getItem(S100_NOTE_KEY); } catch (e) {}
  if ((v !== "0" && w !== "0" && x !== "0" && y !== "0" && z !== "0") || G.screen !== "home" || SPOT.on || !$("lbPop").hidden || !$("s20Pop").hidden || devOpen()) return false;
  let both = false; try { both = Store.getItem(S20_NOTE_KEY) === "0"; } catch (e) {}
  try { if (v === "0") Store.setItem(S40_NOTE_KEY, "1"); if (w === "0") Store.setItem(S40B_NOTE_KEY, "1"); if (x === "0") Store.setItem(S60_NOTE_KEY, "1"); if (y === "0") Store.setItem(S80_NOTE_KEY, "1"); if (z === "0") Store.setItem(S100_NOTE_KEY, "1"); if (both) Store.setItem(S20_NOTE_KEY, "1"); } catch (e) {}
  const ps = $("s20Pop").querySelectorAll("p"), mid = v === "0" || w === "0";
  const k = both ? 3 : mid ? 2 : x === "0" ? 1 : 0;   // どこから新しくなったか（3＝1面から・2＝21面から・1＝41面から・0＝いちばん新しい束だけ）
  const k5 = both ? 4 : mid ? 3 : x === "0" ? 2 : y === "0" ? 1 : 0;   // 第3.80版：4＝1面から・3＝21面から・2＝41面から・1＝61面から・0＝81〜100面だけ
  const t = z === "0" ? S100_TX.t[k5] : y === "0" ? S80_TX.t[k] : x === "0" ? (both ? S60_TX.t3 : mid ? S60_TX.t2 : S60_TX.t) : both ? S40B_TX.t2 : S40B_TX.t, p = z === "0" ? S100_TX.p[k5] : y === "0" ? S80_TX.p[k] : x === "0" ? (both ? S60_TX.p3 : mid ? S60_TX.p2 : S60_TX.p) : both ? S40B_TX.p2 : S40B_TX.p;
  $("s20Title").textContent = t; if (ps[0]) ps[0].textContent = p; if (ps[1]) ps[1].textContent = S40_TX.s;
  $("s20Pop").hidden = false; loopWake();
  try { $("s20Go").focus({ preventScroll: true }); } catch (e) {}
  return true;
}
// 第3.80版：お知らせの文字（81〜100面が新しくなった。前の版のお知らせがまだなら まとめる）
const S100_TX = """ + J(DATA['tx']) + r""";
clrSafe("s100-nb", () => { if (S100.n) { const q = nbLoad(); for (const id of S100_IDS) if (save.stages[id]) q.rec[id] = nbRecSig(save.stages[id]); nbSave(); } });
Object.assign(window.__game, { S100, S100_IDS, S100_ARCH_KEY, S100_GH_ARCH_KEY, S100_NOTE_KEY, s100Archive, s100GhostArchive });   // 第3.80版（テスト用の窓口）
""" + s[b:]

# ================= 7. みんなの最高得点：81〜100面は 版のない古い点を使わない =================
once('96, 97, 98, 99].map(n => STAGES[n - 1] && STAGES[n - 1].id)', '96, 97, 98, 99, 90, 100].map(n => STAGES[n - 1] && STAGES[n - 1].id)', 'TS_REV_NEED')
OUT.write_text(s, encoding='utf-8')
print('ok', OUT, len(s))
