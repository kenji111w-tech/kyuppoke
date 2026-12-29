"""第3.88版：オーナー決定（A-2・B-1）。第3.87版に足す。物理・面・ハート・面と面の間の広告は変えない。ブラウザ版（ECO が null）も変えない。
  A-2 コイン（アプリだけ）
    ・初クリア：ルートなし 10・ルートを使ったとき 5（ECO_N.firstRoute）。ルートを使った＝1打目を打ったときにルートが見えていた（G.rtUse＝rtNowLv。記録の rb・rh と同じ決め方。無料の面・ボスは使っていない扱い）
    ・初ホールインワン：ルートなしで決めたときだけ +5 とアイテム（と元気ドリンクの数え）。ルートで決めたときは何もない（あとで自分の力で決めると、そのときもらえる）
    ・1〜9面の「全部表示」アイテム：3・6・9面の初ホールインワンだけ（前は 1〜9面すべて）
    ・持っているコイン・アイテム・買ったルートは減らさない。前の版からの財布（新しく作るときの払いもどし）は、ルートで取った HIO（rh）にはホールインワンの分を払わない
  B-1 ルートの安い方（5）＝「最初の一手」：向きと、さいしょに当たる所までの線だけ（角度・続き・ゴースト・強さ・打ち方は出ない）。高い方（15）＝「お手本ぜんぶ」
    ・見せる長さ：RT_CUT（面ごと。tools/route387/survey_hint.json＝本物の物理で測った「さいしょに当たる所」。5マスまで・全体の6割まで・少なくとも1.5マス。13・17・20面は 1.5マス）。面の版（rev）がちがうときは全体の4割（1.5〜5マス）
    ・前に買った「線とゴースト」と、線だけのアイテムで開いた面は、今までの見え方のまま（買った印を別に持つ：財布の rc＝「最初の一手」で買った面）
    ・最初の一手 → お手本ぜんぶ は差の 10（今までどおり）
    ・買う画面の見本の絵を出す（RT_SAMPLE_ON＝true）
  そのほか：お手本を閉じたあと引っぱらない時間を 0.4 → 0.15 秒（テストで、すぐ引っぱると打てないことがあった）
使い方: python3 patch388.py   （ichinyan-bowl.v387.html → ichinyan-bowl.v388.html）"""
import json, sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / 'ichinyan-bowl.v387.html'
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / 'ichinyan-bowl.v388.html'
SURVEY = pathlib.Path('/home/claude/kyuppoke/tools/route387/survey_hint.json')
s = SRC.read_text(encoding='utf-8')


def once(old, new, what):
    global s
    n = s.count(old)
    if n != 1:
        sys.exit('%s: %d' % (what, n))
    s = s.replace(old, new)


SHORT = {'n013', 'n017', 'n020'}   # オーナー決定：答えが見えやすい3面は 1.5マス
cut = {}
for r in json.loads(SURVEY.read_text(encoding='utf-8')):
    if r.get('none'): continue
    cut[r['id']] = [r['rev'], 1.5 if r['id'] in SHORT else r['show']]

# ================= A-2 =================
once('  routeLine: 5, routeFull: 15, freeUpTo: 9,',
     '  firstRoute: 5,                                                                             // 第3.88版：ルートを使った初クリア（オーナー決定 A-2）\n'
     '  routeLine: 5, routeFull: 15, freeUpTo: 9,', 'ECO_N')
once('it: itBlank(), il: itBlank() }; }', 'it: itBlank(), il: itBlank(), rc: [] }; }', 'blank rc')
once('  w.it = itNorm(v.it, w, "it"); w.il = itNorm(v.il, w, "il");\n',
     '  w.it = itNorm(v.it, w, "it"); w.il = itNorm(v.il, w, "il");\n'
     '  w.rc = ids(v.rc, id => w.route[id] === 1 && !w.il.s.includes(id), 500);   // 第3.88版：「最初の一手」（5）で買った面。ここに無い「線だけ」の面は今までの見え方\n', 'norm rc')
once('    if (r && r.hio) { w.hio.push(st.id); ecoGive(w, boss ? ECO_N.bossHio : ECO_N.hio); }',
     '    if (r && r.hio && !(r.rh === 1 || r.rh === 2)) { w.hio.push(st.id); ecoGive(w, boss ? ECO_N.bossHio : ECO_N.hio); }   // 第3.88版：ルートで取った HIO は払わない（自分の力で取ったときに）', 'backpay')
once('    if (!w.first.includes(id)) { w.first.push(id); ecoEarn("first", boss ? ECO_N.boss : ECO_N.first, "初クリア"); }',
     '    const rl = boss ? 0 : (G.rtUse === 1 || G.rtUse === 2 ? G.rtUse : 0); ECO.hioLater = false;   // 第3.88版：この面でルートを使ったか（記録の rb・rh と同じ）\n'
     '    if (!w.first.includes(id)) { w.first.push(id); ecoEarn("first", boss ? ECO_N.boss : rl ? ECO_N.firstRoute : ECO_N.first, rl ? "初クリア（ルートあり）" : "初クリア"); }', 'first')
once('    if (hio && !w.hio.includes(id)) { w.hio.push(id);',
     '    if (hio && !w.hio.includes(id) && rl) ECO.hioLater = true;   // 第3.88版：ルートで決めた HIO は、あとで自分の力で決めるともらえる\n'
     '    else if (hio && !w.hio.includes(id)) { w.hio.push(id);', 'hio')
once('itGive(w, itKindOf(id));', 'itHioGive(w, id);', 'itgive')
once('function itGive(w, k) {',
     'const IT_AT = new Set([2, 5, 8].map(k => STAGES[k] && STAGES[k].id).filter(Boolean));   // 第3.88版：「全部表示」のアイテムは 3・6・9面の初ホールインワンだけ\n'
     'function itHioGive(w, id) { const k = itKindOf(id); if (k === "it" && !IT_AT.has(id)) return false; return itGive(w, k); }\n'
     'function itGive(w, k) {', 'it at')
once('  if (!L.length && !ECO.lastItem && !ECO.lastDrink) { el.hidden = true; return; }',
     '  if (!L.length && !ECO.lastItem && !ECO.lastDrink && !ECO.hioLater) { el.hidden = true; return; }', 'clr ui')
once('  el.hidden = false;\n}\n// みんなの面',
     '  if (ECO.hioLater) { const s = document.createElement("span"); s.className = "eco-later"; s.id = "ecoHioLater"; s.textContent = "ホールインワンのごほうび（+" + ECO_N.hio + "コイン・アイテム）は、ルートなしで決めるともらえるよ"; el.append(s); }   // 第3.88版\n'
     '  el.hidden = false;\n}\n// みんなの面', 'later')

# ================= B-1 =================
once('  ECO.w.route[id] = lv; ecoWrite(); setShowRoute(true); ecoRouteBtn(true); return true;',
     '  if (lv === 1 && !ECO.w.rc.includes(id)) ECO.w.rc.push(id);   // 第3.88版：「最初の一手」で買った印\n'
     '  ECO.w.route[id] = lv; ecoWrite(); setShowRoute(true); ecoRouteBtn(true); return true;', 'buy rc')
i = s.index('function rtCheapOn() {'); j = s.index('function drawRoute(fam) {', i)
s = s[:i] + ('// 第3.88版：「最初の一手」（5）で買った面だけ、線を「さいしょに当たる所まで」で切る（角度・ゴースト・打ち方は出さない）。前に買った「線とゴースト」・アイテムの面は今までどおり\n'
             'const RT_CUT = ' + json.dumps(cut, separators=(',', ':')) + ';   // 面の id: [面の版, 見せる長さ（マス）]。tools/route387/survey_hint.py で測った\n'
             'function rtCheapOn() { return !!(ECO && ECO.w && ECO.w.rc && G.stage && G.stage.id && G.courseIndex >= 0 && routeLv() === 1 && ECO.w.rc.includes(G.stage.id)); }\n'
             'function rtCutLen(rt) {\n'
             '  const e = RT_CUT[G.stage.id]; if (e && e[0] === (G.stage.rev || 1)) return e[1];\n'
             '  let L = 0; for (let k = 1; k < rt.pts.length; k++) L += Math.hypot(rt.pts[k][0] - rt.pts[k - 1][0], rt.pts[k][1] - rt.pts[k - 1][1]);\n'
             '  return Math.max(1.5, Math.min(5, L * 0.4));\n'
             '}\n'
             'function rtCheapPts(rt) {\n'
             '  if (!rtCheapOn()) return rt.pts; const lim = rtCutLen(rt), P = rt.pts, out = [P[0]]; let d = 0;\n'
             '  for (let k = 1; k < P.length; k++) { const a = P[k - 1], b = P[k], sg = Math.hypot(b[0] - a[0], b[1] - a[1]); if (d + sg >= lim) { const t = sg ? (lim - d) / sg : 0; out.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]); break; } d += sg; out.push(b); }\n'
             '  return out;\n'
             '}\n') + s[j:]
once('function rgVisible() { return routeVisible() && !RP.on; }', 'function rgVisible() { return routeVisible() && !RP.on && !rtCheapOn(); }   // 第3.88版：「最初の一手」ではゴーストを出さない', 'rg')
once('const RT_SAMPLE_ON = false;', 'const RT_SAMPLE_ON = true;   // 第3.88版：B が決まったので出す', 'sample on')
# 買う画面の文字
once('  const recIt = it > 0,', '  const cheap = lv === 1 && ECO.w.rc.includes(id);   // 第3.88版\n  const recIt = it > 0,', 'tap cheap')
once('if (lv === 0) b.push([pl + "コイン：線とゴースト",', 'if (lv === 0) b.push([pl + "コイン：最初の一手",', 'tap line')
once('b.push([pf + "コイン：" + (lv === 1 ? "打ち方も見る" : "全部（線・ゴースト・打ち方）"),', 'b.push([pf + "コイン：" + (lv === 1 ? (cheap ? "お手本ぜんぶにする" : "打ち方も見る") : "お手本ぜんぶ（線・ゴースト・打ち方）"),', 'tap full')
once('(lv === 0 && c >= pl ? "「全部」まで " : "")', '(lv === 0 && c >= pl ? "「お手本ぜんぶ」まで " : "")', 'tap ad')
once('edDialog(lv === 0 ? "この面のルート" : "打ち方も見る", (lv === 0 ? "ホールインワンのルートの線と、ころがるお手本ゴースト。買うと、この面でずっと見られる。" : "お手本の引っぱる向き・強さ・スピンとカーブ・技の文字と、おやつを使う所も出る。")',
     'edDialog(lv === 0 ? "この面のルート" : cheap ? "お手本ぜんぶにする" : "打ち方も見る", (lv === 0 ? "最初の一手：向きと、さいしょに当たる所までの線。お手本ぜんぶ：ホールインワンまでの線・ころがるお手本・強さ・打ち方。買うと、この面でずっと見られる。" : cheap ? "線の続き・ころがるお手本ゴースト・強さ・打ち方の文字と、おやつを使う所も出る。" : "お手本の引っぱる向き・強さ・スピンとカーブ・技の文字と、おやつを使う所も出る。")', 'tap dlg')
once('"面から：遊んでいるときに「ルート」で買う。線とゴースト " + ECO_N.routeLine + "・全部 " + ECO_N.routeFull + "。1〜"',
     '"面から：遊んでいるときに「ルート」で買う。最初の一手 " + ECO_N.routeLine + "・お手本ぜんぶ " + ECO_N.routeFull + "。1〜"', 'shop')
once('"10面から：遊んでいるときに「ルート」で買う。線とゴースト 5・全部 15。1〜9面とお手本の面は無料":',
     '"10面から：遊んでいるときに「ルート」で買う。最初の一手 5・お手本ぜんぶ 15。1〜9面とお手本の面は無料": "From stage 10: tap \\u201cRoute\\u201d while playing to buy. First move 5, full demo 15. Free on stages 1\\u20139 and demo stages.",   // 第3.88版\n  "10面から：遊んでいるときに「ルート」で買う。線とゴースト 5・全部 15。1〜9面とお手本の面は無料":', 'shop en')
once('"この面のルート": "Route for this stage",',
     '"この面のルート": "Route for this stage", "お手本ぜんぶにする": "Upgrade to Full demo", "お手本ぜんぶ（線・ゴースト・打ち方）": "Full demo (line, ghost and shot)", "初クリア（ルートあり）": "First clear (with route)", '
     '"最初の一手：向きと、さいしょに当たる所までの線。お手本ぜんぶ：ホールインワンまでの線・ころがるお手本・強さ・打ち方。買うと、この面でずっと見られる。": "First move: the direction and the line up to the first hit. Full demo: the whole line to the hole-in-one, the rolling demo, power and shot. Once bought, you can always see it on this stage.", '
     '"線の続き・ころがるお手本ゴースト・強さ・打ち方の文字と、おやつを使う所も出る。": "Shows the rest of the line, the rolling demo ghost, power, the shot and where to eat snacks.", '
     '"ホールインワンのごほうび（+5コイン・アイテム）は、ルートなしで決めるともらえるよ": "The hole-in-one reward (+5 coins and an item) comes when you make it without the route",   // 第3.88版', 'en')
once('[/^「全部」まで あと(\\d+)コイン。', '[/^「お手本ぜんぶ」まで あと(\\d+)コイン。広告を見て \\+(\\d+)（きょう あと(\\d+)回）$/, m => m[1] + " more coins for Full demo. Watch an ad: +" + m[2] + " (" + m[3] + " left today)"], [/^「全部」まで あと(\\d+)コイン。', 'en re')
once('#ecoAdNote{', '.eco-later{display:block;margin-top:4px;font-size:calc(12px*var(--fs));font-weight:700;color:#ffd6f5;white-space:normal}\n#ecoAdNote{', 'css')
once('Object.assign(window.__game, { ECO: (', 'Object.assign(window.__game, { rtCheapOn, rtCheapPts, rtCutLen, RT_CUT, rgVisible, IT_AT });   // 第3.88版：テスト用\nObject.assign(window.__game, { ECO: (', 'export')

# ================= 2面の説明を閉じたあとの待ち：0.4秒 → 0.15秒（すぐ引っぱりたい人のじゃまをしない。閉じたタップの指は もともと引っぱりにならない） =================
once('TUT_GUARD = performance.now() + 400;', 'TUT_GUARD = performance.now() + 150;   /* 第3.88版：0.4 → 0.15 秒 */', 'guard')
OUT.write_text(s, encoding='utf-8')
print('ok', OUT, len(s))
