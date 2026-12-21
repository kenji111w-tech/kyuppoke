#!/usr/bin/env python3
"""キュッポケ 第3.74版：看板ゲーム化レビュー 7・8 の確かめ（docs/flagship-review.md）。
サーバーは自分で立てる（test_web.py と同じ形）。キュッポ工房キットは手元のもの（kyuppo_kit_pw.py）。
使い方: python3 tests/test_web_flag2.py

確かめること
  7 れんぞくチャレンジ
     10面クリアの前はボタンが鍵（タップで「10面クリアで遊べるよ」）
     はじめて入ると一言・スタート → G.courseIndex = -6・名札「れんぞく 1面目」と ♥ の一言・HUD に ♥♥♥・「やり直す」は出ない
     ルートどおりの1打（ホールインワン）でクリア → 1面・HIO 1・3点（+2）・面の記録（ベスト・HIO・ハイスコア）は変わらない・記念カードは出さない
     次の面へ → 別の面。2打でクリア → 2面。打数切れ → ♥ −1「次の面へ」。5面目はたおしたボス（BGM はボス・空はボスの空）
     ♥ 0 →「けっかを見る」→ けっか（2面・4点・ベスト更新！）・けっかの画像（1080×1350 PNG）
     記録：ichinyan-bowl-endless-v1 に best { s:4, n:2, hio:1 }・runs。面の記録・カレンダー・ゴースト・ミッション・きろく・きょうの1面・コインは前と同じ
     2回目：一言なし・ホームへ（とちゅう）＝ けっか（ベストは下がらない）
     引き継ぎコードのキー（xfKeys）とキュッポ工房の KW1（KyuppoBrand.records.isGameKey）に入る
     おと OFF では鳴らさない・「動きを少なく」では ♥ の字の動きなし
     3つの画面の大きさ（320x568・375x667・390x844）：ボタン・画面・クリア／打数切れの1行がはみ出さない・1文字だけの行がない
  8 空の進み
     1〜10 ひる（そのまま）・11〜20 ゆうやけ・21〜30 よる・31〜40 あさやけ・41〜 ひる、ボスはボスの空、試し打ち・じぶんの面は変えない
     名札の空の名前・実際の画面の空の色が変わる（台のマスは同じ色）
     見やすさ：どのきせかえ・どの空でも、台の上の面の色と空のコントラストが もとの 0.9 倍（1.6 をこえる分は 1.6）より下がらない・
       浮かぶ字（白＋黒ふち）は空の上で 4.5 以上・ルート線（見やすい色＝黄＋黒ふち）は 3 以上。夜や部屋のきせかえは変え幅が小さい
"""
import functools, http.server, os, pathlib, socketserver, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kyuppo_kit_pw as KIT
from playwright.sync_api import sync_playwright

REPO = pathlib.Path(__file__).resolve().parent.parent
SERVE = REPO.parent
URLPATH = os.environ.get('FLAG2_URLPATH', REPO.name + '/')

fails = []
def ok(cond, msg, info=''):
    print(('  OK  ' if cond else '  NG  ') + msg + (('  … ' + str(info)[:300]) if info and not cond else ''), flush=True)
    if not cond: fails.append(msg)

class Q(http.server.SimpleHTTPRequestHandler):
    extensions_map = dict(http.server.SimpleHTTPRequestHandler.extensions_map, **{'.webmanifest': 'application/manifest+json', '.html': 'text/html; charset=utf-8'})
    def log_message(self, *a): pass
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store'); super().end_headers()
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(SERVE)))
srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/%s' % (srv.server_address[1], URLPATH)


def open_page(b, w=390, h=844, motion=None):
    kw = dict(viewport={'width': w, 'height': h}, has_touch=True, is_mobile=True, locale='ja-JP', timezone_id='Asia/Tokyo')
    if motion: kw['reduced_motion'] = motion
    ctx = b.new_context(**kw)
    ctx.route('https://fonts.googleapis.com/**', lambda r: r.fulfill(status=200, content_type='text/css', body=''))
    ctx.route('https://fonts.gstatic.com/**', lambda r: r.fulfill(status=404, body=''))
    ctx.route(KIT.PATTERN, KIT._sync_handler)
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' and 'fonts.gstatic' not in ((m.location or {}).get('url', '')) else None)
    pg.goto(BASE, wait_until='load')
    pg.wait_for_function('()=>window.__game&&window.__game.G', timeout=20000)
    pg.wait_for_timeout(500)
    pg.evaluate("()=>{ try{ __game.setSound(false); __game.setBgm(false); }catch(e){} }")
    return ctx, pg, errs


def to_home(pg):
    if pg.evaluate('__game.G.screen') == 'title':
        pg.mouse.click(pg.viewport_size['width'] / 2, pg.viewport_size['height'] * 0.35)
    pg.wait_for_function("()=>__game.G.screen==='home'", timeout=8000)
    pg.wait_for_timeout(400)


def close_pops(pg):
    pg.evaluate("()=>{ for (const id of ['lbPop','pbPop','gdGift']) { const e=document.getElementById(id); if (e) e.hidden=true; } try{ __game.closeShibaTut(); }catch(e){} }")


def wait_ready(pg, t=15000):
    pg.wait_for_function("()=>{ const g=__game,G=g.G; return G.screen==='play' && G.phase!=='intro' && !(g.TR&&g.TR.on) && g.canAim(); }", timeout=t)


def start(pg, i, boss=False):
    """面を始める（loadCourse・名札は待つ）"""
    pg.evaluate("([i,b])=>{ if (b) __game.playBoss(i); else __game.loadCourse(i); }", [i, boss])
    wait_ready(pg); pg.wait_for_timeout(150)


def start_ui(pg, i):
    """ボタンから始めたのと同じ（お手本・スポットライトが出たら閉じる）"""
    pg.evaluate("(i)=>__game.playCourse(i)", i)
    for _ in range(80):
        st = pg.evaluate("()=>{const g=__game,G=g.G; return [G.screen, !document.getElementById('tutCard').hidden, g.canAim()]}")
        if st[1]: pg.locator('#replayLayer').dispatch_event('pointerdown'); pg.wait_for_timeout(250)
        close_pops(pg)
        pg.evaluate("()=>{ try{ __game.closeZoomTut&&__game.closeZoomTut(); }catch(e){} const l=document.getElementById('spotLayer'); if (l && !l.hidden) { const b=l.querySelector('button'); if (b) b.click(); } }")
        if st[0] == 'play' and st[2]: break
        pg.wait_for_timeout(200)
    wait_ready(pg); pg.wait_for_timeout(200)


def route_shot(pg):
    pg.evaluate("()=>{ const g=__game,G=g.G, rt=g.HIO_ROUTES[G.stage.id], a=rt.a*Math.PI/180; g.shoot({x:Math.cos(a),y:Math.sin(a)}, rt.p, g.routeOpts(rt.c)); }")


WATCH = """()=>{ window.__w = { texts: [], hurt: false, shake: 0, stop: 0, overlap: [] }; const seen = new Set();
  (function f(){ try { const g=__game, G=g.G;
    for (const t of G.texts) if (!seen.has(t.text)) { seen.add(t.text); __w.texts.push(t.text); }
    for (const e of G.enemies||[]) if (e.hurtT > 0) __w.hurt = true;
    __w.shake = Math.max(__w.shake, G.shake||0); if (G.hitstop > 0.01) __w.stop++;
    const R = g.textRects(), P = R.filter(r => r.text === 'ポケットが開いた！'), N = R.filter(r => /^(ナイス|グッド|すごい|サイコー|ゴッド)！$/.test(r.text));
    for (const p of P) for (const n of N) if (p.x0 < n.x1 && p.x1 > n.x0 && p.y0 < n.y1 && p.y1 > n.y0) __w.overlap.push([p, n]);
  } catch(e) { __w.err = String(e); } requestAnimationFrame(f); })(); }"""

ORPHAN_JS = """(sel) => { const bad = [];
  document.querySelectorAll(sel).forEach(el => {
    const cs = getComputedStyle(el); if (cs.display === 'none' || cs.visibility === 'hidden' || !el.getClientRects().length) return;
    const tw = document.createTreeWalker(el, NodeFilter.SHOW_TEXT); let n;
    while ((n = tw.nextNode())) { const s = n.nodeValue, i = s.trimEnd().length - 1; if (i < 1 || !n.parentElement.getClientRects().length) continue;
      const r = document.createRange(); r.setStart(n, i); r.setEnd(n, i + 1); const a = r.getBoundingClientRect(); r.setStart(n, i - 1); r.setEnd(n, i); const b = r.getBoundingClientRect();
      if (a.width && b.width && a.top > b.top + 2) bad.push((el.id || el.className || el.tagName) + '：…' + s.trim().slice(-8)); }
    const q = el.getBoundingClientRect(); if (q.right > innerWidth + 0.5 || q.left < -0.5) bad.push('はみ出し ' + (el.id || el.tagName));
  }); return bad; }"""

SAVE_KEY = 'ichinyan-bowl-save-v3'
REC_KEYS = ['ichinyan-bowl-save-v3', 'ichinyan-bowl-playlog', 'ichinyan-bowl-ghost', 'ichinyan-bowl-mission-v1', 'ichinyan-bowl-kuru', 'ichinyan-bowl-daily-v1', 'ichinyan-bowl-wallet', 'ichinyan-bowl-sharedbest-v1', 'ichinyan-bowl-cal']
SIZES = [(320, 568), (375, 667), (390, 844)]
SEED = """()=>{ const g=__game, S=g.save().stages; for (let i=0;i<30;i++) S[g.STAGES[i].id]={best:3,rev:i<20?10:1,hio:false,bestScore:100}; S[g.BOSS_STAGES[0].id]={best:2,rev:1,hio:false,bestScore:150}; }"""


def lum(c):
    def ch(v):
        v = v / 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(c[0]) + 0.7152 * ch(c[1]) + 0.0722 * ch(c[2])


def cr(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def hx(h):
    h = h.lstrip('#')
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def recs(pg):
    return pg.evaluate("(ks)=>{ const o={}; for (const k of ks) { let v=localStorage.getItem(k); if (k==='ichinyan-bowl-save-v3' && v) { try { v=JSON.stringify(JSON.parse(v).stages); } catch(e){} } o[k]=v; } return o; }", REC_KEYS)


def en_rec(pg):
    return pg.evaluate("()=>JSON.parse(localStorage.getItem('ichinyan-bowl-endless-v1')||'null')")


def wait_en_ready(pg, t=15000):
    pg.wait_for_function("()=>{ const g=__game,G=g.G; return G.screen==='play' && G.courseIndex===-6 && G.phase!=='intro' && !(g.TR&&g.TR.on) && g.canAim(); }", timeout=t)
    pg.wait_for_timeout(150)


def miss(pg):
    pg.evaluate("()=>__game.showMiss()"); pg.wait_for_timeout(200)


with sync_playwright() as p:
    b = p.chromium.launch()

    # ---------------- 7：れんぞくチャレンジの流れ ----------------
    print('[7 れんぞくチャレンジ：鍵]')
    ctx, pg, errs = open_page(b)
    to_home(pg); close_pops(pg)
    pg.evaluate("()=>__game.goSelect()"); pg.wait_for_timeout(300); close_pops(pg)
    lk = pg.evaluate("()=>{ const b=document.getElementById('enBtn'); return [b.classList.contains('feat-lock'), b.getAttribute('aria-disabled'), document.getElementById('enBtnSub').textContent]; }")
    ok(lk[0] and lk[1] == 'true' and '10面クリア' in lk[2], '記録なし：れんぞくチャレンジのボタンは鍵（10面クリアで遊べるよ）', lk)
    pg.evaluate("()=>document.getElementById('enBtn').click()"); pg.wait_for_timeout(200)
    ok(pg.evaluate("__game.G.screen") == 'select' and '10面クリア' in pg.evaluate("document.getElementById('edToast').textContent"), '鍵のボタンをタップ：画面は変わらず「10面クリアで遊べるよ」')

    print('[7 れんぞくチャレンジ：1回目]')
    pg.evaluate(SEED); pg.evaluate("()=>__game.writeSave ? __game.writeSave() : localStorage.setItem('ichinyan-bowl-save-v3', JSON.stringify(__game.save()))")
    pg.evaluate("()=>__game.goSelect()"); pg.wait_for_timeout(300); close_pops(pg)
    ok(not pg.evaluate("document.getElementById('enBtn').classList.contains('feat-lock')") and 'ランダムに面が続く' == pg.evaluate("document.getElementById('enBtnSub').textContent"), '30面クリア：ボタンが開く')
    before = recs(pg)
    sel_before = pg.evaluate("()=>JSON.stringify(__game.save().stages)")
    pg.evaluate("()=>{ __game.ENDL.rnd = () => 0; }")   # いつも候補の最初（前のほうの面から順に）
    pg.click('#enBtn'); pg.wait_for_timeout(300)
    ok(pg.evaluate("__game.G.screen") == 'endless' and pg.is_visible('#enTut') and 'はじめての人へ' in pg.inner_text('#enTut'), 'はじめて入ると一言（はじめての人へ…）')
    ok(pg.is_visible('#enPlay') and pg.inner_text('#enPlay') == 'スタート' and 'まだ記録なし' in pg.inner_text('#enMe'), 'スタートのボタン・ベストはまだなし')
    pg.click('#enPlay'); pg.wait_for_timeout(150)
    intro = pg.evaluate("()=>[document.getElementById('introLabel').textContent, document.getElementById('introPar').textContent, document.getElementById('introHint').hidden, document.getElementById('introHint').textContent]")
    ok(intro[0] == 'れんぞく 1面目' and '♥♥♥' in intro[1] and not intro[2] and '♥ は3つ' in intro[3], '名札：れんぞく 1面目・♥♥♥・はじめての一言', intro)
    wait_en_ready(pg)
    st = pg.evaluate("()=>{ const g=__game,G=g.G; return [G.courseIndex, G.stage.id, document.getElementById('hudCourse').textContent, document.getElementById('retryNowBtn').hidden, g.ENDL.hearts]; }")
    ok(st[0] == -6 and st[1] == 'n001' and 'れんぞく 1面目' in st[2] and '♥♥♥' in st[2], 'HUD に れんぞく 1面目 と ♥♥♥', st)
    ok(st[3], '遊び中の「やり直す」は出ない（打数切れを打ち消せない）', st)
    route_shot(pg)
    pg.wait_for_function("()=>__game.G.screen==='clear'", timeout=30000); pg.wait_for_timeout(300)
    c1 = pg.evaluate("()=>{ const g=__game, $=id=>document.getElementById(id); return { n:g.ENDL.n, hio:g.ENDL.hio, t:$('clearTitle').textContent, best:$('clearBest').textContent, en:$('clearEndless').hidden?null:$('clearEndless').textContent, next:!$('nextBtn').hidden, back:$('clearSelectBtn').textContent, card:!$('hioCardBtn').hidden, stars:!$('clearStars').hidden, score:!$('clearScore').hidden, ask:!$('hioAsk').hidden }; }")
    ok(c1['n'] == 1 and c1['hio'] == 1 and c1['t'] == 'ホールインワン！' and c1['best'] == 'れんぞく 1面クリア！', 'ホールインワンでクリア：れんぞく 1面クリア！', c1)
    ok(c1['en'] and '♥♥♥' in c1['en'] and '3点' in c1['en'] and 'HIO ボーナス +2' in c1['en'], 'クリアの1行：♥♥♥・3点（1面＋HIO ボーナス 2）', c1)
    ok(c1['next'] and c1['back'] == 'ここでおわる' and not c1['card'] and not c1['stars'] and not c1['score'] and not c1['ask'], '次の面へ・ここでおわる。記念カード・★・点の表・動画は出さない', c1)
    r1 = pg.evaluate("()=>__game.save().stages.n001")
    ok(r1 == {'best': 3, 'rev': 10, 'hio': False, 'bestScore': 100}, '面の記録は変わらない（n001：ベスト3打・HIO なし・ハイスコア 100 のまま）', r1)
    ok((en_rec(pg) or {}).get('best') == {'s': 3, 'n': 1, 'hio': 1, 'd': pg.evaluate("__game.dlyDay ? __game.dlyDay() : ''") or (en_rec(pg) or {}).get('best', {}).get('d')}, 'クリアのたびにベストを保存（とちゅうで閉じても残る）', en_rec(pg))
    pg.click('#nextBtn'); wait_en_ready(pg)
    s2 = pg.evaluate("()=>[__game.G.stage.id, __game.ENDL.k, document.getElementById('introHint').hidden]")
    ok(s2[0] == 'n002' and s2[1] == 2, '次の面へ：別の面（n002・2面目）', s2)
    pg.evaluate("()=>{ __game.G.strokes = 1; }"); route_shot(pg)
    pg.wait_for_function("()=>__game.G.screen==='clear'", timeout=30000); pg.wait_for_timeout(200)
    c2 = pg.evaluate("()=>[__game.ENDL.n, __game.ENDL.hio, document.getElementById('clearEndless').textContent, document.getElementById('clearTitle').textContent]")
    ok(c2[0] == 2 and c2[1] == 1 and '4点' in c2[2] and 'HIO' not in c2[2] and c2[3] == 'カップイン！', '2打でクリア：2面・4点（HIO ボーナスなし）', c2)
    pg.click('#nextBtn'); wait_en_ready(pg)
    miss(pg)
    m1 = pg.evaluate("()=>{ const $=id=>document.getElementById(id); return [__game.G.screen, __game.ENDL.hearts, $('missMsg').textContent, $('retryBtn').textContent, $('missSelectBtn').hidden, $('missSelectBtn').textContent, !$('missLeft').hidden]; }")
    ok(m1[0] == 'miss' and m1[1] == 2 and 'のこり ♥♥♡' in m1[2] and m1[3] == '次の面へ' and not m1[4] and m1[5] == 'ここでおわる', '打数切れ：♥ −1（のこり ♥♥♡）・次の面へ・ここでおわる', m1)
    pg.click('#retryBtn'); wait_en_ready(pg)
    ok(pg.evaluate("[__game.ENDL.k, document.getElementById('hudCourse').textContent.includes('♥♥♡')]") == [4, True], '次の面（4面目）・HUD は ♥♥♡')
    miss(pg); pg.click('#retryBtn'); pg.wait_for_timeout(150)
    bs = pg.evaluate("()=>{ const g=__game,G=g.G; return [G.stage.boss ? g.BOSS_STAGES.indexOf(G.stage) : -1, document.getElementById('introSky').textContent, !document.getElementById('introSky').hidden, document.getElementById('introHint').textContent]; }")
    ok(bs[0] == 0 and bs[2] and bs[1] == 'ボスの空' and 'たおすとカップ' in bs[3], '5面目はたおしたボス（ボス1）・名札にボスの決まりと「ボスの空」', bs)
    wait_en_ready(pg)
    ok(pg.evaluate("()=>[__game.bgmBossNow(), !!(__game.skyNow()||{}).boss]") == [True, True], 'れんぞくのボス面：BGM はボス・空はボスの空')
    miss(pg)
    m0 = pg.evaluate("()=>{ const $=id=>document.getElementById(id); return [__game.ENDL.hearts, $('missMsg').textContent, $('retryBtn').textContent, $('missSelectBtn').hidden]; }")
    ok(m0[0] == 0 and 'おしまい' in m0[1] and m0[2] == 'けっかを見る' and m0[3], '♥ 0：おしまい・けっかを見る（ここでおわるは出さない）', m0)
    pg.click('#retryBtn'); pg.wait_for_timeout(300)
    res = pg.evaluate("()=>{ const $=id=>document.getElementById(id); return [__game.G.screen, $('listTitle').textContent, $('enRes') ? $('enRes').innerText : null, !!$('enNew'), !!$('enTut'), $('enPlay').textContent, $('enMe').innerText]; }")
    ok(res[0] == 'endless' and res[1] == 'れんぞくチャレンジ' and res[2] and '2面' in res[2] and '4点' in res[2] and 'ホールインワン 1回（+2）' in res[2], 'けっか：2面・4点・ホールインワン 1回（+2）', res)
    ok(res[3] and not res[4] and res[5] == 'もう一度あそぶ' and '4点' in res[6] and '1回' in res[6], 'ベスト更新！・一言は出ない（2回目から）・もう一度あそぶ・ベスト 4点・1回', res)
    rec = en_rec(pg)
    ok(rec and rec['v'] == 1 and rec['best']['s'] == 4 and rec['best']['n'] == 2 and rec['best']['hio'] == 1 and rec['runs'] == 1 and rec['t'] == 1, '記録：ichinyan-bowl-endless-v1 = best{s:4,n:2,hio:1}・runs 1', rec)
    after = recs(pg)
    diff = [k for k in REC_KEYS if before.get(k) != after.get(k)]
    ok(not diff, '面の記録・カレンダー・ゴースト・ミッション・きろく・きょうの1面・コインは前と同じ', diff)
    ok(pg.evaluate("()=>JSON.stringify(__game.save().stages)") == sel_before, 'ステージの記録（save().stages）も前と同じ')
    pg.click('#enCardBtn'); pg.wait_for_function("()=>__game.G.lastCard && __game.G.lastCard.kind==='endless'", timeout=8000)
    cd = pg.evaluate("__game.G.lastCard")
    ok(cd['w'] == 1080 and cd['h'] == 1350 and cd['mime'] == 'image/png' and cd['size'] > 20000 and cd['name'].startswith('kyuppoke-renzoku-'), 'けっかの画像：1080×1350 の PNG', cd)
    # 引き継ぎ（KQ2）と KW1
    xk = pg.evaluate("()=>{ try { return __game.xfKeys(); } catch(e) { return String(e); } }")
    ok(isinstance(xk, list) and 'ichinyan-bowl-endless-v1' in xk, '引き継ぎコード（xfKeys）に ichinyan-bowl-endless-v1 が入る', xk if not isinstance(xk, list) else len(xk))
    kw = pg.evaluate("()=>{ const R=window.KyuppoBrand&&KyuppoBrand.records; if (!R) return null; const g=R.gameOf('ichinyan-bowl-endless-v1'); return [R.isGameKey('ichinyan-bowl-endless-v1'), g&&g.id, 'ichinyan-bowl-endless-v1' in R.collect()]; }")
    ok(kw == [True, 'kyuppoke', True], 'キュッポ工房の KW1（KyuppoBrand.records）にも入る（キュッポケ）', kw)

    print('[7 れんぞくチャレンジ：2回目・とちゅうでホームへ]')
    pg.click('#enPlay'); pg.wait_for_timeout(150)
    ok(pg.evaluate("document.getElementById('introHint').hidden"), '2回目の1面目は一言なし')
    wait_en_ready(pg)
    pg.evaluate("()=>__game.homeNow()"); pg.wait_for_timeout(300)
    r2 = pg.evaluate("()=>[__game.G.screen, document.getElementById('enRes').innerText, !!document.getElementById('enNew')]")
    rec = en_rec(pg)
    ok(r2[0] == 'endless' and '0面' in r2[1] and not r2[2] and rec['best']['s'] == 4 and rec['runs'] == 2, 'ホームへ＝ここでおわる：けっか 0面・ベストは 4点のまま・runs 2', [r2, rec])
    pg.click('#listBackBtn'); pg.wait_for_timeout(300)
    ok(pg.evaluate("__game.G.screen") == 'select' and 'ベスト 2面・4点' in pg.inner_text('#enBtnSub'), 'もどる＝ステージ選択・ボタンにベスト 2面・4点')
    # ふつうの面のクリア・打数切れの画面は今までどおり
    start(pg, 2); pg.evaluate("()=>{ __game.G.stock=1; __game.shoot({x:0,y:1},1,{fly:false,curve:0,spin:0}); }")
    try: pg.wait_for_function("()=>__game.G.screen==='miss'", timeout=20000)
    except Exception: miss(pg)
    nm = pg.evaluate("()=>{ const $=id=>document.getElementById(id); return [$('missMsg').textContent, $('retryBtn').textContent, $('missSelectBtn').hidden, $('missSelectBtn').textContent]; }")
    ok('この面を最初からやり直せます' in nm[0] and nm[1] == 'もう一度' and not nm[2] and nm[3] == 'ステージ選択へ', 'ふつうの面の打数切れの画面は今までどおり', nm)
    start(pg, 0); route_shot(pg)
    pg.wait_for_function("()=>__game.G.screen==='clear'", timeout=30000); pg.wait_for_timeout(300)
    nc = pg.evaluate("()=>{ const $=id=>document.getElementById(id); return [$('clearEndless').hidden, $('clearScore').hidden, $('clearSelectBtn').textContent, $('clearBest').textContent]; }")
    ok(nc[0] and not nc[1] and nc[2] == 'ステージ選択へ' and 'ホールインワン' in nc[3], 'ふつうの面のクリアの画面は今までどおり（れんぞくの1行なし・点の表あり）', nc)
    ok(pg.evaluate("__game.save().stages.n001.hio") is True, 'ふつうの面のホールインワンは今までどおり記録に入る')
    # おと OFF
    pg.evaluate("()=>{ __game.setSound(false); }")
    snd = pg.evaluate("()=>{ const g=__game; g.ENDL.rnd=()=>0; g.enStart(); g.showMiss(); return g.sfx ? g.sfx('stage') : false; }")
    ok(snd is False, 'おと OFF：れんぞくの中でも鳴らさない')
    ok(not errs, 'れんぞくチャレンジ エラー 0', errs)
    ctx.close()

    # 動きを少なく
    for motion, want in (('reduce', 'none'), ('no-preference', 'enLost')):
        ctx, pg, errs = open_page(b, motion=motion)
        to_home(pg); close_pops(pg); pg.evaluate(SEED)
        pg.evaluate("()=>{ __game.ENDL.rnd=()=>0; __game.enStart(); }"); wait_en_ready(pg); miss(pg)
        an = pg.evaluate("getComputedStyle(document.getElementById('missMsg')).animationName")
        ok(an == want, '動き %s：♥ がへった字の動き %s' % (motion, want), an)
        ctx.close()

    # 3つの大きさ
    for (w, h) in SIZES:
        print('[7 れんぞくチャレンジ %dx%d]' % (w, h))
        ctx, pg, errs = open_page(b, w, h)
        to_home(pg); close_pops(pg); pg.evaluate(SEED)
        pg.evaluate("()=>__game.goSelect()"); pg.wait_for_timeout(300); close_pops(pg)
        eb = pg.evaluate("()=>{ const r=document.getElementById('enBtn').getBoundingClientRect(), s=document.getElementById('enBtnSub'); return [r.left, r.right, r.height, innerWidth, s.scrollWidth <= s.clientWidth + 1]; }")
        ok(eb[0] >= 0 and eb[1] <= eb[3] and eb[2] >= 43.5 and eb[4], '%d ステージ選択のボタンが画面に入る・44px 以上・字が切れない' % w, eb)
        pg.click('#enBtn'); pg.wait_for_timeout(300)
        bad = pg.evaluate(ORPHAN_JS, '#enBox p, #enBox button, #enBox li, #enMe b')
        ok(not bad, '%d れんぞくチャレンジの画面：はみ出し・1文字だけの行なし' % w, bad)
        pg.evaluate("()=>{ __game.ENDL.rnd=()=>0; }"); pg.click('#enPlay'); pg.wait_for_timeout(120)
        bad = pg.evaluate(ORPHAN_JS, '#introLabel, #introPar, #introHint')
        ok(not bad, '%d 名札（れんぞく 1面目・♥・一言）：はみ出し・1文字だけの行なし' % w, bad)
        wait_en_ready(pg)
        hud = pg.evaluate("()=>{ const e=document.getElementById('hudCourse'); return [e.textContent, e.getBoundingClientRect().right <= innerWidth + 0.5]; }")
        ok(hud[1] and '♥' in hud[0], '%d HUD の ♥ が画面に入る' % w, hud)
        route_shot(pg); pg.wait_for_function("()=>__game.G.screen==='clear'", timeout=30000); pg.wait_for_timeout(1000)
        bad = pg.evaluate(ORPHAN_JS, '#clearScreen h2, #clearScreen p, #clearScreen button')
        pan = pg.evaluate("()=>{ const r=document.querySelector('#clearScreen .panel').getBoundingClientRect(); return [r.top, r.bottom, innerHeight]; }")
        ok(not bad and pan[0] >= -0.5 and pan[1] <= pan[2] + 0.5, '%d れんぞくのクリア画面：画面に入る・1文字だけの行なし' % w, [bad, pan])
        pg.click('#nextBtn'); wait_en_ready(pg); miss(pg)
        bad = pg.evaluate(ORPHAN_JS, '#missScreen h2, #missScreen p, #missScreen button')
        ok(not bad, '%d れんぞくの打数切れ画面：はみ出し・1文字だけの行なし' % w, bad)
        pg.click('#missSelectBtn'); pg.wait_for_timeout(300)
        bad = pg.evaluate(ORPHAN_JS, '#enBox p, #enBox button, #enBox small, #enBox b')
        ok(pg.evaluate("__game.G.screen") == 'endless' and not bad, '%d けっかの画面：はみ出し・1文字だけの行なし' % w, bad)
        ok(not errs, '%d エラー 0' % w, errs)
        ctx.close()

    # 英語
    ctx, pg, errs = open_page(b)
    to_home(pg); close_pops(pg); pg.evaluate(SEED); pg.evaluate("()=>__game.setLang('en')"); pg.wait_for_timeout(200)
    pg.evaluate("()=>{ __game.TX_MISS.clear(); __game.goSelect(); }"); pg.wait_for_timeout(200); close_pops(pg)
    pg.click('#enBtn'); pg.wait_for_timeout(200)
    pg.evaluate("()=>{ __game.ENDL.rnd=()=>0; }"); pg.click('#enPlay'); wait_en_ready(pg); route_shot(pg)
    pg.wait_for_function("()=>__game.G.screen==='clear'", timeout=30000); pg.click('#nextBtn'); wait_en_ready(pg); miss(pg)
    pg.click('#missSelectBtn'); pg.wait_for_timeout(300)
    jp = pg.evaluate("()=>{ const out=[]; for (const id of ['enBtn','listScreen','introScreen','clearEndless','missMsg','hudCourse']) { const e=document.getElementById(id); if (e && /[ぁ-んァ-ン一-龯]/.test(e.innerText||e.textContent)) out.push(id+': '+(e.innerText||e.textContent).slice(0,80)); } return out; }")
    miss_ = pg.evaluate("()=>[...__game.TX_MISS].filter(s=>/れんぞく|♥|けっか|ベスト|面目|つづいた|あそんだ|はじめての人へ|ここでおわる/.test(s))")
    ok(not miss_, '英語：れんぞくチャレンジの字はぜんぶ訳がある', miss_)
    ok(not errs, '英語 エラー 0', errs)
    ctx.close()

    # ---------------- 8：空の進み ----------------
    print('[8 空の進み]')
    ctx, pg, errs = open_page(b)
    to_home(pg); close_pops(pg)
    info = pg.evaluate("""()=>{ const g=__game, f=(c,i)=>{ const s=g.skyInfo(c,i); return s ? [s.ph, s.boss, s.name] : null; };
      return { st: [0,9,10,19,20,29,30,39,40,99].map(i=>[i, f(g.STAGES[i], i)]), boss: [0,1,2,3].map(k=>f(g.BOSS_STAGES[k], -5)),
        en: [f(g.STAGES[12], -6), f(g.BOSS_STAGES[2], -6)], ed: f(g.STAGES[12], -2), mine: f(g.STAGES[12], -3), sh: f(g.STAGES[12], -4) }; }""")
    want = {0: [0, False, ''], 9: [0, False, ''], 10: [1, False, 'ゆうやけの空'], 19: [1, False, 'ゆうやけの空'], 20: [2, False, 'よるの空'], 29: [2, False, 'よるの空'], 30: [3, False, 'あさやけの空'], 39: [3, False, 'あさやけの空'], 40: [0, False, ''], 99: [1, False, 'ゆうやけの空']}
    ok(all(v == want[i] for i, v in info['st']), '10面ごと：ひる→ゆうやけ→よる→あさやけ→ひる…', info['st'])
    ok(info['boss'] == [[0, True, 'ボスの空'], [1, True, 'ボスの空'], [2, True, 'ボスの空'], [3, True, 'ボスの空']], 'ボス k はその10面の空＋ボスの空', info['boss'])
    ok(info['en'] == [[1, False, 'ゆうやけの空'], [2, True, 'ボスの空']] and info['ed'] is None and info['mine'] is None and info['sh'] is None, 'れんぞくは遊んでいる面の空・試し打ち／じぶんの面／みんなの面は変えない', info)
    # 名札と実際の画面
    px = {}
    for i in (0, 10, 20, 30):
        pg.evaluate("(i)=>__game.loadCourse(i)", i); pg.wait_for_timeout(60)
        tag = pg.evaluate("()=>[document.getElementById('introSky').hidden, document.getElementById('introSky').textContent]")
        ok(tag == ([True, ''] if i == 0 else [False, want[i][2]]), '%d面の名札の空の名前 %s' % (i + 1, tag[1] or 'なし'), tag)
        wait_ready(pg); pg.wait_for_timeout(250)
        px[i] = pg.evaluate("()=>{ const c=document.getElementById('game'), x=c.getContext('2d'), d=x.getImageData(2, Math.round(c.height*0.55), 1, 1).data; return [d[0],d[1],d[2]]; }")
    ok(px[10] != px[0] and px[20] != px[0] and px[30] != px[0], '画面の空の色が 11・21・31面で変わる', px)
    ok(pg.evaluate("()=>{ __game.G.screen='home'; return __game.skyNow(); }") is None, 'ホームなど遊び以外の画面では重ねない')
    # 見やすさ（コントラスト）
    sk = pg.evaluate("""()=>{ const g=__game, out={}; for (const sk of Object.keys(g.THEMES)) { const T=g.THEMES[sk]; out[sk]={ top:(T.col&&T.col.top&&T.col.top[0])||g.COL0.top[0], k:g.skyStr(sk), base:g.skyAvg(sk,null) };
        for (const [n,s] of [['yu',{ph:1}],['yo',{ph:2}],['as',{ph:3}],['boss',{ph:0,boss:true}],['bossyo',{ph:2,boss:true}]]) out[sk][n]=g.skyAvg(sk,s); } return out; }""")
    ok(len(sk) == 9, 'きせかえ 9 こ', list(sk))
    bad, moved = [], {}
    for name, v in sk.items():
        top = hx(v['top']); b0 = cr(top, v['base']); need = min(b0, 1.6) * 0.9
        for n in ('yu', 'yo', 'as', 'boss', 'bossyo'):
            c = cr(top, v[n])
            if c < need: bad.append('%s %s 台と空 %.2f < %.2f' % (name, n, c, need))
            for ink, edge, what, lim in (([255, 255, 255], [10, 20, 16], '浮かぶ字', 4.5), ([255, 224, 64], [0, 0, 0], 'ルート線 見やすい色', 3.0)):   # 字は 4.5・線（字でないもの）は 3（WCAG 1.4.3・1.4.11）
                if max(cr(ink, v[n]), cr(edge, v[n])) < lim: bad.append('%s %s %s %.2f' % (name, n, what, max(cr(ink, v[n]), cr(edge, v[n]))))
        moved[name] = max(sum(abs(a - b2) for a, b2 in zip(v[n], v['base'])) / 3 for n in ('yu', 'yo', 'as'))
    ok(not bad, 'どのきせかえ・どの空でも：台の上の面と空のコントラストを保つ・浮かぶ字は 4.5・ルート線（見やすい色）は 3 以上', bad)
    ok(all(moved[k] >= 2 for k in moved), 'どのきせかえでも空の色は少し変わる', moved)
    ok(max(moved['en'], moved['x'], moved['ge']) < moved['a'] * 0.5, '夜・部屋のきせかえ（縁日・ギャラクシー・ゲームセンター）は変え幅が小さい', moved)
    ok(not errs, '空 エラー 0', errs)
    ctx.close()
    b.close()

print('\n%s（NG %d）' % ('ぜんぶ OK' if not fails else 'NG あり', len(fails)))
for f in fails: print('  NG:', f)
sys.exit(1 if fails else 0)
