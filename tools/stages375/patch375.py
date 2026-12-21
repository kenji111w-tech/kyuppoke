"""第3.75版：1〜20面の作りなおし（オーナーの依頼。Fable が面を設計し、本物の物理で確かめた。データは stages375.json）。
  ・STAGES の n001〜n020 の形・名前・rev（どれも 10）・HIO_ROUTES・★3 の課題（STAGE_CH）・名札の一言（INTRO_GIM）・お手本の打ち（TUT_SHOTS）を入れかえる。
    面の番号・id・仕掛けが初めて出る順（2 OB・3 坂・4 段・5 フライ・6 クッション・7 池と回転・8 砂・9 バンパー・10 カーブ・11 加速床・12 チョークン・13 トランポリン・
    14 トゲキュー・15 カタラック・16 フワリン・17 ワープ）・パー 2・1面の決まった強さ 0.48 は同じ。ボス（b01・b02）と 21面からは変えない
  ・記録：rev が変わるので 1〜20面のベスト・★・HIO・ルートの印・得点は「クリア済み（次の面は開いたまま）」だけ残して新しく始まる（今までの normRec の決まり）。
    消える前に、前の記録を ichinyan-bowl-arch-s20-v375 に、前のゴーストを ichinyan-bowl-ghost-arch375 に写して残す（消さない）。
    写した端末では、ホームで1回だけ「1〜20面が新しくなりました」を出す（ichinyan-bowl-s20-note）。コイン・きせかえ・開いた面・カレンダーはさわらない
  ・引き継ぎコード：ichinyan-bowl-arch-s20-v375 と ichinyan-bowl-s20-note は入る（ichinyan-bowl-*）。ゴーストの控えは ゴーストと同じく端末の中だけ（XF_SKIP）
物理・判定・点・ほかの遊びは変えない。
使い方: python3 patch375.py   （ichinyan-bowl.v374.html ＋ stages375.json → ichinyan-bowl.v375.html）"""
import sys, pathlib, json, re
HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / 'ichinyan-bowl.v374.html'
OUT = HERE / 'ichinyan-bowl.v375.html'
DATA = json.loads((HERE / 'stages375.json').read_text(encoding='utf-8'))
ST = DATA['stages']
s = SRC.read_text(encoding='utf-8')
J = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':'))


def once(old, new, what):
    global s
    n = s.count(old)
    if n != 1:
        sys.exit('%s: %d' % (what, n))
    s = s.replace(old, new)


# ================= 1. STAGES（n001〜n020） =================
i0 = s.index('  { id: "n001", name:'); i1 = s.index('  { id: "n021", name:')
blk = []
for d in ST:
    head = '  { id: "%s", name: "%s", par: %d, rev: %d, hio: [%s, %s], minRegion: %d' % (d['id'], d['name'], d['par'], d['rev'], d['hio'][0], d['hio'][1], d['minRegion'])
    if d.get('newGimmick'): head += ', newGimmick: "%s"' % d['newGimmick']
    t = head + ', map: [\n' + ''.join('    "%s",\n' % r for r in d['map']) + '  ]'
    if d.get('h'): t += ', h: [\n' + ''.join('    "%s",\n' % r for r in d['h']) + '  ]'
    blk.append(t + ' },\n')
s = s[:i0] + '  // 第3.75版：1〜20面は作りなおした（kyuppoke-src/patch375.py・stages375.json。rev はどれも 10）\n' + ''.join(blk) + s[i1:]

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
a = s.index('const INTRO_GIM = {\n') + len('const INTRO_GIM = {\n'); b = s.index('  n021:', a)
s = s[:a] + ''.join('  %s: "%s",\n' % (d['id'], d['intro']) for d in ST if d.get('intro')) + s[b:]

# ================= 5. お手本の打ち（その面の技を使う HIO の打ち。無い面は その技の見本だけ） =================
a = s.index('const TUT_SHOTS = {'); b = s.index('\n', a)
tut = ', '.join('%s: { a: %s, p: %s, c: %s }' % (d['id'], d['tut']['a'], d['tut']['p'], json.dumps(d['tut']['c'])) for d in ST if d.get('tut'))
s = s[:a] + 'const TUT_SHOTS = { ' + tut + ' };   // 第3.75版：1〜20面の作りなおしに合わせて探しなおした' + s[b:]

# ================= 6. 英語 =================
once('const EN = {\n', 'const EN = {\n  // 第3.75版：1〜20面の新しい名前・一言・お知らせ\n  ' + ', '.join('%s: %s' % (json.dumps(k, ensure_ascii=False), json.dumps(v, ensure_ascii=False)) for k, v in DATA['en'].items()) + ',\n', 'EN')

# ================= 7. 記録（前の記録を写して残す）・お知らせ =================
once('function loadSave() {\n  let raw = null; try { raw = JSON.parse(Store.getItem(SAVE_KEY)); } catch (e) {}\n',
     r'''// ---------- 第3.75版：1〜20面の作りなおし。前の記録（ベスト・★・HIO・ルートの印・得点）を消える前に写して残す ----------
// S20_ARCH_KEY＝{ v:1, at:写した時刻, stages:{ 面のid: 前の記録 }, pk:[…] }。同じ面を2回写すときは良い方（打数が少ない・同じなら得点が高い）を残す。
// S20_NOTE_KEY＝"0" まだお知らせを出していない／"1" 出した（写した端末だけ。はじめての人には出さない）
const S20_IDS = STAGES.slice(0, 20).map(x => x.id), S20_ARCH_KEY = "ichinyan-bowl-arch-s20-v375", S20_GH_ARCH_KEY = "ichinyan-bowl-ghost-arch375", S20_NOTE_KEY = "ichinyan-bowl-s20-note";
const S20 = { n: 0, gh: 0 };
function s20Archive(raw) {
  try {
    if (!raw || typeof raw !== "object" || Array.isArray(raw) || !raw.stages || typeof raw.stages !== "object" || Array.isArray(raw.stages)) return 0;
    const old = {}; let n = 0;
    for (const id of S20_IDS) { const r = raw.stages[id]; if (r && typeof r === "object" && !Array.isArray(r) && Number.isFinite(r.best) && r.best >= 1 && (Number.isInteger(r.rev) ? r.rev : 1) !== STAGE_REV.get(id)) { old[id] = r; n++; } }
    if (!n) return 0;
    let a = null; try { a = JSON.parse(Store.getItem(S20_ARCH_KEY)); } catch (e) {}
    if (!a || typeof a !== "object" || Array.isArray(a) || !a.stages || typeof a.stages !== "object" || Array.isArray(a.stages)) a = { v: 1, at: Date.now(), stages: {} };
    for (const id in old) { const p = a.stages[id], q = old[id];
      if (!p || !Number.isFinite(p.best) || q.best < p.best || (q.best === p.best && (q.bestScore || 0) > (p.bestScore || 0))) { a.stages[id] = Object.assign({}, q); if (p && p.hio === true) a.stages[id].hio = true; }
      else if (q.hio === true) p.hio = true; }
    if (Array.isArray(raw.pk)) { const pk = [...new Set((Array.isArray(a.pk) ? a.pk : []).concat(raw.pk.filter(id => S20_IDS.includes(id))))]; if (pk.length) a.pk = pk; }
    Store.setItem(S20_ARCH_KEY, JSON.stringify(a));
    try { if (Store.getItem(S20_NOTE_KEY) !== "1") Store.setItem(S20_NOTE_KEY, "0"); } catch (e) {}
    S20.n += n; return n;
  } catch (e) { return 0; }
}
// 前のゴースト（面の版がちがうので使えない）も写して残す。写せたときだけ ゴーストの記録から外す
function s20GhostArchive(db) {
  try {
    const old = {}; let n = 0;
    for (const id of S20_IDS) { const r = db.s[id]; if (r && r.r !== STAGE_REV.get(id)) { old[id] = r; n++; } }
    if (!n) return 0;
    let a = null; try { a = JSON.parse(Store.getItem(S20_GH_ARCH_KEY)); } catch (e) {}
    if (!a || typeof a !== "object" || Array.isArray(a) || !a.s || typeof a.s !== "object" || Array.isArray(a.s)) a = { v: 1, s: {} };
    for (const id in old) if (!a.s[id] || old[id].n < a.s[id].n) a.s[id] = old[id];
    Store.setItem(S20_GH_ARCH_KEY, JSON.stringify(a));
    for (const id in old) delete db.s[id];
    Store.setItem(GHOST_KEY, JSON.stringify(db));
    S20.gh += n; return n;
  } catch (e) { return 0; }
}
function loadSave() {
  let raw = null; try { raw = JSON.parse(Store.getItem(SAVE_KEY)); } catch (e) {}
  s20Archive(raw);   // 第3.75版：normSave が 1〜20面の前の記録を消す前に写す
''', 'loadSave')
once('  return (GH_DB = db);\n', '  s20GhostArchive(db);   // 第3.75版：1〜20面の前のゴーストを写して残す\n  return (GH_DB = db);\n', 'ghLoad')
once('const XF_SKIP = ["ichinyan-bowl-ghost"];', 'const XF_SKIP = ["ichinyan-bowl-ghost", "ichinyan-bowl-ghost-arch375"];   // 第3.75版：前のゴーストの控えも端末の中だけ', 'XF_SKIP')
once('  lbMaybe();   // 第3.47版：ログインボーナス', '  if (!s20NoteMaybe()) lbMaybe();   // 第3.75版：「1〜20面が新しくなりました」（1回だけ）が先。とじたあとにログインボーナス   // 第3.47版：ログインボーナス', 'goHome')
once('  const lp = document.getElementById("lbPop"); if (lp) lp.hidden = true;', '  const lp = document.getElementById("lbPop"); if (lp) lp.hidden = true; { const sp = document.getElementById("s20Pop"); if (sp) sp.hidden = true; }', 'showOnly')
once('  <div id="lbPop" hidden role="dialog"', '  <div id="s20Pop" hidden role="dialog" aria-modal="true" aria-labelledby="s20Title"><div class="lb-card s20-card"><h2 id="s20Title">1〜20面が新しくなりました</h2><p>ステージ1〜20を作りなおしました。進み・コイン・きせかえは そのままです</p><p class="s20-sub">1〜20面のベスト・ホールインワン・ゴーストは 新しく始まります（前の記録は消さずに残してあります）</p><button id="s20Go" type="button">新しい面を見る</button><p class="lb-tap">タップでとじる</p></div></div>\n  <div id="lbPop" hidden role="dialog"', 'html')
once('#lbPop[hidden]{display:none}', '#lbPop[hidden]{display:none}\n/* 第3.75版：「1〜20面が新しくなりました」（ログインボーナスと同じ形の札） */\n#s20Pop{position:absolute;inset:0;z-index:34;display:flex;align-items:center;justify-content:center;padding:calc(var(--nav-band) + 4px) max(14px,env(safe-area-inset-right,0px)) max(14px,env(safe-area-inset-bottom,0px)) max(14px,env(safe-area-inset-left,0px));background:rgba(0,0,0,.55);cursor:pointer;touch-action:manipulation}\n#s20Pop[hidden]{display:none}\n.s20-card{padding:16px 16px 12px;gap:8px}.s20-card p{margin:0;font-size:calc(14px*var(--fs));line-height:1.5;font-weight:700}.s20-card .s20-sub{font-size:calc(12px*var(--fs));font-weight:500;opacity:.85}\n.s20-card button{margin-top:4px;min-height:44px;padding:8px 18px;border-radius:14px;background:linear-gradient(180deg,#ff9a3c,#f0701e);color:#fff;font-weight:900;font-size:calc(15px*var(--fs));box-shadow:0 3px 0 #a8480e}\n#s20Pop .lb-tap{margin:2px 0 0;font-size:calc(11px*var(--fs));opacity:.65}', 'css')
once('Object.assign(window.__game, { INTRO_GIM, INTRO_RETRY,', r'''// ---------- 第3.75版：1〜20面の作りなおしのお知らせ（前の記録を写した端末で、ホームに1回だけ） ----------
function s20NoteMaybe() {
  let v = null; try { v = Store.getItem(S20_NOTE_KEY); } catch (e) {}
  if (v !== "0" || G.screen !== "home" || SPOT.on || !$("lbPop").hidden || devOpen()) return false;
  try { Store.setItem(S20_NOTE_KEY, "1"); } catch (e) {}
  $("s20Pop").hidden = false; loopWake();
  try { $("s20Go").focus({ preventScroll: true }); } catch (e) {}
  return true;
}
function s20NoteClose(go) { const p = $("s20Pop"); if (p.hidden) return false; p.hidden = true; if (go && G.screen === "home") { goSelect(); return true; } if (G.screen === "home") lbMaybe(); return true; }
$("s20Pop").addEventListener("click", e => { e.stopPropagation(); s20NoteClose(false); });
$("s20Go").addEventListener("click", e => { e.stopPropagation(); s20NoteClose(true); });
// 記録が新しく始まった面は「新しい記録」の赤丸にしない（見たことにする）
clrSafe("s20-nb", () => { if (S20.n) { const q = nbLoad(); for (const id of S20_IDS) if (save.stages[id]) q.rec[id] = nbRecSig(save.stages[id]); nbSave(); } });
Object.assign(window.__game, { S20, S20_IDS, S20_ARCH_KEY, S20_GH_ARCH_KEY, S20_NOTE_KEY, s20Archive, s20GhostArchive, s20NoteMaybe, s20NoteClose, STAGE_REV, STAGE_CH, ghLoad });   // 第3.75版（テスト用の窓口）
Object.assign(window.__game, { INTRO_GIM, INTRO_RETRY,''', 'js')
OUT.write_text(s, encoding='utf-8')
print('ok', OUT, len(s))
