"""第3.84版：「敵まで一直線」の直し その4（第3.83版の数えなおしで残った「敵1体のまん中への直打ちで HIO」の面）。
  1. 作りなおした面（rev 18）：stages384.json の stages。面の番号・id・パー 2・仕掛けの順・名札の一言は同じ（名前は変える面もある）
     ・STAGES の形・名前・HIO_ROUTES・★3 の課題（STAGE_CH）を入れかえる
  2. 記録：第3.75〜3.82版と同じ。rev が変わる面だけ、ベスト・★・HIO・ルートの印・得点は「クリア済み（次の面は開いたまま）」だけ残して新しく始まる。
     消える前に、前の記録を ichinyan-bowl-arch-fix-v384 に、前のゴーストを ichinyan-bowl-ghost-arch384 に写して残す（消さない）。
     お知らせはホームで1回だけ（ichinyan-bowl-fix384-note）。前の版のお知らせがまだの端末では 1つにまとめる（文は 第3.81版と同じ）。コイン・きせかえ・開いた面・カレンダーはさわらない
     第3.83版の控えの関数（s383Archive）は「もう rev 17 の記録」を写さない
  ・最初の照準（AIM0）：作りなおした面で 決まりの向きが HIO の線に重なるものがあれば stages384.json の aim0 で足す・消す
  ・引き継ぎコード：新しいキーは ichinyan-bowl-* に入る。ゴーストの控えは端末の中だけ（XF_SKIP）
  ・名札の一言（INTRO_GIM）：stages384.json の面に intro があれば入れかえる（この版は オーナーの許しで 面の形を少し変えた面がある。NOTES.md）
物理・判定・点・ほかの遊びは変えない。
使い方: python3 patch384.py   （ichinyan-bowl.v383.html ＋ stages384.json → ichinyan-bowl.v384.html）"""
import sys, pathlib, json, re
HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / 'ichinyan-bowl.v383.html'
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / 'ichinyan-bowl.v384.html'
DATA = json.loads((HERE / 'stages384.json').read_text(encoding='utf-8'))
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
    s = s[:i0] + t + ' },   // 第3.84版：作りなおした（kyuppoke-src/patch384.py・stages384.json）\n' + s[i1:]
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
    once('const EN = {\n', 'const EN = {\n  // 第3.84版：作りなおした面の新しい名前\n  ' + ', '.join('%s: %s' % (json.dumps(k, ensure_ascii=False), json.dumps(v, ensure_ascii=False)) for k, v in NEWEN.items()) + ',\n', 'EN')

# ================= 6. 記録（前の記録を写して残す）・お知らせ =================
# 第3.83版の控え：もう rev 17（第3.83版の面）の記録は そちらには写さない
once('for (const id of S383_IDS) { const r = raw.stages[id]; if (r && typeof r === "object" && !Array.isArray(r) && Number.isFinite(r.best) && r.best >= 1 && (Number.isInteger(r.rev) ? r.rev : 1) !== STAGE_REV.get(id)) { old[id] = r; n++; }',
     'for (const id of S383_IDS) { const r = raw.stages[id]; if (r && typeof r === "object" && !Array.isArray(r) && Number.isFinite(r.best) && r.best >= 1 && (Number.isInteger(r.rev) ? r.rev : 1) !== STAGE_REV.get(id) && !(r.rev >= 17)) { old[id] = r; n++; }', 'S383 rec')
once('for (const id of S383_IDS) { const r = db.s[id]; if (r && r.r !== STAGE_REV.get(id)) { old[id] = r; n++; }', 'for (const id of S383_IDS) { const r = db.s[id]; if (r && r.r !== STAGE_REV.get(id) && !(r.r >= 17)) { old[id] = r; n++; }', 'S383 ghost')
IDS = J([d['id'] for d in ST])
i0 = s.index('// ---------- 第3.83版：一直線だった面の作りなおし その3。'); i1 = s.index('function loadSave() {', i0)
blk = s[i0:i1]
new = blk.replace('S383', 'S384').replace('s383', 's384').replace('arch-fix-v383', 'arch-fix-v384').replace('ghost-arch383', 'ghost-arch384').replace('fix383-note', 'fix384-note').replace(' && !(r.rev >= 17)', '').replace(' && !(r.r >= 17)', '')
new = re.sub(r'const S384_IDS = \[[^\]]*\]', 'const S384_IDS = ' + IDS, new, count=1).replace('第3.83版：一直線だった面の作りなおし その3。第3.82版と同じ形で', '第3.84版：一直線だった面の作りなおし その4。第3.83版と同じ形で')
if new.count('S384_IDS') < 4 or 'S383' in new or '>= 17' in new: sys.exit('S384 block')
s = s[:i1] + new + s[i1:]
once('  s383Archive(raw);   // 第3.83版', '  s384Archive(raw);   // 第3.84版：normSave が 作りなおした面の前の記録を消す前に写す（前の版の控えより先）\n  s383Archive(raw);   // 第3.83版', 'loadSave')
once('  s383GhostArchive(db);   // 第3.83版', '  s384GhostArchive(db);   // 第3.84版：作りなおした面の前のゴースト（前の版の控えより先に見る）\n  s383GhostArchive(db);   // 第3.83版', 'ghLoad')
once('"ichinyan-bowl-ghost-arch383"];', '"ichinyan-bowl-ghost-arch383", "ichinyan-bowl-ghost-arch384"];', 'XF_SKIP')
# お知らせ：第3.81〜3.83版の分（u・u2・u3）に 第3.84版の分（u4）を足す。どれかがまだなら 同じ文で1回（ほかの版の分がまだなら そちらの文にまとめて1回）
once('u3 = null; try { u = Store.getItem(S381_NOTE_KEY); u2 = Store.getItem(S382_NOTE_KEY); u3 = Store.getItem(S383_NOTE_KEY);', 'u3 = null, u4 = null; try { u = Store.getItem(S381_NOTE_KEY); u2 = Store.getItem(S382_NOTE_KEY); u3 = Store.getItem(S383_NOTE_KEY); u4 = Store.getItem(S384_NOTE_KEY);', 'note get')
once('u2 !== "0" && u3 !== "0") || G.screen !== "home"', 'u2 !== "0" && u3 !== "0" && u4 !== "0") || G.screen !== "home"', 'note cond')
once('if (u3 === "0") Store.setItem(S383_NOTE_KEY, "1"); if (both)', 'if (u3 === "0") Store.setItem(S383_NOTE_KEY, "1"); if (u4 === "0") Store.setItem(S384_NOTE_KEY, "1"); if (both)', 'note set')
once('const only381 = (u === "0" || u2 === "0" || u3 === "0") && v !== "0"', 'const only381 = (u === "0" || u2 === "0" || u3 === "0" || u4 === "0") && v !== "0"', 'note only')
once('// 第3.80版：お知らせの文字', 'clrSafe("s384-nb", () => { if (S384.n) { const q = nbLoad(); for (const id of S384_IDS) if (save.stages[id]) q.rec[id] = nbRecSig(save.stages[id]); nbSave(); } });\nObject.assign(window.__game, { S384, S384_IDS, S384_ARCH_KEY, S384_GH_ARCH_KEY, S384_NOTE_KEY, s384Archive, s384GhostArchive });   // 第3.84版（テスト用の窓口）\n// 第3.80版：お知らせの文字', 'note text')
OUT.write_text(s, encoding='utf-8')
print('ok', OUT, len(s), 'stages', len(ST))
