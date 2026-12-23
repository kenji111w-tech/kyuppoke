"""第3.83版：「敵まで一直線」の直し その3（第3.82版の数えなおしで残った「敵1体のまん中への直打ちで HIO」の面）。
  1. 作りなおした面（rev 17）：stages383.json の stages。面の番号・id・パー 2・仕掛けの順・名札の一言は同じ（名前は変える面もある）
     ・STAGES の形・名前・HIO_ROUTES・★3 の課題（STAGE_CH）を入れかえる
  2. 記録：第3.75〜3.82版と同じ。rev が変わる面だけ、ベスト・★・HIO・ルートの印・得点は「クリア済み（次の面は開いたまま）」だけ残して新しく始まる。
     消える前に、前の記録を ichinyan-bowl-arch-fix-v383 に、前のゴーストを ichinyan-bowl-ghost-arch383 に写して残す（消さない）。
     お知らせはホームで1回だけ（ichinyan-bowl-fix383-note）。前の版のお知らせがまだの端末では 1つにまとめる（文は 第3.81版と同じ）。コイン・きせかえ・開いた面・カレンダーはさわらない
     第3.82版の控えの関数（s382Archive）は「もう rev 16 の記録」を写さない
  ・最初の照準（AIM0）：作りなおした面で 決まりの向きが HIO の線に重なるものがあれば stages383.json の aim0 で足す・消す
  ・引き継ぎコード：新しいキーは ichinyan-bowl-* に入る。ゴーストの控えは端末の中だけ（XF_SKIP）
物理・判定・点・ほかの遊びは変えない。
使い方: python3 patch383.py   （ichinyan-bowl.v382.html ＋ stages383.json → ichinyan-bowl.v383.html）"""
import sys, pathlib, json, re
HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / 'ichinyan-bowl.v382.html'
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / 'ichinyan-bowl.v383.html'
DATA = json.loads((HERE / 'stages383.json').read_text(encoding='utf-8'))
ST = DATA['stages']
s = SRC.read_text(encoding='utf-8')
J = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':'))


def once(old, new, what):
    global s
    n = s.count(old)
    if n != 1:
        sys.exit('%s: %d' % (what, n))
    s = s.replace(old, new)


# ================= 0. 最初の照準（AIM0 の足し・消し） =================
if DATA.get('aim0') is not None:
    m = re.search(r'\nconst AIM0 = (\{[^\n]*?\});\n', s)
    if not m: sys.exit('AIM0')
    A0 = json.loads(m.group(1))
    for k, v in DATA['aim0'].items():
        if v is None: A0.pop(k, None)
        else: A0[k] = v
    s = s[:m.start(1)] + J(A0) + s[m.end(1):]

# ================= 1. STAGES（作りなおした面だけ。並びは変えない） =================
ORDER0 = re.findall(r'\n  \{ id: "(n\d+)", name:', s)
for d in ST:
    i0 = s.index('  { id: "%s", name:' % d['id']); i1 = min(s.index('\n  { id: "', i0 + 10), s.index('\n];', i0)) + 1
    head = '  { id: "%s", name: "%s", par: %d, rev: %d, hio: [%s, %s], minRegion: %d' % (d['id'], d['name'], d['par'], d['rev'], d['hio'][0], d['hio'][1], d['minRegion'])
    if d.get('newGimmick'): head += ', newGimmick: "%s"' % d['newGimmick']
    if d.get('needAbil'): head += ', needAbil: "%s"' % d['needAbil']
    t = head + ', map: [\n' + ''.join('    "%s",\n' % r for r in d['map']) + '  ]'
    if d.get('h'): t += ', h: [\n' + ''.join('    "%s",\n' % r for r in d['h']) + '  ]'
    s = s[:i0] + t + ' },   // 第3.83版：作りなおした（kyuppoke-src/patch383.py・stages383.json）\n' + s[i1:]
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

# ================= 5. 英語（新しい名前だけ。お知らせの文は 第3.81版のものを使う） =================
NEWEN = {k: v for k, v in DATA['en'].items() if ('  %s: ' % json.dumps(k, ensure_ascii=False)) not in s and (', %s: ' % json.dumps(k, ensure_ascii=False)) not in s}
if NEWEN:
    once('const EN = {\n', 'const EN = {\n  // 第3.83版：作りなおした面の新しい名前\n  ' + ', '.join('%s: %s' % (json.dumps(k, ensure_ascii=False), json.dumps(v, ensure_ascii=False)) for k, v in NEWEN.items()) + ',\n', 'EN')

# ================= 6. 記録（前の記録を写して残す）・お知らせ =================
# 第3.82版の控え：もう rev 16（第3.82版の面）の記録は そちらには写さない
once('for (const id of S382_IDS) { const r = raw.stages[id]; if (r && typeof r === "object" && !Array.isArray(r) && Number.isFinite(r.best) && r.best >= 1 && (Number.isInteger(r.rev) ? r.rev : 1) !== STAGE_REV.get(id)) { old[id] = r; n++; }',
     'for (const id of S382_IDS) { const r = raw.stages[id]; if (r && typeof r === "object" && !Array.isArray(r) && Number.isFinite(r.best) && r.best >= 1 && (Number.isInteger(r.rev) ? r.rev : 1) !== STAGE_REV.get(id) && !(r.rev >= 16)) { old[id] = r; n++; }', 'S382 rec')
once('for (const id of S382_IDS) { const r = db.s[id]; if (r && r.r !== STAGE_REV.get(id)) { old[id] = r; n++; }', 'for (const id of S382_IDS) { const r = db.s[id]; if (r && r.r !== STAGE_REV.get(id) && !(r.r >= 16)) { old[id] = r; n++; }', 'S382 ghost')
IDS = J([d['id'] for d in ST])
i0 = s.index('// ---------- 第3.82版：一直線だった面の作りなおし その2。'); i1 = s.index('function loadSave() {', i0)
blk = s[i0:i1]
new = blk.replace('S382', 'S383').replace('s382', 's383').replace('arch-fix-v382', 'arch-fix-v383').replace('ghost-arch382', 'ghost-arch383').replace('fix382-note', 'fix383-note').replace(' && !(r.rev >= 16)', '').replace(' && !(r.r >= 16)', '')
new = re.sub(r'const S383_IDS = \[[^\]]*\]', 'const S383_IDS = ' + IDS, new, count=1).replace('第3.82版：一直線だった面の作りなおし その2。第3.81版と同じ形で', '第3.83版：一直線だった面の作りなおし その3。第3.82版と同じ形で')
if new.count('S383_IDS') < 4 or 'S382' in new or '>= 16' in new: sys.exit('S383 block')
s = s[:i1] + new + s[i1:]
once('  s382Archive(raw);   // 第3.82版', '  s383Archive(raw);   // 第3.83版：normSave が 作りなおした面の前の記録を消す前に写す（前の版の控えより先）\n  s382Archive(raw);   // 第3.82版', 'loadSave')
once('  s382GhostArchive(db);   // 第3.82版', '  s383GhostArchive(db);   // 第3.83版：作りなおした面の前のゴースト（前の版の控えより先に見る）\n  s382GhostArchive(db);   // 第3.82版', 'ghLoad')
once('"ichinyan-bowl-ghost-arch382"];', '"ichinyan-bowl-ghost-arch382", "ichinyan-bowl-ghost-arch383"];', 'XF_SKIP')
# お知らせ：第3.81・3.82版の分（u・u2）に 第3.83版の分（u3）を足す。どれかがまだなら 同じ文で1回（ほかの版の分がまだなら そちらの文にまとめて1回）
once('u2 = null; try { u = Store.getItem(S381_NOTE_KEY); u2 = Store.getItem(S382_NOTE_KEY);', 'u2 = null, u3 = null; try { u = Store.getItem(S381_NOTE_KEY); u2 = Store.getItem(S382_NOTE_KEY); u3 = Store.getItem(S383_NOTE_KEY);', 'note get')
once('u !== "0" && u2 !== "0") || G.screen !== "home"', 'u !== "0" && u2 !== "0" && u3 !== "0") || G.screen !== "home"', 'note cond')
once('if (u2 === "0") Store.setItem(S382_NOTE_KEY, "1"); if (both)', 'if (u2 === "0") Store.setItem(S382_NOTE_KEY, "1"); if (u3 === "0") Store.setItem(S383_NOTE_KEY, "1"); if (both)', 'note set')
once('const only381 = (u === "0" || u2 === "0") && v !== "0"', 'const only381 = (u === "0" || u2 === "0" || u3 === "0") && v !== "0"', 'note only')
once('// 第3.80版：お知らせの文字', 'clrSafe("s383-nb", () => { if (S383.n) { const q = nbLoad(); for (const id of S383_IDS) if (save.stages[id]) q.rec[id] = nbRecSig(save.stages[id]); nbSave(); } });\nObject.assign(window.__game, { S383, S383_IDS, S383_ARCH_KEY, S383_GH_ARCH_KEY, S383_NOTE_KEY, s383Archive, s383GhostArchive });   // 第3.83版（テスト用の窓口）\n// 第3.80版：お知らせの文字', 'note text')
OUT.write_text(s, encoding='utf-8')
print('ok', OUT, len(s), 'stages', len(ST))
