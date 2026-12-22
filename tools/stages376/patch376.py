"""第3.76版：21〜40面の作りなおし（その1。オーナーの「一本道が多い」への直し。Fable が面を設計し、本物の物理で確かめた。データは stages376.json）。
  ・作りなおした面は 12面：21・23・28〜32・34・38（広い台・道が2つ以上・ホールインワンの窓は指でねらえる幅）。rev はどれも 10。
    22・24〜27・33・35〜37・39・40面とボス（b03・b04）は この版では変えない（おやつの面 25〜27 と、確かめの済んでいない案は次に回す）。面の番号・id・仕掛けが初めて出る順・パー 2 は同じ
  ・STAGES の形・名前・HIO_ROUTES・★3 の課題（STAGE_CH）・名札の一言（INTRO_GIM）を入れかえる
  ・記録：第3.75版と同じ。rev が変わるので、作りなおした面のベスト・★・HIO・ルートの印・得点は「クリア済み（次の面は開いたまま）」だけ残して新しく始まる。
    消える前に、前の記録を ichinyan-bowl-arch-s40-v376 に、前のゴーストを ichinyan-bowl-ghost-arch376 に写して残す（消さない）。
    写した端末では、ホームで1回だけお知らせ（ichinyan-bowl-s40-note。1〜20面のお知らせがまだの端末では 1つにまとめる）。コイン・きせかえ・開いた面・カレンダーはさわらない
  ・引き継ぎコード：新しいキーは ichinyan-bowl-* に入る。ゴーストの控えは端末の中だけ（XF_SKIP）
物理・判定・点・ほかの遊びは変えない。
使い方: python3 patch376.py   （ichinyan-bowl.v375.html ＋ stages376.json → ichinyan-bowl.v376.html）"""
import sys, pathlib, json, re
HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / 'ichinyan-bowl.v375.html'
OUT = HERE / 'ichinyan-bowl.v376.html'
DATA = json.loads((HERE / 'stages376.json').read_text(encoding='utf-8'))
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
    t = head + ', map: [\n' + ''.join('    "%s",\n' % r for r in d['map']) + '  ]'
    if d.get('h'): t += ', h: [\n' + ''.join('    "%s",\n' % r for r in d['h']) + '  ]'
    s = s[:i0] + t + ' },   // 第3.76版：作りなおした（kyuppoke-src/patch376.py・stages376.json）\n' + s[i1:]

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

# ================= 4. 名札の一言 =================
a = s.index('const INTRO_GIM = {\n'); b = s.index('\n};', a)
blk = s[a:b]
for d in ST:
    blk, n = re.subn(r'\n  %s: "[^"]*",' % d['id'], '', blk)
once(s[a:b], blk, 'INTRO_GIM')
once('  n041: "キックパネルは矢印の向きへ送り出す",', ''.join('  %s: "%s",\n' % (d['id'], d['intro']) for d in ST if d.get('intro')) + '  n041: "キックパネルは矢印の向きへ送り出す",', 'INTRO_GIM n041')

# ================= 5. 英語 =================
once('const EN = {\n', 'const EN = {\n  // 第3.76版：21〜40面の新しい名前・一言・お知らせ\n  ' + ', '.join('%s: %s' % (json.dumps(k, ensure_ascii=False), json.dumps(v, ensure_ascii=False)) for k, v in DATA['en'].items()) + ',\n', 'EN')

# ================= 6. 記録（前の記録を写して残す）・お知らせ =================
IDS = J([d['id'] for d in ST])
once('function loadSave() {\n  let raw = null; try { raw = JSON.parse(Store.getItem(SAVE_KEY)); } catch (e) {}\n',
     r'''// ---------- 第3.76版：21〜40面の作りなおし（9面）。第3.75版の 1〜20面と同じ形で、前の記録を消える前に写して残す ----------
const S40_IDS = ''' + IDS + r''', S40_ARCH_KEY = "ichinyan-bowl-arch-s40-v376", S40_GH_ARCH_KEY = "ichinyan-bowl-ghost-arch376", S40_NOTE_KEY = "ichinyan-bowl-s40-note";
const S40 = { n: 0, gh: 0 };
function s40Archive(raw) {
  try {
    if (!raw || typeof raw !== "object" || Array.isArray(raw) || !raw.stages || typeof raw.stages !== "object" || Array.isArray(raw.stages)) return 0;
    const old = {}; let n = 0;
    for (const id of S40_IDS) { const r = raw.stages[id]; if (r && typeof r === "object" && !Array.isArray(r) && Number.isFinite(r.best) && r.best >= 1 && (Number.isInteger(r.rev) ? r.rev : 1) !== STAGE_REV.get(id)) { old[id] = r; n++; } }
    if (!n) return 0;
    let a = null; try { a = JSON.parse(Store.getItem(S40_ARCH_KEY)); } catch (e) {}
    if (!a || typeof a !== "object" || Array.isArray(a) || !a.stages || typeof a.stages !== "object" || Array.isArray(a.stages)) a = { v: 1, at: Date.now(), stages: {} };
    for (const id in old) { const p = a.stages[id], q = old[id];
      if (!p || !Number.isFinite(p.best) || q.best < p.best || (q.best === p.best && (q.bestScore || 0) > (p.bestScore || 0))) { a.stages[id] = Object.assign({}, q); if (p && p.hio === true) a.stages[id].hio = true; }
      else if (q.hio === true) p.hio = true; }
    if (Array.isArray(raw.pk)) { const pk = [...new Set((Array.isArray(a.pk) ? a.pk : []).concat(raw.pk.filter(id => S40_IDS.includes(id))))]; if (pk.length) a.pk = pk; }
    Store.setItem(S40_ARCH_KEY, JSON.stringify(a));
    try { if (Store.getItem(S40_NOTE_KEY) !== "1") Store.setItem(S40_NOTE_KEY, "0"); } catch (e) {}
    S40.n += n; return n;
  } catch (e) { return 0; }
}
function s40GhostArchive(db) {
  try {
    const old = {}; let n = 0;
    for (const id of S40_IDS) { const r = db.s[id]; if (r && r.r !== STAGE_REV.get(id)) { old[id] = r; n++; } }
    if (!n) return 0;
    let a = null; try { a = JSON.parse(Store.getItem(S40_GH_ARCH_KEY)); } catch (e) {}
    if (!a || typeof a !== "object" || Array.isArray(a) || !a.s || typeof a.s !== "object" || Array.isArray(a.s)) a = { v: 1, s: {} };
    for (const id in old) if (!a.s[id] || old[id].n < a.s[id].n) a.s[id] = old[id];
    Store.setItem(S40_GH_ARCH_KEY, JSON.stringify(a));
    for (const id in old) delete db.s[id];
    Store.setItem(GHOST_KEY, JSON.stringify(db));
    S40.gh += n; return n;
  } catch (e) { return 0; }
}
function loadSave() {
  let raw = null; try { raw = JSON.parse(Store.getItem(SAVE_KEY)); } catch (e) {}
  s40Archive(raw);   // 第3.76版：normSave が 作りなおした 21〜40面の前の記録を消す前に写す
''', 'loadSave')
once('  s20GhostArchive(db);   // 第3.75版：1〜20面の前のゴーストを写して残す\n', '  s20GhostArchive(db);   // 第3.75版：1〜20面の前のゴーストを写して残す\n  s40GhostArchive(db);   // 第3.76版：作りなおした 21〜40面の前のゴーストも\n', 'ghLoad')
once('const XF_SKIP = ["ichinyan-bowl-ghost", "ichinyan-bowl-ghost-arch375"];', 'const XF_SKIP = ["ichinyan-bowl-ghost", "ichinyan-bowl-ghost-arch375", "ichinyan-bowl-ghost-arch376"];', 'XF_SKIP')
once('  if (!s20NoteMaybe()) lbMaybe();', '  if (!s40NoteMaybe() && !s20NoteMaybe()) lbMaybe();   // 第3.76版：21〜40面のお知らせ（1回だけ）が先\n  //', 'goHome')
once('Object.assign(window.__game, { S20, S20_IDS,', r'''// ---------- 第3.76版：21〜40面の作りなおしのお知らせ（前の記録を写した端末で、ホームに1回だけ。札は 1〜20面のお知らせと同じもの・文字だけ入れかえる） ----------
// 1〜20面のお知らせもまだの端末（第3.74版までから来た）では、1つにまとめて出す（両方に「出した」の印）
const S40_TX = { t: "21〜38面の 9面が新しくなりました", t2: "1〜20面と 21〜38面の9面が新しくなりました", p: "ステージ 21・23・28〜32・34・38 を作りなおしました。進み・コイン・きせかえは そのままです",
  p2: "ステージ 1〜20 と 21・23・28〜32・34・38 を作りなおしました。進み・コイン・きせかえは そのままです", s: "作りなおした面のベスト・ホールインワン・ゴーストは 新しく始まります（前の記録は消さずに残してあります）" };
function s40NoteMaybe() {
  let v = null; try { v = Store.getItem(S40_NOTE_KEY); } catch (e) {}
  if (v !== "0" || G.screen !== "home" || SPOT.on || !$("lbPop").hidden || !$("s20Pop").hidden || devOpen()) return false;
  let both = false; try { both = Store.getItem(S20_NOTE_KEY) === "0"; } catch (e) {}
  try { Store.setItem(S40_NOTE_KEY, "1"); if (both) Store.setItem(S20_NOTE_KEY, "1"); } catch (e) {}
  const ps = $("s20Pop").querySelectorAll("p");
  $("s20Title").textContent = both ? S40_TX.t2 : S40_TX.t; if (ps[0]) ps[0].textContent = both ? S40_TX.p2 : S40_TX.p; if (ps[1]) ps[1].textContent = S40_TX.s;
  $("s20Pop").hidden = false; loopWake();
  try { $("s20Go").focus({ preventScroll: true }); } catch (e) {}
  return true;
}
clrSafe("s40-nb", () => { if (S40.n) { const q = nbLoad(); for (const id of S40_IDS) if (save.stages[id]) q.rec[id] = nbRecSig(save.stages[id]); nbSave(); } });
Object.assign(window.__game, { S40, S40_IDS, S40_ARCH_KEY, S40_GH_ARCH_KEY, S40_NOTE_KEY, s40Archive, s40GhostArchive, s40NoteMaybe });   // 第3.76版（テスト用の窓口）
Object.assign(window.__game, { S20, S20_IDS,''', 'js')
OUT.write_text(s, encoding='utf-8')
print('ok', OUT, len(s))
