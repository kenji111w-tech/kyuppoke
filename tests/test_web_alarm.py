#!/usr/bin/env python3
"""キュッポケ Web 版：ゲーム中に iPhone のアラーム（時計・タイマー）が鳴ったあと BGM がもどるか（第3.71版の直し）。
Chromium には "interrupted" がないので、AudioContext の state・resume・currentTime を上書きして iOS のまねをする。
使い方: python3 tests/test_web_alarm.py   （サーバーは自分で立てる。test_web.py と同じ形）

  A1 アラーム中（interrupted）は 19 秒をこえても再開を試しつづける（前は 19 秒でやめていた）
  A2 アラームを止める（interrupted→suspended の statechange）→ タップなしで resume され BGM がもどる
  A3 interrupted のまま（終わりの知らせなし・resume が効かない）→ 次の1回のタップで AudioContext を作りなおして BGM がもどる
  A4 running なのに時計が止まったまま（音が出ない）→ 次のタップで作りなおして BGM がもどる
  A5 音も BGM も OFF のときは、割り込みのあとタップしても作りなおさない・鳴らさない
  A6 ページエラー 0
"""
import functools, http.server, os, pathlib, socketserver, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kyuppo_kit_pw as KIT
from playwright.sync_api import sync_playwright

REPO = pathlib.Path(__file__).resolve().parent.parent
fails = []
def ok(cond, msg, info=''):
    print(('  OK  ' if cond else '  NG  ') + msg + (('  … ' + str(info)[:400]) if info and not cond else ''), flush=True)
    if not cond: fails.append(msg)

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(REPO.parent)))
srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/%s/' % (srv.server_address[1], REPO.name)

AU = "()=>{ const S=__game.SND,B=__game.BGM; return {st:S.ctx?S.ctx.state:null, timer:!!B.timer, notes:B.notes, rec:S.recreated, retries:S.retries||0, retryT:!!S.retryT, started:B.started}; }"
# アラームのまね：いまの AudioContext の state を "interrupted" に見せ、本当に止め、resume を数える（効く/効かないを切りかえ）
FAKE = """async (mode)=>{ const c=__game.SND.ctx, real=AudioContext.prototype.resume;
  window.__al={ c, fake:'interrupted', calls:0, works:false };
  Object.defineProperty(c,'state',{configurable:true,get(){ return window.__al.fake || Object.getOwnPropertyDescriptor(BaseAudioContext.prototype,'state').get.call(this); }});
  c.resume=function(){ window.__al.calls++; return window.__al.works ? real.call(this) : new Promise(()=>{}); };
  await AudioContext.prototype.suspend.call(c);
  c.dispatchEvent(new Event('statechange')); return true; }"""


def alive(pg, wait=700):
    a = pg.evaluate(AU); pg.wait_for_timeout(wait); b = pg.evaluate(AU)
    return dict(b, more=b['notes'] > a['notes'])


def playing(v):
    return v['st'] == 'running' and v['timer'] and v['more']


def start(b, sound=True):
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True, locale='ja-JP', timezone_id='Asia/Tokyo')
    ctx.route('https://fonts.googleapis.com/**', lambda r: r.fulfill(status=200, content_type='text/css', body=''))
    ctx.route('https://fonts.gstatic.com/**', lambda r: r.fulfill(status=404, body=''))
    ctx.route(KIT.PATTERN, KIT._sync_handler)
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(BASE, wait_until='load')
    pg.wait_for_function('()=>window.__game&&window.__game.G', timeout=20000); pg.wait_for_timeout(600)
    pg.evaluate("()=>{ __game.setSound(true); __game.setBgm(true); }")
    pg.mouse.click(195, 300)   # タイトルのタップ（人の操作）で音と BGM が始まる → ホーム
    pg.wait_for_function("()=>__game.G.screen==='home'", timeout=8000); pg.wait_for_timeout(600)
    if not sound:
        pg.evaluate("()=>{ __game.setSound(false); __game.setBgm(false); }")
    return ctx, pg, errs


def tap(pg):   # ホームのボタンのない所（左のふち）
    pg.mouse.click(4, 430); pg.wait_for_timeout(100)


errs_all = []
with sync_playwright() as p:
    b = p.chromium.launch()

    print('[A1・A2] アラーム中は試しつづける → 止めるとタップなしでもどる')
    ctx, pg, errs = start(b)
    v0 = alive(pg); ok(playing(v0) and v0['started'], 'はじめ：BGM が鳴っている', v0)
    pg.evaluate(FAKE, 'x')
    pg.wait_for_timeout(1500); v = alive(pg, 500)
    ok(v['st'] == 'interrupted' and not v['more'], 'アラーム中（interrupted）は BGM の音符がふえない', v)
    pg.wait_for_timeout(27500)   # 試しは 0.3・1.3・3.8・8.8・18.8 秒（ここまでは前から）→ 28.8 秒（第3.71版：interrupted のあいだ 10 秒おき）
    v = pg.evaluate(AU); calls = pg.evaluate("()=>window.__al.calls")
    ok(v['retryT'] and v['retries'] >= 6 and calls >= 6, 'A1 19 秒をこえても interrupted のあいだは再開を試しつづける', dict(v, calls=calls))
    pg.evaluate("()=>{ window.__al.fake=null; window.__al.works=true; window.__al.c.dispatchEvent(new Event('statechange')); }")   # アラームを止めた（interrupted→suspended）
    pg.wait_for_timeout(1000); v = alive(pg)
    ok(playing(v) and v['rec'] == 0, 'A2 アラームを止めると タップなしで resume され BGM がもどる（作りなおさない）', v)
    errs_all += errs; ctx.close()

    print('[A3] interrupted のまま（終わりの知らせなし）→ 次の1回のタップでもどる')
    ctx, pg, errs = start(b)
    pg.evaluate(FAKE, 'x'); pg.wait_for_timeout(800)
    before = pg.evaluate("()=>window.__al.calls")
    tap(pg); pg.wait_for_timeout(500); v = alive(pg)
    calls = pg.evaluate("()=>window.__al.calls"); newc = pg.evaluate("()=>__game.SND.ctx!==window.__al.c")
    ok(calls > before, 'A3 タップで resume を呼ぶ', {'before': before, 'after': calls})
    ok(newc and v['rec'] == 1 and playing(v), 'A3 1回のタップで AudioContext を作りなおして BGM がもどる', v)
    s = pg.evaluate("()=>{ const S=__game.SND; S.last={}; return __game.sfx('wall',0.7); }")
    ok(s is True, 'A3 効果音も鳴る', s)
    errs_all += errs; ctx.close()

    print('[A4] running なのに時計が止まったまま → 次のタップでもどる')
    ctx, pg, errs = start(b)
    pg.evaluate(FAKE, 'x'); pg.wait_for_timeout(300)
    pg.evaluate("""()=>{ const A=window.__al, c=A.c, t0=c.currentTime; Object.defineProperty(c,'currentTime',{configurable:true,get:()=>t0});
      A.fake='running'; c.dispatchEvent(new Event('statechange')); }""")
    pg.wait_for_timeout(1300)
    tap(pg); pg.wait_for_timeout(500); v = alive(pg)
    newc = pg.evaluate("()=>__game.SND.ctx!==window.__al.c")
    ok(newc and v['rec'] == 1 and playing(v), 'A4 時計が止まった running → タップで作りなおして BGM がもどる', v)
    errs_all += errs; ctx.close()

    print('[A5] 音も BGM も OFF')
    ctx, pg, errs = start(b, sound=False)
    pg.evaluate(FAKE, 'x'); pg.wait_for_timeout(500)
    tap(pg); pg.wait_for_timeout(400); tap(pg); pg.wait_for_timeout(500); v = alive(pg)
    ok(v['rec'] == 0 and not v['more'], 'A5 OFF のときは作りなおさない・鳴らさない', v)
    errs_all += errs; ctx.close()

    ok(not errs_all, 'A6 ページエラー 0', errs_all)
    b.close()

print('\n%s（NG %d）' % ('ぜんぶ OK' if not fails else 'NG あり', len(fails)))
for f in fails: print('  NG:', f)
sys.exit(1 if fails else 0)
