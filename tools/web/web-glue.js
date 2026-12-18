/* キュッポケ Web 版（GitHub Pages）だけの部品。ゲームの中身（遊び・見た目）は変えない。
 * 1) 引き継ぎコード（KQ2）をブラウザでも使えるように、端末の localStorage を アプリの保存（APP.store）と同じ形で渡す（window.__kyuWebXfer）
 *    カレンダーの予定（ichinyan-bowl-cal）はゲーム側（transfer.js の XF_LOCAL）が出さない・入れない・消さない
 * 2) キュッポ工房キット：帯はホームの下（カレンダーのカードとタブの間 #other-games-slot）。右下の刻印は出さない（どの画面も右下にタブやボタンがあるため）
 *    ?tutorial=1 → オープニングをとばして 1面の「お手本」（ころがしの説明）を最初に出す
 *    キュッポの一言は2か所だけ：?tutorial=1 のお手本・この Web 版で1面をクリアしてホームにもどったとき（引き継ぎの場所・1回。第3.73版：お手本に重ねない）
 * キットが読めなくても（オフライン・読みこみ失敗）ゲームは今までどおり動く */
(function () {
  'use strict';
  var W = window, D = document;

  /* 1) 引き継ぎの localStorage の窓口（window.__kyuWebXfer）は、ゲームより先に要るので head の web-head.html に置いた */
  function ls() { try { return W.localStorage; } catch (e) { return null; } }

  /* ---------- 2) キュッポ工房キット ---------- */
  var K = W.KyuppoBrand = W.KyuppoBrand || {};
  K.id = 'kyuppoke';
  K.noStamp = true;
  function game() { try { var g = W.__game; return g && g.G ? g : null; } catch (e) { return null; } }
  function isEn() { return D.documentElement.getAttribute('data-lang') === 'en'; }
  function kyuSay(t, o) { try { var k = W.KyuppoBrand; if (k && k.say && t && !isEn()) k.say(t, o); } catch (e) {} }
  function shown(id) { var e = D.getElementById(id); return !!e && !e.hidden && e.getClientRects().length > 0; }

  // 遊んでいる最中（打つ・お手本・オープニング・面づくり）は「遊び中」。帯はホームの中なので、ホーム以外では出ない
  var CALM = { home: 1, select: 1, list: 1, cal: 1, mine: 1, shared: 1 };
  var TUT_REQ = /[?&]tutorial=1(&|$)/.test(location.search);
  var tut = { busy: false, done: false };

  function tutReady(g) {
    var G = g.G;
    try { return G.screen === 'play' && G.phase !== 'intro' && !(g.TR && g.TR.on) && g.canAim(); } catch (e) { return false; }
  }
  function openTutorial() {
    if (tut.busy || tut.done) return;
    var g = game();
    if (!g) { setTimeout(openTutorial, 150); return; }
    tut.busy = true;
    try {
      if (g.G.screen === 'title') g.goHome();            // オープニングはとばす
      if (g.G.screen !== 'play') { if (g.trStart) g.trStart(); g.playCourse(0); }
      g.G.tutArm = false;                                 // ふだんの「初めてのときだけ」はこちらで出す
    } catch (e) { tut.busy = false; return; }
    var n = 0;
    (function wait() {
      var g2 = game();
      if (g2 && tutReady(g2)) {
        try { if (D.getElementById('tutCard').hidden) g2.showTut(true); } catch (e) {}
        tut.busy = false; tut.done = true;
        kyuSay('お手本を見たら、指で引っぱって はなすと ころりん！', { ms: 5000 });   // 下（お手本のカードは上）
        return;
      }
      if (n++ < 120) setTimeout(wait, 100); else tut.busy = false;
    })();
  }
  K.onTutorial = openTutorial;
  if (TUT_REQ) W.addEventListener('load', function () { setTimeout(function () { if (!W.KyuppoBrand || !W.KyuppoBrand.ready) openTutorial(); }, 0); });

  // 引き継ぎの場所を教える一言（この Web 版で1回）。第3.73版：初めて開いたときに出すと 1面のお手本（「① ひっぱって 向きを決める」）に重なるので、
  //   1面をクリアして（記録が1つできて）ホームにもどったときに出す。ホームを出たら（遊び始めたら）すぐ消す
  var HELLO = 'kyuppo:web-hello';
  var helloUp = false;
  function helloOnce(g) {
    var s = ls(); if (!s) return;
    try { if (s.getItem(HELLO)) return; } catch (e) { return; }
    if (TUT_REQ) return;
    var POPS = ['lbPop', 'pbPop', 'gdGift', 'shibaTut', 'edDialog', 'skinPicker', 'spotLayer'];
    for (var i = 0; i < POPS.length; i++) if (shown(POPS[i])) return;   // ほかの案内が出ている間は待つ
    var has = false; try { var st = g.save().stages; for (var k in st) if (st[k] && st[k].best) { has = true; break; } } catch (e) {}
    if (!has) return;   // まだ1面もクリアしていない：お手本・1面が先（記録ができてから）
    try { s.setItem(HELLO, '1'); } catch (e) {}
    kyuSay('記録の引き継ぎは「きせかえ」の中にあるよ', { pos: 'top', ms: 5500 });
    helloUp = true;
  }
  function helloHush() { if (!helloUp) return; helloUp = false; try { var k = W.KyuppoBrand; if (k && k.hush) k.hush(); } catch (e) {} }

  var homeSince = 0;
  setInterval(function () {
    var g = game(); if (!g) return;
    var sc = g.G.screen, k = W.KyuppoBrand;
    if (k && k.setPlaying) k.setPlaying(!CALM[sc]);
    if (sc === 'home') { if (!homeSince) homeSince = Date.now(); else if (Date.now() - homeSince > 1200) helloOnce(g); }
    else { homeSince = 0; helloHush(); }   // ホームを出たら一言は消す（遊びの画面に残さない）
  }, 400);
})();
