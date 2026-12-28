"""第3.87版（route-2612 の枝・オーナーの確認前）：ルートを買う画面と広告の案内・画面の整理。
コインの数・値段・もらえる数・物理・面・ハート・面と面の間の広告の条件は変えない（A・B・F はまだ案だけ）。ブラウザ版（ECO が null）の動きも変えない。
  C1 買う前の「ルート」ボタン：暗く見えない（ふつうの明るさ）＋電球の印
  C2 買う画面：同じ種類のアイテムを持っていれば、まずアイテムを「おすすめ」に。見本の絵 2つの場所（RT_SAMPLE_ON＝false のあいだは出さない。B が決まったら絵を入れる）
  C3 広告のボタン：どちらかが買えなくて、きょうの残りがあれば出す（「あと5コイン。広告を見て +10（きょう あと2回）」）。
     見おわったら（見られなかったときも）買う画面にもどって、ふえたコインを見せる。勝手に買わない
  C4 同じ面で打数切れ 2回目：1回だけ「ヒントを見る？」（やさしく）。「いまはいい」ならその面では二度と出さない。広告は勝手に流さない
  D1 遊び中の上の札（ステージ名・ハート・パー）：「パー 2」は折り返さない。名前が入りきらないときは字を少し小さく（それでもだめなら名前のところで2行）
  D2 2面：「あたらしい技 ゲージ」のお手本のすぐあとに出ていた「ゲージで強さを決めよう」を出さない（1つにまとめた）。
     お手本を閉じるタップで引っぱりが始まらないように、閉じてから 0.4 秒は引っぱらない
  D3 クリア画面：打数・★・もらったコイン →「次の面へ」を上に。くわしい点数の下に「記録・共有」（動画の保存・リプレイ・スロー・記念カード）
使い方: python3 patch387.py   （ichinyan-bowl.v386.html → ichinyan-bowl.v387.html）"""
import sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / 'ichinyan-bowl.v386.html'
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / 'ichinyan-bowl.v387.html'
s = SRC.read_text(encoding='utf-8')


def once(old, new, what):
    global s
    n = s.count(old)
    if n != 1:
        sys.exit('%s: %d' % (what, n))
    s = s.replace(old, new)


# ================= CSS =================
CSS = r"""/* ---------- 第3.87版：ルートの買う画面・広告の案内・上の札・クリア画面 ---------- */
/* C1 買う前の「ルート」：暗くしない＋電球 */
html #topBtns #routeBtn.eco-lock.eco-lock{opacity:1;box-shadow:0 0 0 2px var(--rt),0 2px 0 rgba(0,0,0,.35)}
html.rtcolor #topBtns #routeBtn.eco-lock.eco-lock{box-shadow:0 0 0 2px #000,0 0 0 4px var(--rt),0 2px 0 rgba(0,0,0,.35)}
#routeBtn .rt-ic{display:inline-block;width:16px;height:16px;margin-right:2px;flex:none}
#routeBtn .rt-ic svg{display:block;width:100%;height:100%}
/* C2・C3 買う画面 */
#edDlgBtns button.eco-rec{position:relative}
#edDlgBtns .eco-rec-tag{display:inline-block;margin-right:6px;padding:1px 7px;border-radius:999px;background:#ff4fd8;color:#2a0020;font-size:.78em;font-weight:900;vertical-align:1px}
#edDlgBtns button.eco-ad{white-space:normal;line-height:1.3}
#ecoAdNote{margin:6px 0 0;font-weight:900;color:#ffe07a}
.rt-samples{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:8px 0 2px}
.rt-samples[hidden]{display:none}
.rt-samples figure{margin:0;padding:6px;border-radius:10px;background:rgba(0,0,0,.25);box-shadow:inset 0 0 0 1px rgba(255,255,255,.18)}
.rt-samples svg{display:block;width:100%;height:auto;border-radius:6px}
.rt-samples figcaption{margin-top:4px;font-size:calc(12px*var(--fs));font-weight:800;line-height:1.3}
.rt-samples figcaption small{display:block;font-weight:600;opacity:.85}
.rt-samples .rt-smp-note{grid-column:1/-1;margin:0;font-size:calc(11px*var(--fs));opacity:.8}
/* C4 ヒントを見る？（打数切れの画面） */
#hintAsk{width:100%;box-sizing:border-box;margin:2px 0 4px;padding:8px 10px;border-radius:12px;background:rgba(255,79,216,.12);box-shadow:inset 0 0 0 2px rgba(255,79,216,.55);display:grid;grid-template-columns:1fr auto auto;align-items:center;gap:6px;text-align:left}
#hintAsk[hidden]{display:none}
#hintAsk span{font-weight:800;font-size:calc(14px*var(--fs))}
#hintAsk button{min-height:40px;padding:4px 12px;font-size:calc(13px*var(--fs))}
@media (max-width:360px){#hintAsk{grid-template-columns:1fr 1fr}#hintAsk span{grid-column:1/-1}}
/* D1 上の札：パー・ハートは折り返さない。名前は1行（入らないときは字を小さく → それでもだめなら2行） */
#hud{grid-template-columns:minmax(0,1fr)}#hud>.hud-row{min-width:0}#hud>.hud-row:first-child{flex-wrap:nowrap}
#hudCourse{flex:1 1 auto;min-width:0;white-space:nowrap;overflow:hidden}
#hudCourse.hud-2l{white-space:normal;word-break:keep-all;overflow-wrap:anywhere;line-height:1.2}
#hudPar,#hpHud{flex:none;white-space:nowrap}
/* D3 クリア画面：上＝結果のまとめ・まん中＝次の面へ・下＝くわしく（スクロール）と「記録・共有」 */
#clearScreen .clr-sum{display:grid;gap:inherit;justify-items:center;flex:none}
#clearScreen .clr-sum #clearStars{width:100%}
#clearScreen .clr-sum .eco-line{margin:0}
.eco-got{white-space:nowrap;display:inline-block;margin:0 4px}
#clearScreen .clr-share{width:100%;box-sizing:border-box;display:grid;gap:6px;margin-top:4px;padding:8px 10px 10px;border-radius:12px;background:rgba(0,0,0,.18);box-shadow:inset 0 0 0 1px rgba(255,255,255,.14)}
#clearScreen .clr-share[hidden]{display:none}
#clearScreen .clr-share h3{margin:0;font-size:calc(13px*var(--fs));font-weight:800;opacity:.85;text-align:left}
@media (max-height:500px) and (min-aspect-ratio:4/3){#clearScreen .panel{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);grid-template-rows:auto minmax(0,1fr);align-items:start}#clearScreen .clr-sum{grid-column:1;grid-row:1}#clearScreen .panel>.btns{grid-column:1;grid-row:2;width:auto}#clearScreen .clr-body{grid-column:2;grid-row:1/3}}
"""
once('</style>\n\n<div id="app">', CSS + '</style>\n\n<div id="app">', 'css')

# ================= D3 クリア画面の並び =================
OLD_CLR = '''<canvas id="clrKyu" width="128" height="128" aria-hidden="true"></canvas><div class="clr-body" id="clrBody">
      <h2 id="clearTitle">カップイン！</h2>
      <div class="big" id="clearStrokes">3<small>打</small></div>
      <div class="diff" id="clearDiff">パー</div>
      <p id="clearHioLine" hidden>1打でカップイン！</p>
      <p id="clearBest"></p>
      <p class="clear-en" id="clearEndless" hidden></p>
      <p id="clearRoute" hidden></p>
      <div class="score-table" id="clearScore"></div>
      <p id="clearScoreBest"></p>
      <div class="clear-stars" id="clearStars" hidden></div>
      <p class="clear-top" id="clearTop" hidden></p>
      <p class="clear-daily" id="clearDaily" hidden></p>
      <div class="clear-reward" id="clearReward" hidden></div>
      </div>
      <div class="btns">
        <div id="edRegAsk" hidden role="dialog" aria-label="みんなの面に登録"><span>この面をみんなの面に登録しますか？</span><button id="edRegYes" type="button">登録する</button><button id="edRegNo" class="sub" type="button">しない</button></div>
        <div id="hioAsk" hidden role="dialog" aria-label="動画の保存"><span>動画を保存しますか？</span><button id="hioSaveBtn" class="sub" type="button">保存する</button><button id="hioNoBtn" class="sub" type="button">保存しない</button></div>
        <div class="rp-row" id="clrReplayRow"><button id="clrReplayBtn" class="sub" type="button">リプレイ</button><button id="clrSlowBtn" class="sub" type="button">スロー</button><button id="hioCardBtn" class="sub" type="button" hidden>記念カード</button></div>
        <button id="nextBtn" type="button">次の面へ</button>
        <button id="bossBtn" class="sub" type="button" hidden>ボスに挑戦</button>
        <button id="clearSelectBtn" class="sub" type="button">ステージ選択へ</button>
      </div>'''
NEW_CLR = '''<canvas id="clrKyu" width="128" height="128" aria-hidden="true"></canvas><div class="clr-sum" id="clrSum">
      <h2 id="clearTitle">カップイン！</h2>
      <div class="big" id="clearStrokes">3<small>打</small></div>
      <div class="diff" id="clearDiff">パー</div>
      <p id="clearHioLine" hidden>1打でカップイン！</p>
      <div class="clear-stars" id="clearStars" hidden></div>
      </div>
      <div class="btns">
        <div id="edRegAsk" hidden role="dialog" aria-label="みんなの面に登録"><span>この面をみんなの面に登録しますか？</span><button id="edRegYes" type="button">登録する</button><button id="edRegNo" class="sub" type="button">しない</button></div>
        <button id="nextBtn" type="button">次の面へ</button>
        <button id="bossBtn" class="sub" type="button" hidden>ボスに挑戦</button>
        <button id="clearSelectBtn" class="sub" type="button">ステージ選択へ</button>
      </div>
      <div class="clr-body" id="clrBody">
      <p id="clearBest"></p>
      <p class="clear-en" id="clearEndless" hidden></p>
      <p id="clearRoute" hidden></p>
      <div class="score-table" id="clearScore"></div>
      <p id="clearScoreBest"></p>
      <p class="clear-top" id="clearTop" hidden></p>
      <p class="clear-daily" id="clearDaily" hidden></p>
      <div class="clear-reward" id="clearReward" hidden></div>
      <section class="clr-share" id="clrShare" aria-label="記録・共有"><h3>記録・共有</h3>
        <div id="hioAsk" hidden role="dialog" aria-label="動画の保存"><span>動画を保存しますか？</span><button id="hioSaveBtn" class="sub" type="button">保存する</button><button id="hioNoBtn" class="sub" type="button">保存しない</button></div>
        <div class="rp-row" id="clrReplayRow"><button id="clrReplayBtn" class="sub" type="button">リプレイ</button><button id="clrSlowBtn" class="sub" type="button">スロー</button><button id="hioCardBtn" class="sub" type="button" hidden>記念カード</button></div>
      </section>
      </div>'''
once(OLD_CLR, NEW_CLR, 'clear html')
# もらったコインの行は ★ のすぐ下（まとめの中）
once('const ref = $("clearBest"); ref.parentNode.insertBefore(el, ref.nextSibling);',
     '$("clrSum").append(el);   /* 第3.87版：★ のすぐ下 */', 'eco line')
# 「記録・共有」の箱：中身（リプレイの列・動画の保存）がどれも出ないときは箱ごとかくす
once('function clrFit() {',
     'function clrShareUI() { const b = $("clrShare"); if (!b) return; const on = !$("clrReplayRow").hidden || !$("hioAsk").hidden; if (b.hidden === on) b.hidden = !on; }   // 第3.87版\n'
     'try { const mo = new MutationObserver(clrShareUI); for (const id of ["clrReplayRow", "hioAsk"]) mo.observe($(id), { attributes: true, attributeFilter: ["hidden"] }); } catch (e) {}\n'
     'function clrFit() { clrShareUI();', 'share ui')

# ================= D1 上の札 =================
once('  $("hudPar").textContent = "パー " + c.par;\n',
     '  $("hudPar").textContent = "パー " + c.par;\n  hudFit();   // 第3.87版\n', 'hudfit call')
once('// ---------- HUD ----------\nfunction updateHUD() {',
     '''// ---------- HUD ----------
// 第3.87版：ステージ名が1行に入らないときは字を小さく（もとの 72% まで）。それでも入らないときは名前の切れ目で2行。パー・ハートは折り返さない（CSS）
let HUDFIT_K = "";
function hudFit(force) {
  const el = $("hudCourse"); if (!el || $("hud").hidden) return;
  const hp = $("hpHud"), k = el.textContent + "|" + $("hud").clientWidth + "|" + (hp && !hp.hidden ? hp.textContent : "") + "|" + $("hudPar").textContent + "|" + document.documentElement.className;
  if (!force && k === HUDFIT_K) return; HUDFIT_K = k;
  el.style.fontSize = ""; el.classList.remove("hud-2l");
  if (el.scrollWidth <= el.clientWidth + 1) return;
  const base = parseFloat(getComputedStyle(el).fontSize) || 16;
  let fs = Math.max(base * 0.72, Math.floor(base * el.clientWidth / el.scrollWidth * 10) / 10);
  el.style.fontSize = fs + "px";
  for (let i = 0; i < 6 && el.scrollWidth > el.clientWidth + 1 && fs > base * 0.72; i++) { fs = Math.max(base * 0.72, fs - 0.5); el.style.fontSize = fs + "px"; }
  if (el.scrollWidth > el.clientWidth + 1) { el.style.fontSize = Math.max(base * 0.8, fs) + "px"; el.classList.add("hud-2l"); }
}
try { const ro = new ResizeObserver(() => hudFit()); ro.observe($("hud")); } catch (e) {}
try { const mo = new MutationObserver(() => hudFit()); mo.observe($("hud"), { subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ["hidden"] }); mo.observe(document.documentElement, { attributes: true, attributeFilter: ["class", "lang"] }); } catch (e) {}
function updateHUD() {''', 'hudfit fn')

# ================= D2 2面：ゲージのお手本と「ゲージで強さを決めよう」を1つに =================
once('  if (RP.tut) tutMark(RP.tut);\n',
     '  if (RP.tut) tutMark(RP.tut);\n'
     '  if (RP.tut === "gauge") { try { const sl = spotLoad(); sl.done.gauge = 1; sl.pend = sl.pend.filter(x => x !== "gauge"); spotSave(); } catch (e) {} }   // 第3.87版：お手本を見たら「ゲージで強さを決めよう」は出さない（1つにまとめた）\n', 'gauge merge')
once('$("replayLayer").addEventListener("pointerdown", e => { e.preventDefault(); stopReplay(); });',
     'let TUT_GUARD = 0;   // 第3.87版：お手本（技の説明）を閉じたタップで引っぱりが始まらないように、閉じてから 0.4 秒は引っぱらない\n'
     '$("replayLayer").addEventListener("pointerdown", e => { e.preventDefault(); if (!$("tutCard").hidden) TUT_GUARD = performance.now() + 400; stopReplay(); });', 'tut guard')
once('stage.addEventListener("pointerdown", e => {\n',
     'stage.addEventListener("pointerdown", e => { if (e.target === canvas && performance.now() < TUT_GUARD) { e.preventDefault(); e.stopImmediatePropagation(); } }, true);   // 第3.87版\n'
     'stage.addEventListener("pointerdown", e => {\n', 'tut guard2')

# ================= C1 ルートボタンの電球 =================
once('  b.classList.toggle("eco-lock", lv === 0); b.classList.toggle("eco-line1", lv === 1);\n',
     '  b.classList.toggle("eco-lock", lv === 0); b.classList.toggle("eco-line1", lv === 1);\n'
     '  { let ic = b.querySelector(".rt-ic"); if (lv === 0 && !ic) { ic = document.createElement("span"); ic.className = "rt-ic"; ic.setAttribute("aria-hidden", "true"); ic.innerHTML = RT_BULB; b.prepend(ic); } else if (lv !== 0 && ic) ic.remove(); }   // 第3.87版：買う前は電球（ヒント）の印\n'
     '  b.setAttribute("aria-label", lv === 0 ? "ルート（ヒントを見る）" : "ルート");\n', 'bulb')

# ================= C2・C3 買う画面 =================
OLD_TAP_START = 'function ecoRouteTap() {\n  if (!ECO || !G.stage || !curRoute()) return false;'
i = s.index(OLD_TAP_START); j = s.index('let ECO_RB = "";', i)
NEW_TAP = r'''// 第3.87版：電球の印（買う前の「ルート」）
const RT_BULB = '<svg viewBox="0 0 24 24"><path d="M12 2.5a6.5 6.5 0 0 0-3.9 11.7c.6.5.9 1.1.9 1.8V17h6v-1c0-.7.3-1.3.9-1.8A6.5 6.5 0 0 0 12 2.5Z" fill="#ffd23f" stroke="#5a3a00" stroke-width="1.4" stroke-linejoin="round"/><path d="M9.5 19.5h5M10.3 21.6h3.4" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><path d="M10 9.5c.4-1.2 1.2-1.9 2.4-2.1" stroke="#fff" stroke-width="1.4" stroke-linecap="round" fill="none"/></svg>';
// 第3.87版：買う画面の見本の絵（ほかの面とは関係のない形の絵。答えは出ない）。B（安いヒントと高いヒントの中身）が決まるまで出さない
const RT_SAMPLE_ON = false;
function rtSampleOn() { return RT_SAMPLE_ON || window.__kyuRtSample === true; }
function rtSampleSvg(full) {
  const wall = '<rect x="4" y="4" width="112" height="72" rx="6" fill="#3f8f4a" stroke="#c0392b" stroke-width="4"/><rect x="62" y="4" width="8" height="40" fill="#c0392b"/>';
  const ball = '<circle cx="22" cy="62" r="6" fill="#fff4c8" stroke="#5a3a00" stroke-width="1.5"/>', cup = '<circle cx="98" cy="18" r="6" fill="#111" stroke="#fff" stroke-width="1.5"/>', en = '<circle cx="44" cy="22" r="6" fill="#e8392e" stroke="#fff" stroke-width="1.5"/>';
  if (!full) return '<svg viewBox="0 0 120 80" role="img" aria-label="見本：最初の一手">' + wall + en + cup + ball + '<path d="M22 62 L60 30" stroke="#ff4fd8" stroke-width="3.5" stroke-linecap="round" stroke-dasharray="1 6"/><circle cx="60" cy="30" r="4" fill="#ff4fd8"/><text x="66" y="62" font-size="16" font-weight="900" fill="#fff">？</text></svg>';
  return '<svg viewBox="0 0 120 80" role="img" aria-label="見本：お手本ぜんぶ">' + wall + en + cup + ball + '<path d="M22 62 L60 30 L82 52 L98 18" stroke="#ff4fd8" stroke-width="3.5" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1 6"/><circle cx="82" cy="52" r="5" fill="#fff" fill-opacity=".55"/><rect x="6" y="66" width="62" height="11" rx="3" fill="rgba(0,0,0,.6)"/><text x="9" y="75" font-size="8" font-weight="800" fill="#fff">強さ52% ころがし</text></svg>';
}
function rtSamples() {
  const w = document.createElement("div"); w.className = "rt-samples"; w.id = "rtSamples"; w.hidden = !rtSampleOn();
  w.innerHTML = '<figure><div>' + rtSampleSvg(false) + '</div><figcaption>最初の一手<small>向きと、さいしょに当たる所まで</small></figcaption></figure>'
    + '<figure><div>' + rtSampleSvg(true) + '</div><figcaption>お手本ぜんぶ<small>線・ゴースト・強さ・打ち方</small></figcaption></figure>'
    + '<p class="rt-smp-note">絵は見本です（この面の答えではありません）</p>';
  return w;
}
// 遊んでいる面で「ルート」を押したとき（アプリ）。true＝ここで受けた（ふつうの切りかえはしない）
// 第3.87版：同じ種類のアイテムを持っていればアイテムを先に「おすすめ」。広告は、どちらかが買えなくて、きょうの残りがあれば出す。
//   見おわったら（見られなかったときも）この画面にもどる（note＝もどったときの一言）。勝手には買わない
function ecoRouteTap(note) {
  if (!ECO || !G.stage || !curRoute()) return false;
  const id = G.stage.id, lv = ecoRouteLv(G.stage, G.courseIndex);
  if (lv >= 2 || (lv === 1 && !G.showRoute)) return false;
  const c = ecoCoin(), b = [], pl = ECO_N.routeLine, pf = ecoRoutePrice(id, 2), it = ecoItemN("it"), il = ecoItemN("il");
  const recIt = it > 0, recIl = !recIt && il > 0 && lv === 0, hasRec = recIt || recIl;
  if (it > 0) b.push(["全部表示のアイテムを使う（のこり" + it + "）", () => ecoRouteItem(id, "it"), "eco-item-use eco-rec"]);
  if (il > 0 && lv === 0) b.push(["線だけのアイテムを使う（のこり" + il + "）", () => ecoRouteItem(id, "il"), (recIl ? "" : "sub ") + "eco-item-use" + (recIl ? " eco-rec" : "")]);
  if (lv === 0) b.push([pl + "コイン：線とゴースト", c >= pl ? () => ecoRouteBuy(id, 1) : null, "sub" + (c >= pl ? "" : " eco-short")]);
  b.push([pf + "コイン：" + (lv === 1 ? "打ち方も見る" : "全部（線・ゴースト・打ち方）"), c >= pf ? () => ecoRouteBuy(id, 2) : null, c >= pf && !hasRec ? "" : "sub" + (c >= pf ? "" : " eco-short")]);
  if (lv === 1) b.push(["線をかくす", () => setShowRoute(false), "sub"]);
  const adLeft = ecoAdLeft(), need = lv === 0 && c < pl ? pl - c : c < pf ? pf - c : 0;
  if (need > 0 && adLeft > 0 && ecoAdsOk()) b.push([(lv === 0 && c >= pl ? "「全部」まで " : "") + "あと" + need + "コイン。広告を見て +" + ECO_N.ad + "（きょう あと" + adLeft + "回）",
    () => { const c0 = ecoCoin(); ecoReward().then(r => { const got = ecoCoin() - c0; ecoRouteTap(r && r.ok && got > 0 ? "+" + got + "コイン もらったよ（いま " + ecoCoin() + "コイン）" : r && r.why === "skip" ? "最後まで見なかったので、コインはそのまま" : "いまは広告を見られません。コインはそのまま"); }); }, "sub eco-ad"]);
  b.push(["やめる", null, "sub", true]);   // 第3.39版：Android の戻るボタンはこれだけを押す（前は「線だけ」を買ってしまった）
  edDialog(lv === 0 ? "この面のルート" : "打ち方も見る", (lv === 0 ? "ホールインワンのルートの線と、ころがるお手本ゴースト。買うと、この面でずっと見られる。" : "お手本の引っぱる向き・強さ・スピンとカーブ・技の文字と、おやつを使う所も出る。") + "（いま " + c + "コイン）", b);
  { const p = document.createElement("p"); p.id = "ecoItemLine"; p.className = "eco-item-line"; p.textContent = "アイテム：全部表示 " + it + "こ・線だけ " + il + "こ"; $("edDlgBody").append(p); }   // 第3.41版：アイテムの数
  if (note) { const p = document.createElement("p"); p.id = "ecoAdNote"; p.setAttribute("role", "status"); p.textContent = note; $("edDlgBody").append(p); }
  if (lv === 0) $("edDlgBody").append(rtSamples());
  for (const x of $("edDlgBtns").querySelectorAll(".eco-short")) x.disabled = true;
  for (const x of $("edDlgBtns").querySelectorAll(".eco-rec")) x.prepend(Object.assign(document.createElement("span"), { className: "eco-rec-tag", textContent: "おすすめ" }));
  return true;
}
// 第3.87版：同じ面で打数切れが2回目のとき、1回だけ「ヒントを見る？」。断ったらその面では二度と出さない（端末に保存）。広告は勝手に流さない
const HINT_ASK_KEY = "ichinyan-bowl-hintask";
function hintAskLoad() { try { const v = JSON.parse(Store.getItem(HINT_ASK_KEY) || "{}"); return v && typeof v === "object" && !Array.isArray(v) ? v : {}; } catch (e) { return {}; } }
function hintAskSave(m) { try { Store.setItem(HINT_ASK_KEY, JSON.stringify(m)); } catch (e) {} }
function hintAskMiss() {
  const box = $("hintAsk"); if (box) box.hidden = true;
  if (!ECO || SANDBOX || !(G.courseIndex >= 0) || !G.stage || !G.stage.id || ECO_FREE.has(G.stage.id)) return false;
  const id = G.stage.id, rt = HIO_ROUTES[id]; if (!rt || !techOk(rt.c) || ecoRouteLv(G.stage, G.courseIndex) >= 2) return false;
  const m = hintAskLoad(), v = m[id];
  if (v === "x" || v === "y") return false;
  const n = (Number.isFinite(v) ? v : 0) + 1; m[id] = n >= 2 ? "y" : n; hintAskSave(m);
  if (n < 2 || !box) return false;
  box.hidden = false; return true;
}
function hintAskAnswer(yes) {
  const box = $("hintAsk"); if (box) box.hidden = true;
  if (G.stage && G.stage.id) { const m = hintAskLoad(); m[G.stage.id] = "x"; hintAskSave(m); }
  if (yes && G.stage) { G.hintOpen = G.stage.id; $("retryBtn").click(); }
}
'''
s = s[:i] + NEW_TAP + s[j:]
# 打数切れの画面に「ヒントを見る？」
once('''      <p id="missMsg">のこり打数が 0 になりました。<br>この面を最初からやり直せます。</p>
      <div class="btns">''', '''      <p id="missMsg">のこり打数が 0 になりました。<br>この面を最初からやり直せます。</p>
      <div id="hintAsk" hidden role="group" aria-label="ヒント"><span>ヒントを見る？</span><button id="hintYesBtn" class="sub" type="button">見てみる</button><button id="hintNoBtn" class="sub" type="button">いまはいい</button></div>
      <div class="btns">''', 'hint html')
once('function showMiss() { if (G.courseIndex === -6) return enMiss(); enMissReset(); if (ECO) ecoMiss();',
     'function showMiss() { if (G.courseIndex === -6) return enMiss(); enMissReset(); if (ECO) { ecoMiss(); hintAskMiss(); }', 'miss hook')
once('$("missSelectBtn").addEventListener("click", () => backFromPlay());',
     '$("missSelectBtn").addEventListener("click", () => backFromPlay());\n'
     '$("hintYesBtn").addEventListener("click", () => hintAskAnswer(true)); $("hintNoBtn").addEventListener("click", () => hintAskAnswer(false));   // 第3.87版', 'hint btns')
# やり直して打てるようになったら、ルートの画面を開く（買うかどうかは自分で決める）
once('function spotPlayTick() {\n',
     'function spotPlayTick() {\n'
     '  if (G.hintOpen && G.stage && G.hintOpen !== G.stage.id) G.hintOpen = false;\n  if (G.hintOpen && ECO && G.screen === "play" && G.phase === "aim" && !RP.on && !TR.on && !SPOT.on && canAim() && $("edDialog").hidden) { G.hintOpen = false; if (curRoute() && ecoRouteTap()) return true; }   // 第3.87版\n', 'hint open')

# ================= 英語 =================
once('"この面のルート": "Route for this stage",',
     '"この面のルート": "Route for this stage", "おすすめ": "Pick", "ヒントを見る？": "Want a hint?", "見てみる": "Show me", "いまはいい": "Not now", "記録・共有": "Records & sharing", "ルート（ヒントを見る）": "Route (see a hint)", '
     '"最後まで見なかったので、コインはそのまま": "You didn\u2019t watch to the end, so your coins stay the same", "いまは広告を見られません。コインはそのまま": "Ads aren\u2019t available right now. Your coins stay the same", '
     '"最初の一手": "First move", "向きと、さいしょに当たる所まで": "Direction up to the first hit", "お手本ぜんぶ": "Full demo", "線・ゴースト・強さ・打ち方": "Line, ghost, power and shot", "絵は見本です（この面の答えではありません）": "Sample pictures (not this stage\u2019s answer)",   // 第3.87版', 'en dict')
once('[/^全部表示のアイテムを使う（のこり(\\d+)）$/,',
     '[/^あと(\\d+)コイン。広告を見て \\+(\\d+)（きょう あと(\\d+)回）$/, m => m[1] + " more coins. Watch an ad: +" + m[2] + " (" + m[3] + " left today)"], [/^「全部」まで あと(\\d+)コイン。広告を見て \\+(\\d+)（きょう あと(\\d+)回）$/, m => m[1] + " more coins for All. Watch an ad: +" + m[2] + " (" + m[3] + " left today)"], [/^\\+(\\d+)コイン もらったよ（いま (\\d+)コイン）$/, m => "+" + m[1] + " coins! (now " + m[2] + ")"],   // 第3.87版\n  [/^全部表示のアイテムを使う（のこり(\\d+)）$/,', 'en re')

# ================= B の見本（確認版だけ：window.__kyuRtCheapLen があるときだけ。ふつうの版では何も変わらない） =================
once('function drawRoute(fam) {',
     '// 第3.87版：B（安いヒント「最初の一手」）の見本。確認版のページが window.__kyuRtCheapLen（面ごとの見せる長さ）を入れたときだけ、線だけ（5）の表示を「さいしょに当たる所まで」に切る\n'
     'function rtCheapOn() { try { const t = window.__kyuRtCheapLen; return !!t && routeLv() === 1 && !!G.stage && t[G.stage.id] > 0; } catch (e) { return false; } }\n'
     'function rtCheapPts(rt) {\n'
     '  if (!rtCheapOn()) return rt.pts; const lim = window.__kyuRtCheapLen[G.stage.id], P = rt.pts, out = [P[0]]; let d = 0;\n'
     '  for (let k = 1; k < P.length; k++) { const a = P[k - 1], b = P[k], sg = Math.hypot(b[0] - a[0], b[1] - a[1]); if (d + sg >= lim) { const t = sg ? (lim - d) / sg : 0; out.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]); break; } d += sg; out.push(b); }\n'
     '  return out;\n'
     '}\n'
     'function drawRoute(fam) {', 'cheap fn')
once('  const rt = curRoute(), pts = rt.pts;\n  ctx.save(); ctx.lineCap = "round"; ctx.lineJoin = "round";\n  const P = pts.map',
     '  const rt = curRoute(), pts = rtCheapPts(rt);\n  ctx.save(); ctx.lineCap = "round"; ctx.lineJoin = "round";\n  const P = pts.map', 'cheap pts')
once('  drawRouteAngle(fam, rt);   // 第3.41版', '  if (!rtCheapOn()) drawRouteAngle(fam, rt);   // 第3.41版', 'cheap angle')
once('  G.rgShown = null; G.rgArrow = null;\n  if (!rgVisible()) return;', '  G.rgShown = null; G.rgArrow = null;\n  if (!rgVisible() || rtCheapOn()) return;', 'cheap ghost')

OUT.write_text(s, encoding='utf-8')
print('ok', OUT, len(s))
