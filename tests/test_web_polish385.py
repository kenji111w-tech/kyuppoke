#!/usr/bin/env python3
"""キュッポケ 第3.85版：見た目と音の磨き（kyuppoke-src/patch385.py・KYUPPO WORKS 設定書 brand/kyuppo-bible.md）の確かめ。
使い方: python3 tests/test_web_polish385.py
  1  共通リグ（window.KyuppoRig）が読める・表情 10・ゲームの顔（drawKyuppo）で新しい表情を描ける（エラーなし）
  2  できごと → 表情（表示だけ）：敵をたおす＝わくわく・壁＝びっくり（flinch）・はずれ＝こまった・引っぱる＝しゅうちゅう。時間がたつと もどる
  3  BGM：音・BGM オンで タイトルをタップ → 曲が鳴りつづける・遊ぶ画面・ボス面で曲が変わる。BGM OFF で止まる・ON でもどる
     （第3.86版：m4a をやめて FM 音源に。くわしくは tests/test_web_fm386.py。ここは 第3.85版のときの確かめを FM の曲に合わせたもの）
  4  FM の曲を作れないブラウザ（OfflineAudioContext なし）では 今までの合成の曲が鳴る・エラー 0
  5  クリア画面の右上のキュッポ：ホールインワンは わくわく
  6  遊び・記録は同じ：1面をホールインワン → 記録（best 1・hio）が保存される
"""
import functools, http.server, os, pathlib, socketserver, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kyuppo_kit_pw as KIT
from playwright.sync_api import sync_playwright

REPO = pathlib.Path(__file__).resolve().parent.parent
fails = []
def ok(cond, msg, info=''):
    print(('  OK  ' if cond else '  NG  ') + msg + (('  … ' + str(info)[:300]) if info and not cond else ''), flush=True)
    if not cond: fails.append(msg)

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(REPO.parent))); srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/%s/' % (srv.server_address[1], REPO.name)
ST = "()=>{ const g=__game,B=g.BGM; return {cur:B.cur, file:B.g?(B.g.fm||null):null, timer:!!B.timer, notes:B.notes, slices:B.notes, src:!!(B.g&&B.g.src)}; }"

def open_page(b, block_audio=False, sound=True):   # block_audio：FM の曲を作れないブラウザのまね
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True, locale='ja-JP', timezone_id='Asia/Tokyo')
    ctx.route('https://fonts.googleapis.com/**', lambda r: r.fulfill(status=200, content_type='text/css', body=''))
    ctx.route('https://fonts.gstatic.com/**', lambda r: r.fulfill(status=404, body=''))
    ctx.route(KIT.PATTERN, KIT._sync_handler)
    pg = ctx.new_page(); errs = []
    if block_audio: pg.add_init_script("delete window.OfflineAudioContext; delete window.webkitOfflineAudioContext;")
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(BASE, wait_until='load')
    pg.wait_for_function('()=>window.__game&&window.__game.G', timeout=20000); pg.wait_for_timeout(500)
    pg.evaluate("(s)=>{ __game.setSound(s); __game.setBgm(s); }", sound)
    pg.mouse.click(195, 300)
    pg.wait_for_function("()=>__game.G.screen==='home'", timeout=8000); pg.wait_for_timeout(300)
    pg.evaluate("()=>{ for (const id of ['lbPop','pbPop','gdGift','shibaTut']) { const e=document.getElementById(id); if (e) e.hidden=true; } }")
    return ctx, pg, errs

def ready(pg):
    pg.wait_for_function("()=>{ const g=__game,G=g.G; return G.screen==='play' && G.phase!=='intro' && !(g.TR&&g.TR.on) && g.canAim(); }", timeout=20000); pg.wait_for_timeout(300)

with sync_playwright() as p:
    b = p.chromium.launch()
    print('[1・2] リグと表情')
    ctx, pg, errs = open_page(b, sound=False)
    r = pg.evaluate("()=>({ v: window.KyuppoRig && KyuppoRig.version, n: KyuppoRig.ORDER.length, faces: Object.keys(__game.RIG_FACES) })")
    ok(r['v'] == 1 and r['n'] == 10, '共通リグ v1・表情 10', r)
    r = pg.evaluate("""()=>{ const cv=document.createElement('canvas'); cv.width=cv.height=200; const c=cv.getContext('2d'); const out={};
      for (const f of ['excited','worried','surprised','focused','proud','wink','blink','normal','sad','yawn']) { c.clearRect(0,0,200,200); c.save(); c.translate(100,100); __game.drawKyuppo(c,70,0,{feet:true,face:f}); c.restore();
        const d=c.getImageData(60,80,80,60).data; let h=0; for (let i=0;i<d.length;i+=4) h=(h*31+d[i]+d[i+1]*7+d[i+2]*13)>>>0; out[f]=h; } return out; }""")
    ok(len(set(r.values())) == len(r), 'ゲームの顔：表情ごとに ちがう絵（10）', r)
    pg.evaluate("()=>__game.loadCourse(0)"); ready(pg)
    fn = "()=>__game.faceNow().face"
    ok(pg.evaluate(fn) == 'normal', '構え：ふつう', pg.evaluate(fn))
    pg.evaluate("()=>__game.faceEvent('kill')"); ok(pg.evaluate(fn) == 'excited', '敵をたおす：わくわく')
    pg.evaluate("()=>__game.faceEvent('wall')"); r = pg.evaluate("()=>__game.faceNow()"); ok(r['face'] == 'surprised' and r.get('pose') == 'flinch', '壁：びっくり＋びくっ', r)
    pg.evaluate("()=>__game.faceEvent('miss')"); ok(pg.evaluate(fn) == 'worried', 'はずれ：こまった')
    pg.wait_for_timeout(1600); ok(pg.evaluate(fn) == 'normal', '時間がたつと ふつうに もどる', pg.evaluate(fn))
    pg.evaluate("()=>{ __game.G.drag={armed:true}; }"); ok(pg.evaluate(fn) == 'focused', '引っぱっている間：しゅうちゅう'); pg.evaluate("()=>{ __game.G.drag=null; }")
    print('[5・6] クリアのキュッポ・記録')
    pg.evaluate("()=>{ const g=__game,G=g.G, rt=g.HIO_ROUTES[G.stage.id], a=rt.a*Math.PI/180; g.shoot({x:Math.cos(a),y:Math.sin(a)}, rt.p, g.routeOpts(rt.c)); }")
    pg.wait_for_function("()=>__game.G.screen==='clear'", timeout=30000); pg.wait_for_timeout(400)
    r = pg.evaluate("()=>{ const cv=document.getElementById('clrKyu'), rc=cv.getBoundingClientRect(), h=document.getElementById('clearTitle').getBoundingClientRect(); return {face:cv.dataset.face, w:rc.width, over: !(rc.right<=h.left||rc.left>=h.right||rc.bottom<=h.top||rc.top>=h.bottom)}; }")
    ok(r['face'] == 'excited' and r['w'] > 30 and not r['over'], 'クリア：右上のキュッポは わくわく・見出しに重ならない', r)
    sv = pg.evaluate("()=>JSON.parse(localStorage.getItem('ichinyan-bowl-save-v3')||'{}')")
    s1 = (sv.get('stages') or {}).get(pg.evaluate("()=>__game.STAGES[0].id")) or {}
    ok(s1.get('best') == 1 and s1.get('hio') is True, '記録：1面 best 1・ホールインワン が保存される', s1)
    ok(not errs, 'エラー 0', errs); ctx.close()

    print('[3] BGM（第3.86版：FM の曲）')
    ctx, pg, errs = open_page(b)
    pg.wait_for_function("()=>__game.BGM.g && __game.BGM.g.fm==='title' && __game.BGM.g.src", timeout=10000)
    a = pg.evaluate(ST); pg.wait_for_timeout(1200); c = pg.evaluate(ST)
    ok(c['file'] == 'title' and c['timer'] and c['slices'] > a['slices'], 'ホーム：ポケットの空（FM）が鳴りつづける', c)
    pg.evaluate("()=>__game.loadCourse(0)"); ready(pg)
    pg.wait_for_function("()=>__game.BGM.g && __game.BGM.g.fm==='waku' && __game.BGM.g.src", timeout=10000); ok(True, '遊ぶ画面：ころりん勝負')
    pg.evaluate("()=>__game.playBoss(0)"); ready(pg)
    pg.wait_for_function("()=>__game.BGM.g && __game.BGM.g.fm==='boss' && __game.BGM.g.src", timeout=10000); ok(pg.evaluate("__game.bgmWant()") == 'boss', 'ボス面：影の門')
    pg.evaluate("()=>__game.setBgm(false)"); a = pg.evaluate(ST); pg.wait_for_timeout(900); c = pg.evaluate(ST)
    ok(not c['timer'] and c['slices'] == a['slices'], 'BGM OFF：止まる', c)
    pg.evaluate("()=>__game.setBgm(true)"); pg.mouse.click(4, 430); a = pg.evaluate(ST); pg.wait_for_timeout(1200); c = pg.evaluate(ST)
    ok(c['timer'] and c['slices'] > a['slices'], 'BGM ON：もどる', c)
    ok(not errs, 'エラー 0', errs); ctx.close()

    print('[4] FM の曲を作れないとき')
    ctx, pg, errs = open_page(b, block_audio=True)
    pg.wait_for_timeout(1500); a = pg.evaluate(ST); pg.wait_for_timeout(800); c = pg.evaluate(ST)
    ok(c['file'] is None and c['timer'] and c['notes'] > a['notes'] and pg.evaluate("__game.FMB.ok") is False, 'OfflineAudioContext なし → 今までの合成の曲が鳴る', c)
    ok(not errs, 'エラー 0', errs); ctx.close()
    b.close()

print('\n' + ('すべて OK' if not fails else 'NG %d 件: ' % len(fails) + ' / '.join(fails)))
sys.exit(1 if fails else 0)
