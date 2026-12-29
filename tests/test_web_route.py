#!/usr/bin/env python3
"""キュッポケ 第3.72版（第3.88版で買うボタンの名前を「最初の一手」「お手本ぜんぶ」に合わせた）：ころりんポケット（ルート）を使った記録の印。
ルートを買えるのはアプリだけ（ブラウザ版はルートがいつも無料＝印は出ない）なので、アプリのまね（window.__kyuApp に端末保存＝localStorage）で確かめる。
使い方: python3 tests/test_web_route.py   （サーバーは自分で立てる。test_web.py と同じ形）
写真: shots/route_clear.png（クリア画面）・shots/route_select.png（ステージ選択）390x844

  R1 10面からの面（11面）で「線とゴースト」（5コイン）を買って、そのルートどおりにクリア → クリア画面に「ルート：線（5）」・ステージ選択のカードに「ルート線」の印（aria も）
  R2 別の面（18面）で「全部」（15コイン）→「ルート：全部（15）」・カードに「ルート全部」の印（線とは別の形・色）
  R3 ルートなし（29面）→ クリア画面にも カードにも印なし。買ってもルートをかくして打てば印なし
  R4 印のある面を、あとでルートなしでホールインワン → 印は消える（ルートなしの達成が上）
  R5 1〜9面（無料）は印なし。英語（Route Line / Full Route・aria）。見やすい色・文字 大きく・幅 320 でも印はカードに収まり、2つの印の色がちがう
  R6 前の版（第3.71版）の記録：そのまま読める（保存の文字が変わらない・印なし）
  R7 引き継ぎコード（KQ2）：印（rb・rh）が Web 版に移る（カードに印）。カレンダーの予定は移らない
  R8 記録を合わせる（mergeSave）：ルートなしが先・両方ルートなら線だけ
  R9 ページエラー 0
"""
import functools, http.server, json, os, pathlib, socketserver, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kyuppo_kit_pw as KIT
from playwright.sync_api import sync_playwright

REPO = pathlib.Path(__file__).resolve().parent.parent
SHOTS = REPO / 'shots'
SAVE_KEY = 'ichinyan-bowl-save-v3'
CAL_KEY = 'ichinyan-bowl-cal'
fails = []
def ok(cond, msg, info=''):
    print(('  OK  ' if cond else '  NG  ') + msg + (('  … ' + str(info)[:400]) if info and not cond else ''), flush=True)
    if not cond: fails.append(msg)

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store'); super().end_headers()
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(REPO.parent)))
srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/%s/' % (srv.server_address[1], REPO.name)

# アプリのまね：端末保存（APP.store）＝localStorage。広告・課金・触感はなし。面は全部開く（__kyuDevOpen）
APP_STUB = """(()=>{ const ls=localStorage; window.__kyuDevOpen=true;
  window.__kyuApp={ native:true, store:{ keys(){ const a=[]; for(let i=0;i<ls.length;i++) a.push(ls.key(i)); return a; }, getItem:k=>ls.getItem(k), setItem:(k,v)=>ls.setItem(k,v), removeItem:k=>ls.removeItem(k), flush:()=>Promise.resolve() } }; })();"""
# はじめの記録（1回だけ）：1〜10面クリア済み（初クリアのコイン 100）・お手本は見た・カレンダーに予定1つ
SEED = """(()=>{ try{ if(sessionStorage.getItem('__seed')) return; sessionStorage.setItem('__seed','1'); if(localStorage.getItem('%s')) return;
  const st={}; ['n001','n002','n003','n004','n005','n006','n007','n008','n009','n010'].forEach(id=>st[id]={best:2,hio:false,bestScore:500,rev:10});
  localStorage.setItem('%s', JSON.stringify({stages:st,sc:2,pm:1700000000000}));
  localStorage.setItem('ichinyan-bowl-tut', JSON.stringify({roll:1,fly:1,spin:1,curve:1,gauge:1}));
  localStorage.setItem('%s', JSON.stringify([{id:'e1',title:'アプリの予定',date:'2026-12-20'}]));
}catch(e){} })();""" % (SAVE_KEY, SAVE_KEY, CAL_KEY)


def new_page(b, app=True, seed=True, init=None):
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True, locale='ja-JP', timezone_id='Asia/Tokyo')
    ctx.route('https://fonts.googleapis.com/**', lambda r: r.fulfill(status=200, content_type='text/css', body=''))
    ctx.route('https://fonts.gstatic.com/**', lambda r: r.fulfill(status=404, body=''))
    ctx.route(KIT.PATTERN, KIT._sync_handler)
    if seed: ctx.add_init_script(SEED)
    if init: ctx.add_init_script(init)
    if app: ctx.add_init_script(APP_STUB)
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.on('console', lambda m: m.type == 'error' and 'fonts.gstatic' not in ((m.location or {}).get('url', '')) and errs.append('console: ' + m.text))
    pg.goto(BASE, wait_until='load')
    pg.wait_for_function('()=>window.__game&&window.__game.G', timeout=20000); pg.wait_for_timeout(500)
    pg.evaluate("()=>{ try{ __game.setSound(false); __game.setBgm(false); }catch(e){} }")
    return ctx, pg, errs


def close_pops(pg):
    pg.evaluate("""()=>{ for (const id of ['lbPop','pbPop','gdGift','tutCard','shibaTut']) { const e=document.getElementById(id); if (e) e.hidden=true; }
      try{ __game.closeShibaTut(); }catch(e){} try{ __game.closeZoomTut&&__game.closeZoomTut(); }catch(e){} try{ if(__game.SPOT.on) __game.spotEnd('later'); }catch(e){} }""")


def start(pg, i):
    """i 番目の面を始めて、打てるまで待つ"""
    pg.evaluate("(i)=>{ __game.goHome(); __game.playCourse(i); }", i)
    for k in range(100):   # お手本・ズームの案内・スポットライトはとじる
        close_pops(pg)
        st = pg.evaluate("()=>{ const g=__game,G=g.G; if (G.screen==='replay') { g.stopReplay(); return 0; } return G.screen==='play' && G.phase!=='intro' && !(g.TR&&g.TR.on) && g.canAim(); }")
        if st: break
        pg.wait_for_timeout(200)
    ok(pg.evaluate("__game.canAim()"), '%d面：打てる' % (i + 1))
    close_pops(pg); pg.wait_for_timeout(200)


def buy(pg, label):
    """「ルート」→ 買う画面のボタン（label をふくむ）"""
    close_pops(pg)
    pg.click('#routeBtn'); pg.wait_for_function("()=>!document.getElementById('edDialog').hidden", timeout=5000)
    pg.locator('#edDlgBtns button', has_text=label).first.click(); pg.wait_for_timeout(300)


def shoot_route(pg):
    """HIO ルートどおりに打つ（ゲームの打つ入口 shoot）→ クリアの画面まで"""
    pg.evaluate("""()=>{ const g=__game,G=g.G, rt=g.HIO_ROUTES[G.stage.id], a=rt.a*Math.PI/180; g.shoot({x:Math.cos(a),y:Math.sin(a)}, rt.p, g.routeOpts(rt.c)); }""")
    pg.wait_for_function("()=>__game.G.screen==='clear'", timeout=30000); pg.wait_for_timeout(900)


def clear_route(pg):
    return pg.evaluate("()=>{ const p=document.getElementById('clearRoute'); return p.hidden ? null : { t:p.textContent, cls:(p.firstElementChild||{}).className||'' }; }")


def card(pg, i):
    pg.evaluate("()=>__game.goSelect()"); pg.wait_for_timeout(300)
    pg.evaluate("(i)=>__game.setSelPage(Math.floor(i/__game.SEL_PAGE))", i); pg.wait_for_timeout(150)
    return pg.evaluate("""(i)=>{ const b=document.querySelector('#stageGrid .stage-card[data-i="'+i+'"]'), m=b&&b.querySelector('.rt-b');
      return { mark: m ? m.textContent : null, cls: m ? m.className : null, aria: b ? b.getAttribute('aria-label') : '', vis: !!m && m.getClientRects().length>0,
        style: m ? (s=>({bg:s.backgroundColor, bd:s.borderTopColor, fg:s.color}))(getComputedStyle(m)) : null,
        inCard: !!m && (r=>{ const q=b.getBoundingClientRect(); return r.left>=q.left-0.5 && r.right<=q.right+0.5 && r.top>=q.top-0.5; })(m.getBoundingClientRect()) }; }""", i)


with sync_playwright() as p:
    b = p.chromium.launch()
    SHOTS.mkdir(exist_ok=True)

    # ---------------- R1〜R5：アプリのまね ----------------
    print('[アプリ：ルートを買って クリア]')
    ctx, pg, errs = new_page(b)
    ok(pg.evaluate("!!__game.ECO() && __game.ECO().w.coin >= 20"), 'アプリのまね：財布あり（コイン 20 以上）', pg.evaluate("__game.ECO() && __game.ECO().w.coin"))
    c0 = card(pg, 10)
    ok(c0['mark'] is None, 'はじめは印なし', c0)

    # R1 線（5）
    start(pg, 10)
    coin0 = pg.evaluate("__game.ECO().w.coin")
    ok(pg.evaluate("__game.routeLv()") == 0, '11面：買う前はルートが見えない（routeLv 0）')
    buy(pg, '最初の一手')
    ok(pg.evaluate("__game.routeLv()") == 1 and pg.evaluate("__game.routeVisible()"), '「線とゴースト」を買うとルート（線）が見える')
    ok(pg.evaluate("__game.ECO().w.coin") == coin0 - 5, '線は 5コイン', [coin0, pg.evaluate("__game.ECO().w.coin")])
    shoot_route(pg)
    cr = clear_route(pg)
    ok(cr and cr['t'] == 'ルート：線（5）' and 'rt1' in cr['cls'], 'クリア画面に「ルート：線（5）」', cr)
    ok(pg.is_visible('#clearRoute'), 'クリア画面の印は見えている')
    rec = pg.evaluate("__game.save().stages.n011")
    ok(rec.get('hio') and rec.get('rh') == 1 and rec.get('rb') == 1, '記録に rb・rh＝1（線）', rec)
    pg.screenshot(path=str(SHOTS / 'route_clear.png'))
    c1 = card(pg, 10)
    ok(c1['mark'] == 'ルート線' and 'rt1' in c1['cls'] and c1['vis'], 'ステージ選択の 11面のカードに「線」の印', c1)
    ok('ルート線だけを使った記録' in c1['aria'], 'カードの読み上げに「ルート線だけを使った記録」', c1['aria'])
    ok(c1['inCard'], '印はカードの中に収まる')

    # R2 全部（15）
    start(pg, 17)
    coin1 = pg.evaluate("__game.ECO().w.coin")
    buy(pg, 'お手本ぜんぶ（線・ゴースト・打ち方）')
    ok(pg.evaluate("__game.routeLv()") == 2 and pg.evaluate("__game.ECO().w.coin") == coin1 - 15, '18面：「全部」は 15コイン・全部見える')
    shoot_route(pg)
    cr = clear_route(pg)
    ok(cr and cr['t'] == 'ルート：全部（15）' and 'rt2' in cr['cls'], 'クリア画面に「ルート：全部（15）」', cr)
    c2 = card(pg, 17)
    ok(c2['mark'] == 'ルート全部' and 'rt2' in c2['cls'] and 'ルート全部を使った記録' in c2['aria'], '18面のカードに「全部」の印', c2)
    c1 = card(pg, 10)
    ok(c1['style'] and c2['style'] and c1['style']['bg'] != c2['style']['bg'], '線と全部の印は色（地の色）がちがう', [c1['style'], c2['style']])
    pg.evaluate("()=>__game.setSelPage(0)"); pg.wait_for_timeout(100)
    pg.evaluate("()=>{ const g=document.getElementById('stageGrid'); const b=g.querySelector('.stage-card[data-i=\"10\"]'); if (b) g.scrollTop = b.offsetTop - g.clientHeight / 3; }")
    pg.wait_for_timeout(300)
    pg.screenshot(path=str(SHOTS / 'route_select.png'))

    # R3 ルートなし
    start(pg, 28)
    shoot_route(pg)
    ok(clear_route(pg) is None, '29面：ルートなしのクリア → クリア画面に印なし')
    c3 = card(pg, 28)
    ok(c3['mark'] is None and 'ルート' not in c3['aria'], '29面のカードに印なし', c3)
    ok('rb' not in pg.evaluate("__game.save().stages.n029") and 'rh' not in pg.evaluate("__game.save().stages.n029"), '記録に rb・rh なし')
    # 買っても かくして打てば印なし（23面）
    start(pg, 22)
    buy(pg, '最初の一手')
    pg.evaluate("()=>__game.setShowRoute(false)")
    ok(not pg.evaluate("__game.routeVisible()"), '23面：線を買ったあと かくした')
    shoot_route(pg)
    ok(clear_route(pg) is None and card(pg, 22)['mark'] is None, 'ルートをかくして打ったクリアは印なし')
    pg.evaluate("()=>__game.setShowRoute(true)")

    # R4 あとからルートなしでホールインワン → 印は消える
    start(pg, 10)
    ok(pg.evaluate("__game.routeVisible()"), '11面：買ったルートはずっと見える')
    pg.evaluate("()=>__game.setShowRoute(false)")
    shoot_route(pg)
    ok(clear_route(pg) is None, '11面をルートなしでホールインワン → クリア画面に印なし')
    c4 = card(pg, 10)
    ok(c4['mark'] is None and 'rh' not in pg.evaluate("__game.save().stages.n011"), 'ルートなしで同じ記録を出したら カードの印は消える（ルートなしが上）', c4)
    pg.evaluate("()=>__game.setShowRoute(true)")
    # もう一度 線で（引き継ぎ用に印を戻すため、別の面 12面）
    start(pg, 11)
    buy(pg, '最初の一手')
    shoot_route(pg)
    if pg.evaluate("__game.G.strokes") == 1:
        ok(card(pg, 11)['mark'] == 'ルート線', '12面：線でホールインワン → 「線」')
    else:
        ok(card(pg, 11)['mark'] == 'ルート線', '12面：線でクリア → 「線」')

    # R5 無料の面（5面）はルートが見えていても印なし
    start(pg, 4)
    ok(pg.evaluate("__game.routeVisible()") and pg.evaluate("__game.rtNowLv()") == 0, '5面（無料）：ルートが見えていても「使った」に数えない')
    shoot_route(pg)
    ok(clear_route(pg) is None and card(pg, 4)['mark'] is None, '5面（無料）は印なし')
    # 見やすい色：2つの印は ふちの色・地の色がちがうまま
    pg.evaluate("()=>__game.setRouteColor(true)"); c2y = card(pg, 17)
    c11 = card(pg, 11)
    ok(c11['style'] and c2y['style'] and c11['style']['bg'] != c2y['style']['bg'], '見やすい色でも 線と全部の印は地の色がちがう', [c11['style'], c2y['style']])
    pg.evaluate("()=>__game.setRouteColor(false)")
    pg.evaluate("()=>__game.setBigText(true)"); pg.set_viewport_size({'width': 320, 'height': 568})
    cb1, cb2 = card(pg, 11), card(pg, 17)
    ok(cb1['inCard'] and cb2['inCard'] and cb1['vis'] and cb2['vis'], '文字 大きく・幅 320 でも印（ルート線・ルート全部）はカードに収まる', [cb1, cb2])
    pg.evaluate("()=>__game.setBigText(false)"); pg.set_viewport_size({'width': 390, 'height': 844}); pg.wait_for_timeout(200)
    # 英語
    pg.evaluate("()=>__game.setLang('en')"); pg.wait_for_timeout(200)
    ce = card(pg, 17)
    ok(ce['mark'] == 'Full Route' and 'Record made using the full route' in ce['aria'], '英語：「Full Route」・読み上げ', ce)
    ok(card(pg, 11)['mark'] == 'Route Line', '英語：「Route Line」')
    ok(pg.evaluate("__game.TX('ルート：線（5）')") == 'Route: Line (5)' and pg.evaluate("__game.TX('ルート：全部（15）')") == 'Route: All (15)', '英語：クリア画面の文')
    pg.evaluate("()=>__game.setLang('ja')"); pg.wait_for_timeout(200)
    # きろく
    pg.evaluate("()=>__game.openRecords()"); pg.wait_for_timeout(200)
    ok(pg.evaluate("[...document.querySelectorAll('#listBody .rt-b')].map(e=>e.textContent).sort().join(',')") == 'ルート全部,ルート線', 'きろくの一覧にも印（ルート線・ルート全部）')
    # R8 合わせる
    m = pg.evaluate("""()=>{ const g=__game, A=s=>({stages:s,sc:2}), r=(o)=>Object.assign({best:1,hio:true,bestScore:1,rev:1},o);
      const f=(x,y)=>{ const o=g.mergeSave(A({n011:x}),A({n011:y})).stages.n011; return [o.rb||0,o.rh||0]; };
      return [ f(r({rb:2,rh:2}), r({})), f(r({rb:2,rh:2}), r({rb:1,rh:1})), f(r({rb:2,rh:2}), {best:3,hio:false,bestScore:1,rev:1}), f({best:2,hio:false,bestScore:1,rev:1,rb:1}, {best:3,hio:false,bestScore:1,rev:1}) ]; }""")
    ok(m == [[0, 0], [1, 1], [2, 2], [1, 0]], '合わせる：ルートなしが先・両方ルートなら線だけ・片方だけの記録はその印', m)
    ok(not errs, 'アプリのまね：エラー 0', errs)

    # R7 引き継ぎコード
    print('[引き継ぎコード]')
    pg.evaluate("()=>__game.goHome()"); pg.wait_for_timeout(200); close_pops(pg)
    pg.click('#setBtn'); pg.wait_for_timeout(250)
    pg.evaluate("()=>{ const b=document.getElementById('skinBtn'); if(b&&!b.closest('[hidden]')) b.click(); const t=document.getElementById('shibaTut'); if(t) t.hidden=true; }"); pg.wait_for_timeout(250)
    pg.click('#xferOutBtn'); pg.wait_for_function("()=>/^KQ2-/.test(document.getElementById('xferText').value)", timeout=15000)
    code = pg.input_value('#xferText')
    ok(code.startswith('KQ2-'), 'アプリ：引き継ぎコード（KQ2）が出る')
    src = pg.evaluate("()=>{ const s=__game.save().stages; return {n011:s.n011, n012:s.n012, n018:s.n018}; }")
    ctx.close()
    ctx2, pw, errw = new_page(b, app=False, seed=False)
    pw.evaluate("()=>__game.goHome()"); pw.wait_for_timeout(200); close_pops(pw)
    pw.click('#setBtn'); pw.wait_for_timeout(250)
    pw.evaluate("()=>{ const b=document.getElementById('skinBtn'); if(b&&!b.closest('[hidden]')) b.click(); const t=document.getElementById('shibaTut'); if(t) t.hidden=true; }"); pw.wait_for_timeout(250)
    pw.click('#xferInBtn'); pw.wait_for_timeout(200); pw.fill('#xferText', code); pw.click('#xferRead')
    pw.wait_for_function("()=>!document.getElementById('edDialog').hidden", timeout=10000)
    with pw.expect_navigation(wait_until='load', timeout=15000):
        pw.locator('#edDlgBtns button', has_text='上書きする').click()
    pw.wait_for_function('()=>window.__game&&window.__game.G'); pw.wait_for_timeout(600)
    dst = pw.evaluate("()=>{ const s=__game.save().stages; return {n011:s.n011, n012:s.n012, n018:s.n018}; }")
    ok(dst == src, 'Web 版に入れた記録の印（rb・rh）が同じ', [src, dst])
    pw.evaluate("()=>{ window.__kyuDevOpen=true; }")
    w12, w18 = card(pw, 11), card(pw, 17)
    ok(w12['mark'] == 'ルート線' and w18['mark'] == 'ルート全部', 'Web 版のステージ選択にも印（線・全部）', [w12, w18])
    ok('アプリの予定' not in (pw.evaluate("()=>localStorage.getItem('%s')" % CAL_KEY) or ''), 'カレンダーの予定は移らない')
    ok(not errw, 'Web 版（入れる側）エラー 0', errw)
    ctx2.close()

    # R6 前の版の記録
    print('[前の版の記録]')
    OLD = {"stages": {"n001": {"best": 1, "hio": True, "bestScore": 1500, "rev": 10, "ch3": True}, "n002": {"best": 3, "hio": False, "bestScore": 800, "rev": 10}},
           "sc": 2, "pk": [], "pm": 1700000000000, "skin": "en"}
    raw = json.dumps(OLD, separators=(',', ':'))
    init = "(()=>{ if(sessionStorage.getItem('__old')) return; sessionStorage.setItem('__old','1'); localStorage.setItem('%s', %s); })();" % (SAVE_KEY, json.dumps(raw))
    for app in (False, True):
        ctx3, po, erro = new_page(b, app=app, seed=False, init=init)
        tag = 'アプリ' if app else 'Web 版'
        got = po.evaluate("()=>localStorage.getItem('%s')" % SAVE_KEY)
        sv = po.evaluate("()=>__game.save()")
        ok(got == raw, tag + '：前の版の記録の文字は読みこんでも変わらない', got)
        ok(sv['stages']['n001'] == {"best": 1, "hio": True, "bestScore": 1500, "rev": 10, "ch3": True} and sv['stages']['n002'] == {"best": 3, "hio": False, "bestScore": 800, "rev": 10}, tag + '：記録はそのまま（rb・rh なし）', sv)
        cc = card(po, 0)
        ok(cc['mark'] is None, tag + '：印なし', cc)
        ok(not erro, tag + '：エラー 0', erro)
        ctx3.close()
    b.close()

print('\n結果: ' + ('すべて OK' if not fails else 'NG %d 件' % len(fails)))
for f in fails: print('  - ' + f)
sys.exit(1 if fails else 0)
