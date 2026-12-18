#!/usr/bin/env python3
"""キュッポケ 第3.73版：看板ゲーム化（遊び心地）レビュー 1〜6 の確かめ（docs/flagship-review.md）。
サーバーは自分で立てる（test_web.py と同じ形）。キュッポ工房キットは手元のもの（kyuppo_kit_pw.py）。
使い方: python3 tests/test_web_flag1.py

確かめること
  1  初めての人：引き継ぎの一言は 1面のお手本の間に出ない・1面をクリアしてホームにもどると1回出る・ホームを出たら消える
     小さい画面（320x568・375x667・390x844）：上のボタンが1列・強さの補助の字がスピンパッドに隠れない・名札／クリア／打数切れの字で
     最後の1文字だけの行がない・横にはみ出さない・浮かぶ字は上のボタンの下・ルートの角度の箱が引っぱりの輪と線に重ならない
  2  失敗：OB・池・打数切れで音（sfx の呼び出しを数える）・小さなゆれ・OB でしょんぼり・打数切れの画面にキュッポと「あと N 体」
     「動きを少なく」ではゆれない・おと OFF では鳴らさない
  3  ポケットの音・「ポケットが開いた！」と「ナイス！」が重ならない・カップインの名前（バーディー！）と音・速すぎて通りすぎたら「おしい！」
  4  引っぱり：強さで線が太く・色が変わる・キュッポがつぶれる（操作はゲージのまま）
  5  ボス：当てるとゆれ・止まり・いたっの顔・音、たおすと「ボス げきは！」と音・ボス面の BGM は「ボス」（ほかの面はワクワク）
  6  新しい仕掛けが初めて出る面の一言・ほかの面は出ない・名札はタップでとばせる・やり直しの名札は 0.5 秒
  物理・判定は同じ：ボス1（85% まっすぐ）の結果・ルートのホールインワンが前と同じ
"""
import functools, http.server, os, pathlib, socketserver, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kyuppo_kit_pw as KIT
from playwright.sync_api import sync_playwright

REPO = pathlib.Path(__file__).resolve().parent.parent
SERVE = REPO.parent
URLPATH = os.environ.get('FLAG1_URLPATH', REPO.name + '/')   # 確かめ用：前の版（例 flag1_srv/before/）でも動かせる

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

SIZES = [(320, 568), (375, 667), (390, 844)]

with sync_playwright() as p:
    b = p.chromium.launch()

    # ---------------- 1a：引き継ぎの一言とお手本 ----------------
    print('[1 初めての人：引き継ぎの一言はお手本に重ねない]')
    ctx, pg, errs = open_page(b)
    to_home(pg); close_pops(pg); pg.wait_for_timeout(2500)
    ok(pg.locator('.kyb-say.kyb-show').count() == 0, '記録なしの初めてのホームでは一言を出さない（このあとのお手本に重ねない）')
    pg.click('#playBtn')
    pg.wait_for_function("()=>!document.getElementById('tutCard').hidden", timeout=15000)
    seen = 0
    for _ in range(20):
        seen += pg.locator('.kyb-say.kyb-show').count(); pg.wait_for_timeout(250)
    ok(seen == 0, '1面のお手本の間、一言（吹き出し）は出ない')
    start_ui(pg, 0); route_shot(pg)
    pg.wait_for_function("()=>__game.G.screen==='clear'", timeout=30000)
    pg.evaluate("()=>{ for (const id of ['hioAsk']) { const e=document.getElementById(id); if (e) e.hidden=true; } __game.goHome(); }")
    pg.wait_for_function("()=>__game.G.screen==='home'", timeout=8000); close_pops(pg)
    try: pg.wait_for_selector('.kyb-say.kyb-show', timeout=6000)
    except Exception: pass
    said = pg.locator('.kyb-say.kyb-show').count() == 1
    ok(said and '引き継ぎ' in pg.locator('.kyb-say').inner_text(), '1面をクリアしてホームにもどると引き継ぎの一言が出る')
    pg.evaluate("()=>__game.loadCourse(1)"); pg.wait_for_timeout(1200)
    ok(pg.locator('.kyb-say.kyb-show').count() == 0, 'ホームを出て遊び始めると一言はすぐ消える')
    pg.evaluate("()=>__game.goHome()"); pg.wait_for_timeout(2500)
    ok(pg.locator('.kyb-say.kyb-show').count() == 0, '一言は1回だけ')
    ok(not errs, '一言 エラー 0', errs)
    ctx.close()

    # ---------------- 1b：小さい画面 ----------------
    for (w, h) in SIZES:
        print('[1 小さい画面 %dx%d]' % (w, h))
        ctx, pg, errs = open_page(b, w, h)
        to_home(pg); close_pops(pg)
        start(pg, 6)   # 7面：ゲージ・技・スピンパッド・？
        tops = pg.evaluate("()=>[...document.querySelectorAll('#topBtns > button')].filter(e=>e.getClientRects().length && getComputedStyle(e).display!=='none').map(e=>{const r=e.getBoundingClientRect(); return [e.id, Math.round(r.top), Math.round(r.right)]})")
        ok(len({t[1] for t in tops}) == 1 and max(t[2] for t in tops) <= w, '%d 上のボタンが1列（？ が2行目に落ちない）・画面に入る' % w, tops)
        pg.wait_for_timeout(200)
        hp = pg.evaluate("()=>{ const P=__game.G.pctHelpShown, sp=document.getElementById('spinPad'), c=document.getElementById('game').getBoundingClientRect(), q=sp.getBoundingClientRect(); return { P, spL: sp.hidden||!q.width ? null : q.left - c.left, spT: q.top - c.top }; }")
        P = hp['P']
        ok(P and (hp['spL'] is None or P['x'] + P['w'] <= hp['spL'] + 0.5) and P['h'] >= 10, '%d 強さの補助の字（引っぱって打つ）がスピンパッドに隠れない・10px 以上' % w, hp)
        tc = pg.evaluate("()=>{ const g=__game; return { y: g.textClamp({x:100,y:-50}, 80, 18).y, top: g.TOP_SPACE() }; }")
        ok(tc['y'] - 9 >= tc['top'], '%d 浮かぶ字（ドカッ！ のこりN など）は上のボタンの列の下' % w, tc)
        # 名札（ボス3の説明）・打数切れ・HIO のクリア画面：最後の1文字だけの行がない
        pg.evaluate("()=>__game.playBoss(2)"); pg.wait_for_timeout(250)
        bad = pg.evaluate(ORPHAN_JS, '#introHint, #introName')
        ok(not bad, '%d 名札（ボス3の説明）に1文字だけの行がない' % w, bad)
        wait_ready(pg)
        badg = []
        for i in pg.evaluate("()=>__game.STAGES.map((s,i)=>__game.INTRO_GIM[s.id]?i:-1).filter(i=>i>=0)"):
            pg.evaluate("(i)=>{ __game.G.screen='home'; __game.loadCourse(i); }", i); pg.wait_for_timeout(40)
            badg += pg.evaluate(ORPHAN_JS, '#introHint, #introName')
        ok(not badg, '%d 新しい仕掛けの一言（18面）に1文字だけの行・はみ出しがない' % w, badg)
        wait_ready(pg)
        start(pg, 1); pg.evaluate("()=>{ __game.G.stock=1; __game.shoot({x:0,y:1},1,{fly:false,curve:0,spin:0}); }")
        pg.wait_for_function("()=>__game.G.screen==='miss'", timeout=20000); pg.wait_for_timeout(500)
        bad = pg.evaluate(ORPHAN_JS, '#missScreen h2, #missScreen p, #missScreen button')
        ok(not bad, '%d 打数切れの画面に1文字だけの行・はみ出しがない' % w, bad)
        start(pg, 0); route_shot(pg)
        pg.wait_for_function("()=>__game.G.screen==='clear'", timeout=30000); pg.wait_for_timeout(1200)
        bad = pg.evaluate(ORPHAN_JS, '#clearScreen h2, #clearScreen p, #clearScreen button')
        ok(not bad, '%d ホールインワンのクリア画面に1文字だけの行（記念カー／ド など）・はみ出しがない' % w, bad)
        pan = pg.evaluate("()=>{ const r=document.querySelector('#clearScreen .panel').getBoundingClientRect(); return [r.top, r.bottom, innerHeight]; }")
        ok(pan[0] >= -0.5 and pan[1] <= pan[2] + 0.5, '%d クリア画面のパネルが画面に入る' % w, pan)
        # ルートの角度の箱 × 引っぱりの輪（1面）
        start(pg, 0)
        q = pg.evaluate("()=>{ const g=__game,G=g.G, c=document.getElementById('game').getBoundingClientRect(), s=g.proj(G.ball.x,G.ball.y,G.ball.z); return {x:c.left+s.x, y:c.top+s.y}; }")
        pg.mouse.move(q['x'], q['y']); pg.mouse.down()
        for k in range(1, 13): pg.mouse.move(q['x'], q['y'] + 12 * k); pg.wait_for_timeout(16)
        pg.wait_for_timeout(150)
        ra = pg.evaluate("()=>({ box: __game.G.routeAngleShown, pr: __game.pullRects() })")
        pg.mouse.move(q['x'], q['y']); pg.mouse.up(); pg.wait_for_timeout(200)
        if ra['box'] and ra['pr']:
            B, R = ra['box'], ra['pr']; rr = R['ring']['r'] + 2
            o1 = B['x'] < R['ring']['x'] + rr and B['x'] + B['w'] > R['ring']['x'] - rr and B['y'] < R['ring']['y'] + rr and B['y'] + B['h'] > R['ring']['y'] - rr
            lx0, lx1, ly0, ly1 = min(R['sx'], R['cx']) - 4, max(R['sx'], R['cx']) + 4, min(R['sy'], R['cy']) - 4, max(R['sy'], R['cy']) + 4
            o2 = B['x'] < lx1 and B['x'] + B['w'] > lx0 and B['y'] < ly1 and B['y'] + B['h'] > ly0
            L = R.get('lab'); o3 = bool(L) and B['x'] < L['x1'] and B['x'] + B['w'] > L['x0'] and B['y'] < L['y1'] and B['y'] + B['h'] > L['y0']
            ok(not o1 and not o2 and not o3, '%d ルートの角度の箱（ルート n° / いま n°）が引っぱりの輪・線・「ここにもどすと…」の字に重ならない' % w, ra)
        else:
            ok(False, '%d ルートの角度の箱・引っぱりの輪が見つからない' % w, ra)
        ok(not errs, '%d エラー 0' % w, errs)
        ctx.close()

    # ---------------- 2・3：失敗・ポケット・カップイン（音は sfx の呼び出しを数える） ----------------
    print('[2 失敗の手ごたえ]')
    ctx, pg, errs = open_page(b)
    to_home(pg); close_pops(pg)
    start(pg, 1)
    pg.evaluate("()=>{ __game.SND.hist.length=0; __game.G.stock=3; __game.shoot({x:0,y:1},1,{fly:false,curve:0,spin:0}); }")
    pg.wait_for_function("()=>__game.G.phase==='ob'", timeout=10000)
    r = pg.evaluate("()=>({ h: __game.SND.hist.slice(), sad: __game.G.sadT, shake: __game.G.shake })")
    ok('ob' in r['h'], 'OB の音（sfx "ob"）', r)
    ok(r['shake'] > 0, 'OB で小さくゆれる', r)
    ok(r['sad'] > 0, 'OB でキュッポがしょんぼり', r)
    wait_ready(pg)
    ok(pg.evaluate("__game.faceNow ? __game.faceNow().face : 'sad'") == 'sad', 'OB のあとの構えでもしょんぼりの顔')
    pg.evaluate("()=>{ __game.loadMap(['#####','#.r.#','#WWW#','#...#','#.P.#','#####']); }")
    wait_ready(pg)
    pg.evaluate("()=>{ __game.SND.hist.length=0; __game.shoot({x:0,y:-1},0.6,{fly:false,curve:0,spin:0}); }")
    pg.wait_for_function("()=>__game.G.phase==='splash'", timeout=10000)
    r = pg.evaluate("()=>({ h: __game.SND.hist.slice(), shake: __game.G.shake })")
    ok('splash' in r['h'] and r['shake'] > 0, '池の音（sfx "splash"）・小さなゆれ', r)
    start(pg, 1)
    alive = pg.evaluate("()=>__game.G.enemies.filter(e=>e.alive).length")
    pg.evaluate("()=>{ __game.SND.hist.length=0; __game.G.stock=1; __game.shoot({x:0,y:1},1,{fly:false,curve:0,spin:0}); }")
    pg.wait_for_function("()=>__game.G.screen==='miss'", timeout=20000); pg.wait_for_timeout(300)
    r = pg.evaluate("()=>({ h: __game.SND.hist.slice(), t: document.getElementById('missLeft').textContent, vis: !document.getElementById('missLeft').hidden, kyu: (()=>{ const c=document.getElementById('missKyu'); if (!c || !c.getClientRects().length) return 0; const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data; let n=0; for (let i=3;i<d.length;i+=4) if (d[i]>0) n++; return n; })() })")
    ok('miss' in r['h'], '打数切れの音（sfx "miss"）', r)
    ok(r['vis'] and r['t'] == 'あと %d 体だった！' % alive, '打数切れの画面に「あと %d 体だった！」' % alive, r)
    ok(r['kyu'] > 2000, '打数切れの画面にキュッポの絵（しょんぼり）', r['kyu'])
    ok(pg.evaluate("__game.sfx('ob')") is False and pg.evaluate("__game.SND.hist[__game.SND.hist.length-1]") == 'ob', 'おと OFF では鳴らさない（呼び出しは数える）')
    ok(not errs, '失敗 エラー 0', errs)

    print('[3 ポケット・カップイン・おしい]')
    start(pg, 0)
    pg.evaluate(WATCH); pg.evaluate("()=>{ __game.SND.hist.length=0; }")
    route_shot(pg)
    pg.wait_for_function("()=>__game.G.screen==='clear'", timeout=30000)
    w1 = pg.evaluate("()=>({ w: __w, h: __game.SND.hist.slice() })")
    ok('pocket' in w1['h'], '「ポケットが開いた！」の音（sfx "pocket"）', w1['h'])
    ok('ポケットが開いた！' in w1['w']['texts'] and not w1['w']['overlap'], '「ポケットが開いた！」が「ナイス！」と重ならない', w1['w'])
    ok('cupword' not in w1['h'], 'ホールインワンにはカップインの名前を出さない（今までの見せ方）', w1['h'])
    pg.evaluate("()=>{ __game.loadMap(['#######','#.....#','#..r..#','#.....#','#..P..#','#.....#','#######']); }")
    wait_ready(pg); pg.evaluate(WATCH)
    pg.evaluate("()=>{ __game.SND.hist.length=0; __game.shoot({x:0,y:1},0.1,{fly:false,curve:0,spin:0}); }")
    wait_ready(pg)
    pg.evaluate("()=>{ const G=__game.G, d={x:G.cup.x-G.ball.x, y:G.cup.y-G.ball.y}, l=Math.hypot(d.x,d.y); __game.shoot({x:d.x/l,y:d.y/l},0.45,{fly:false,curve:0,spin:0}); }")
    pg.wait_for_function("()=>__game.G.screen==='clear'", timeout=30000)
    w2 = pg.evaluate("()=>({ w: __w, h: __game.SND.hist.slice(), s: __game.G.strokes, par: __game.G.stage.par })")
    ok('バーディー！' in w2['w']['texts'] and 'cupword' in w2['h'], '2打（パー3）で入れると「バーディー！」と音', w2)
    ok(pg.evaluate("[__game.cupWord(-2),__game.cupWord(-1),__game.cupWord(0),__game.cupWord(1),__game.cupWord(3)]") == ['イーグル！', 'バーディー！', 'パー！', 'ボギー', 'カップイン！'], 'カップインの名前（イーグル・バーディー・パー・ボギー）')
    pg.evaluate("()=>{ __game.loadMap(['#######','#.....#','#..r..#','#.....#','#..P..#','#.....#','#######']); }")
    wait_ready(pg); pg.evaluate(WATCH)
    pg.evaluate("()=>{ __game.SND.hist.length=0; const G=__game.G, d={x:G.cup.x-G.ball.x, y:G.cup.y-G.ball.y}, l=Math.hypot(d.x,d.y); __game.shoot({x:d.x/l,y:d.y/l},1,{fly:false,curve:0,spin:0}); }")
    pg.wait_for_function("()=>__w.texts.includes('おしい！') || __game.G.screen!=='play' || __game.G.phase==='aim'", timeout=20000)
    w3 = pg.evaluate("()=>({ w: __w.texts, h: __game.SND.hist.slice() })")
    ok('おしい！' in w3['w'] and 'oshii' in w3['h'], '速すぎてカップの上を通りすぎると「おしい！」と音', w3)
    ok(not errs, 'ポケット・カップイン エラー 0', errs)

    # ---------------- 4：引っぱりの張り ----------------
    print('[4 引っぱりの張り]')
    start(pg, 2)   # 3面：ゲージ
    def pull_at(pw):
        pg.evaluate("(p)=>__game.setPowerUI(p)", pw)
        q = pg.evaluate("()=>{ const g=__game,G=g.G, c=document.getElementById('game').getBoundingClientRect(), s=g.proj(G.ball.x,G.ball.y,G.ball.z); return {x:c.left+s.x, y:c.top+s.y}; }")
        pg.mouse.move(q['x'], q['y']); pg.mouse.down()
        for k in range(1, 11): pg.mouse.move(q['x'] + 3 * k, q['y'] + 11 * k); pg.wait_for_timeout(16)
        pg.wait_for_timeout(120)
        v = pg.evaluate("()=>{ const v=__game.pullView(); return v && { w: v.w, edge: v.edge, col: v.col, p: v.p, armed: v.armed, sq: __game.G.squashShown }; }")
        pg.mouse.move(q['x'], q['y']); pg.mouse.up(); pg.wait_for_timeout(250)
        return v
    lo, hi = pull_at(0.2), pull_at(1.0)
    ok(lo and hi and hi['w'] > lo['w'] + 2 and hi['edge'] > lo['edge'], '強さ 100% の線は 20% より太い', [lo, hi])
    ok(lo and hi and lo['col'] != hi['col'] and hi['col'] == '#ff8fd0', '線の色が強さで変わる（100% は桃色）', [lo, hi])
    ok(hi and hi['sq'] and hi['sq']['sx'] < 0.85, '引っぱっている間キュッポがつぶれる（強いほど）', hi)
    ok(pg.evaluate("__game.G.strokes") == 0 and pg.evaluate("__game.gaugeOn()"), '引っぱってもどすと打たない・ゲージのまま（操作は同じ）')
    ctx.close()

    # ---------------- 5：ボス ----------------
    print('[5 ボス]')
    ctx, pg, errs = open_page(b)
    to_home(pg); close_pops(pg)
    start(pg, 0, boss=True)
    ok(pg.evaluate("__game.bgmWant()") == 'boss', 'ボス面の BGM は「ボス」（おまかせのとき）')
    pg.evaluate(WATCH)
    pg.evaluate("()=>{ __game.SND.hist.length=0; const G=__game.G, e=G.enemies.find(x=>x.boss), d={x:e.x-G.ball.x, y:e.y-G.ball.y}, l=Math.hypot(d.x,d.y); __game.shoot({x:d.x/l,y:d.y/l},0.85,{fly:false,curve:0,spin:0}); }")
    pg.wait_for_function("()=>__game.G.phase!=='roll'", timeout=30000); pg.wait_for_timeout(300)
    r = pg.evaluate("()=>({ w: __w, h: __game.SND.hist.slice(), alive: __game.G.enemies.filter(e=>e.alive).length, cup: !!__game.G.cup, strokes: __game.G.strokes, screen: __game.G.screen })")
    ok('bossHit' in r['h'] and r['w']['hurt'], 'ボスに当てると音（sfx "bossHit"）といたっの顔', r)
    ok(r['w']['shake'] > 0.2 and r['w']['stop'] > 0, 'ボスに当てるとゆれて少し止まる', r['w'])
    ok(any(t.startswith('ドカッ！') for t in r['w']['texts']), '「ドカッ！ のこりN」が出る', r['w']['texts'])
    ok('bossKo' in r['h'] and 'ボス げきは！' in r['w']['texts'] and not any(t in r['w']['texts'] for t in ['ゴッド！']), 'たおすと「ボス げきは！」と音（ふつうの「ナイス！」系は出さない）', r)
    ok(r['alive'] == 0 and r['cup'], 'ボス1（85% まっすぐ）は今までどおり1打でたおれてポケット（決まりは同じ）', r)
    start(pg, 0)
    ok(pg.evaluate("__game.bgmWant()") == 'waku', 'ふつうの面の BGM はワクワク')
    ok(not errs, 'ボス エラー 0', errs)
    ctx.close()

    print('[2・5 動きを少なく]')
    ctx, pg, errs = open_page(b, motion='reduce')
    to_home(pg); close_pops(pg)
    start(pg, 1)
    pg.evaluate("()=>{ __game.G.stock=3; __game.shoot({x:0,y:1},1,{fly:false,curve:0,spin:0}); }")
    pg.wait_for_function("()=>__game.G.phase==='ob'", timeout=10000)
    ok(pg.evaluate("__game.G.shake") == 0, '「動きを少なく」では OB でゆれない')
    start(pg, 0, boss=True); pg.evaluate(WATCH)
    pg.evaluate("()=>{ const G=__game.G, e=G.enemies.find(x=>x.boss), d={x:e.x-G.ball.x, y:e.y-G.ball.y}, l=Math.hypot(d.x,d.y); __game.shoot({x:d.x/l,y:d.y/l},0.85,{fly:false,curve:0,spin:0}); }")
    pg.wait_for_function("()=>__game.G.phase!=='roll'", timeout=30000)
    ok(pg.evaluate("__w.shake") <= 0.2 and pg.evaluate("__w.hurt"), '「動きを少なく」ではボスでも大きくゆらさない（顔は変わる）', pg.evaluate("__w"))
    ok(not errs, '動きを少なく エラー 0', errs)
    ctx.close()

    # ---------------- 6：名札 ----------------
    print('[6 名札の一言・タップでとばす]')
    ctx, pg, errs = open_page(b)
    to_home(pg); close_pops(pg)
    gim = pg.evaluate("()=>{ const g=__game; return g.STAGES.map((s,i)=>[i, s.id, s.newGimmick||null, g.INTRO_GIM[s.id]||null]); }")
    n_hint = 0
    for i, sid, ng, hint in gim[:60]:
        pg.evaluate("(i)=>__game.loadCourse(i)", i); pg.wait_for_timeout(30)
        st = pg.evaluate("()=>[document.getElementById('introHint').hidden, document.getElementById('introHint').textContent]")
        if hint:
            n_hint += 1
            ok(ng and not st[0] and st[1] == hint, '%d面（%s）の名札に一言「%s」' % (i + 1, ng, hint), st)
        elif i not in (0, 1):
            ok(st[0], '%d面は一言なし（新しい仕掛けがない・ほかの説明がある）' % (i + 1), st)
    ok(n_hint >= 15, '新しい仕掛けの一言は %d 面（15 面くらい）' % n_hint)
    pg.evaluate("()=>__game.loadCourse(9)"); pg.wait_for_timeout(100)
    pg.evaluate("()=>{ __game.G.screen='home'; }")   # やり直しではない（別の画面から）
    pg.evaluate("()=>__game.loadCourse(9)"); pg.wait_for_timeout(50)
    t0 = pg.evaluate("[__game.G.phase, __game.G.timer]")
    ok(t0[0] == 'intro' and t0[1] > 1.0, 'ふつうに始めた名札は今までどおり（1.5 秒）', t0)
    c = pg.evaluate("()=>{ const r=document.getElementById('game').getBoundingClientRect(); return [r.left+r.width/2, r.top+r.height/2]; }")
    pg.mouse.click(c[0], c[1]); pg.wait_for_timeout(200)
    ok(pg.evaluate("__game.G.phase") == 'aim' and pg.evaluate("__game.G.strokes") == 0, '名札はタップでとばせる（打たない）')
    pg.evaluate("()=>__game.loadCourse(9)")
    t1 = pg.evaluate("[__game.G.phase, __game.G.timer]")
    ok(t1[0] == 'intro' and abs(t1[1] - 0.5) < 0.05, 'やり直し（同じ面）の名札は 0.5 秒', t1)
    ok(not errs, '名札 エラー 0', errs)
    ctx.close()
    b.close()

print('\n%s（NG %d）' % ('ぜんぶ OK' if not fails else 'NG あり', len(fails)))
for f in fails: print('  NG:', f)
sys.exit(1 if fails else 0)
