"""第3.77版：21〜40面の作りなおし（その2）と 7・19・20面の直し（Fable が「打ちを先に決めて その線の上に敵と仕掛けを置く」やり方で設計し、本物の物理で確かめた。データは stages377.json）。
  ・作りなおした面（rev 11）：stages377.json の stages。21〜40面のうち第3.76版でまだだった面（22・24〜27・33・35〜37・39・40）と、
    オーナーの「コンベアに乗ってゴールまで、が多い」への直しで 23・38面（コンベアは カップまで運ばない。流れを横切る・さからう使い方に）。
    1〜20面は 19面（ホールインワンがほぼ自動だった）・11面と17面（入れすぎだった：通路・部屋を広く）・7面と20面（少し広く）。
    21・28〜32・34面（第3.76版・rev 10）とボス（b03・b04）は変えない。面の番号・id・仕掛けが初めて出る順・パー 2・おやつの面（25〜27）の決まりは同じ
  ・STAGES の形・名前・HIO_ROUTES・★3 の課題（STAGE_CH）・名札の一言（INTRO_GIM：19・23面）を入れかえる
  ・記録：第3.75・3.76版と同じ。rev が変わるので、作りなおした面のベスト・★・HIO・ルートの印・得点は「クリア済み（次の面は開いたまま）」だけ残して新しく始まる。
    消える前に、前の記録を ichinyan-bowl-arch-s40-v377 に、前のゴーストを ichinyan-bowl-ghost-arch377 に写して残す（消さない）。
    お知らせはホームで1回だけ（ichinyan-bowl-s40b-note）。第3.76版・1〜20面のお知らせがまだの端末では 1つにまとめる。コイン・きせかえ・開いた面・カレンダーはさわらない
  ・引き継ぎコード：新しいキーは ichinyan-bowl-* に入る。ゴーストの控えは端末の中だけ（XF_SKIP）
物理・判定・点・ほかの遊びは変えない。
使い方: python3 patch377.py   （ichinyan-bowl.v376.html ＋ stages377.json → ichinyan-bowl.v377.html）"""
import sys, pathlib, json, re
HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / 'ichinyan-bowl.v376.html'
OUT = HERE / 'ichinyan-bowl.v377.html'
DATA = json.loads((HERE / 'stages377.json').read_text(encoding='utf-8'))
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
    i0 = s.index('  { id: "%s", name:' % d['id']); i1 = s.index('\n  { id: "', i0 + 10) + 1
    head = '  { id: "%s", name: "%s", par: %d, rev: %d, hio: [%s, %s], minRegion: %d' % (d['id'], d['name'], d['par'], d['rev'], d['hio'][0], d['hio'][1], d['minRegion'])
    if d.get('newGimmick'): head += ', newGimmick: "%s"' % d['newGimmick']
    if d.get('needAbil'): head += ', needAbil: "%s"' % d['needAbil']
    t = head + ', map: [\n' + ''.join('    "%s",\n' % r for r in d['map']) + '  ]'
    if d.get('h'): t += ', h: [\n' + ''.join('    "%s",\n' % r for r in d['h']) + '  ]'
    s = s[:i0] + t + ' },   // 第3.77版：作りなおした（kyuppoke-src/patch377.py・stages377.json）\n' + s[i1:]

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
once('const EN = {\n', 'const EN = {\n  // 第3.77版：作りなおした面の新しい名前・一言・お知らせ\n  ' + ', '.join('%s: %s' % (json.dumps(k, ensure_ascii=False), json.dumps(v, ensure_ascii=False)) for k, v in DATA['en'].items()) + ',\n', 'EN')

# ================= 6. 記録（前の記録を写して残す）・お知らせ =================
# 第3.75・3.76版の控え：もう rev 10（第3.75・3.76版の面）の記録は そちらには写さない（第3.77版で また作りなおした 7・19・20・23・38面は 第3.77版の控えだけに入る。1〜20面のお知らせも出しなおさない）
for ids in ('S20_IDS', 'S40_IDS'):
    once('for (const id of %s) { const r = raw.stages[id]; if (r && typeof r === "object" && !Array.isArray(r) && Number.isFinite(r.best) && r.best >= 1 && (Number.isInteger(r.rev) ? r.rev : 1) !== STAGE_REV.get(id)) { old[id] = r; n++; }' % ids,
         'for (const id of %s) { const r = raw.stages[id]; if (r && typeof r === "object" && !Array.isArray(r) && Number.isFinite(r.best) && r.best >= 1 && (Number.isInteger(r.rev) ? r.rev : 1) !== STAGE_REV.get(id) && !(r.rev >= 10)) { old[id] = r; n++; }' % ids, ids + ' rec')
    once('for (const id of %s) { const r = db.s[id]; if (r && r.r !== STAGE_REV.get(id)) { old[id] = r; n++; }' % ids, 'for (const id of %s) { const r = db.s[id]; if (r && r.r !== STAGE_REV.get(id) && !(r.r >= 10)) { old[id] = r; n++; }' % ids, ids + ' ghost')
IDS = J([d['id'] for d in ST])
once('function loadSave() {\n  let raw = null; try { raw = JSON.parse(Store.getItem(SAVE_KEY)); } catch (e) {}\n',
     r"""// ---------- 第3.77版：21〜40面の作りなおし（その2）と 7・19・20面の直し。第3.76版と同じ形で、前の記録を消える前に写して残す ----------
const S40B_IDS = """ + IDS + r""", S40B_ARCH_KEY = "ichinyan-bowl-arch-s40-v377", S40B_GH_ARCH_KEY = "ichinyan-bowl-ghost-arch377", S40B_NOTE_KEY = "ichinyan-bowl-s40b-note";
const S40B = { n: 0, gh: 0 };
function s40bArchive(raw) {
  try {
    if (!raw || typeof raw !== "object" || Array.isArray(raw) || !raw.stages || typeof raw.stages !== "object" || Array.isArray(raw.stages)) return 0;
    const old = {}; let n = 0;
    for (const id of S40B_IDS) { const r = raw.stages[id]; if (r && typeof r === "object" && !Array.isArray(r) && Number.isFinite(r.best) && r.best >= 1 && (Number.isInteger(r.rev) ? r.rev : 1) !== STAGE_REV.get(id)) { old[id] = r; n++; } }
    if (!n) return 0;
    let a = null; try { a = JSON.parse(Store.getItem(S40B_ARCH_KEY)); } catch (e) {}
    if (!a || typeof a !== "object" || Array.isArray(a) || !a.stages || typeof a.stages !== "object" || Array.isArray(a.stages)) a = { v: 1, at: Date.now(), stages: {} };
    for (const id in old) { const p = a.stages[id], q = old[id];
      if (!p || !Number.isFinite(p.best) || q.best < p.best || (q.best === p.best && (q.bestScore || 0) > (p.bestScore || 0))) { a.stages[id] = Object.assign({}, q); if (p && p.hio === true) a.stages[id].hio = true; }
      else if (q.hio === true) p.hio = true; }
    if (Array.isArray(raw.pk)) { const pk = [...new Set((Array.isArray(a.pk) ? a.pk : []).concat(raw.pk.filter(id => S40B_IDS.includes(id))))]; if (pk.length) a.pk = pk; }
    Store.setItem(S40B_ARCH_KEY, JSON.stringify(a));
    try { if (Store.getItem(S40B_NOTE_KEY) !== "1") Store.setItem(S40B_NOTE_KEY, "0"); } catch (e) {}
    S40B.n += n; return n;
  } catch (e) { return 0; }
}
function s40bGhostArchive(db) {
  try {
    const old = {}; let n = 0;
    for (const id of S40B_IDS) { const r = db.s[id]; if (r && r.r !== STAGE_REV.get(id)) { old[id] = r; n++; } }
    if (!n) return 0;
    let a = null; try { a = JSON.parse(Store.getItem(S40B_GH_ARCH_KEY)); } catch (e) {}
    if (!a || typeof a !== "object" || Array.isArray(a) || !a.s || typeof a.s !== "object" || Array.isArray(a.s)) a = { v: 1, s: {} };
    for (const id in old) if (!a.s[id] || old[id].n < a.s[id].n) a.s[id] = old[id];
    Store.setItem(S40B_GH_ARCH_KEY, JSON.stringify(a));
    for (const id in old) delete db.s[id];
    Store.setItem(GHOST_KEY, JSON.stringify(db));
    S40B.gh += n; return n;
  } catch (e) { return 0; }
}
function loadSave() {
  let raw = null; try { raw = JSON.parse(Store.getItem(SAVE_KEY)); } catch (e) {}
  s40bArchive(raw);   // 第3.77版：normSave が 作りなおした面の前の記録を消す前に写す
""", 'loadSave')
once('  s40GhostArchive(db);   // 第3.76版：作りなおした 21〜40面の前のゴーストも\n', '  s40bGhostArchive(db);   // 第3.77版：作りなおした面の前のゴースト（第3.76版の控えより先に見る）\n  s40GhostArchive(db);   // 第3.76版：作りなおした 21〜40面の前のゴーストも\n', 'ghLoad')
once('"ichinyan-bowl-ghost-arch376"];', '"ichinyan-bowl-ghost-arch376", "ichinyan-bowl-ghost-arch377"];', 'XF_SKIP')
# お知らせ：第3.76版の s40NoteMaybe を入れかえる（第3.76版・第3.77版・1〜20面のどれがまだでも 1つにまとめて1回）
a = s.index('function s40NoteMaybe() {'); b = s.index('\n}\n', a) + 3
s = s[:a] + r"""function s40NoteMaybe() {
  let v = null, w = null; try { v = Store.getItem(S40_NOTE_KEY); w = Store.getItem(S40B_NOTE_KEY); } catch (e) {}
  if ((v !== "0" && w !== "0") || G.screen !== "home" || SPOT.on || !$("lbPop").hidden || !$("s20Pop").hidden || devOpen()) return false;
  let both = false; try { both = Store.getItem(S20_NOTE_KEY) === "0"; } catch (e) {}
  try { if (v === "0") Store.setItem(S40_NOTE_KEY, "1"); if (w === "0") Store.setItem(S40B_NOTE_KEY, "1"); if (both) Store.setItem(S20_NOTE_KEY, "1"); } catch (e) {}
  const ps = $("s20Pop").querySelectorAll("p");
  $("s20Title").textContent = both ? S40B_TX.t2 : S40B_TX.t; if (ps[0]) ps[0].textContent = both ? S40B_TX.p2 : S40B_TX.p; if (ps[1]) ps[1].textContent = S40_TX.s;
  $("s20Pop").hidden = false; loopWake();
  try { $("s20Go").focus({ preventScroll: true }); } catch (e) {}
  return true;
}
// 第3.77版：お知らせの文字（21〜40面がぜんぶ新しくなった）
const S40B_TX = { t: "21〜40面が新しくなりました", t2: "1〜40面が新しくなりました", p: "ステージ 21〜40 を作りなおしました（7・11・17・19・20面も少し直しました）。進み・コイン・きせかえは そのままです", p2: "ステージ 1〜40 を作りなおしました。進み・コイン・きせかえは そのままです" };
clrSafe("s40b-nb", () => { if (S40B.n) { const q = nbLoad(); for (const id of S40B_IDS) if (save.stages[id]) q.rec[id] = nbRecSig(save.stages[id]); nbSave(); } });
Object.assign(window.__game, { S40B, S40B_IDS, S40B_ARCH_KEY, S40B_GH_ARCH_KEY, S40B_NOTE_KEY, s40bArchive, s40bGhostArchive });   // 第3.77版（テスト用の窓口）
""" + s[b:]
OUT.write_text(s, encoding='utf-8')
print('ok', OUT, len(s))
