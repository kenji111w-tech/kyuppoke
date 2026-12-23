#!/usr/bin/env python3
"""キュッポケ 第3.75版：1〜20面の作りなおしの確かめ（kyuppoke-src/patch375.py・stages375.json）。
サーバーは自分で立てる（test_web.py と同じ形）。キュッポ工房キットは手元のもの（kyuppo_kit_pw.py）。
使い方: python3 tests/test_web_stages20.py

確かめること
  1  1〜20面がどれも読みこめる（敵2体以上・球・rev 10・名前・パー 2）。名札の一言（3・4・6〜9・11〜20面）が出る。1面の決まった強さは 0.48
  2  入っているホールインワンのルート（HIO_ROUTES）を本物の物理で打つと、どの面も1打でクリア（記録に HIO が入る）。★3 の課題もそのルートで取れる
  3  ふつうの人のつもりの bot（のこりの敵へまっすぐ＋少しずらした打ちを物理で試して選び、手のぶれ ±3°・±0.03 をのせて打つ）が、どの面も打数の中でクリアできる
  4  記録：前の版の記録がある端末 → 1〜20面はクリア済みのまま ベスト・HIO が新しく始まる（次の面は開いたまま）・21面からとボスはそのまま・
     前の記録は ichinyan-bowl-arch-s20-v375 に、前のゴーストは ichinyan-bowl-ghost-arch375 に残る・きせかえ・カレンダーはさわらない・
     ホームで「1〜20面が新しくなりました」が1回だけ出る（再読みこみでは出ない）。はじめての人には出ない・控えも作らない
  5  引き継ぎ：新しいキーは引き継ぎコードのキー（ichinyan-bowl-*）と キュッポ工房キットの許可リストに入る。ゴーストの控えは端末の中だけ。カレンダーは出さない
"""
import functools, http.server, json, os, pathlib, re, socketserver, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kyuppo_kit_pw as KIT
from playwright.sync_api import sync_playwright

REPO = pathlib.Path(__file__).resolve().parent.parent
SERVE = REPO.parent
URLPATH = os.environ.get('S20_URLPATH', REPO.name + '/')
DATA = json.loads((REPO / 'tests' / 'stages375.json').read_text(encoding='utf-8'))['stages']
# 第3.77版：7・19・20面は直した（rev 11。stages377.json）
N377 = {d['id']: d for d in json.loads((REPO / 'tests' / 'stages377.json').read_text(encoding='utf-8'))['stages']}
DATA = [N377.get(d['id'], d) for d in DATA]
# 第3.83版：一直線の直し その3 で作りなおした 1〜20面（rev 17。stages383.json。名札の一言は前のまま）
N383 = {d['id']: d for d in json.loads((REPO / 'tests' / 'stages383.json').read_text(encoding='utf-8'))['stages']}
N383.update({d['id']: d for d in json.loads((REPO / 'tests' / 'stages384.json').read_text(encoding='utf-8'))['stages']})   # 第3.84版：一直線の直し その4 で作りなおした 1〜20面（rev 18）
DATA = [dict(N383[d['id']], **({'intro': d['intro']} if d.get('intro') else {})) if d['id'] in N383 else d for d in DATA]
REV = lambda d: d.get('rev', 10)
BOT_JS = (REPO / 'tests' / 'stages20_bot.js').read_text(encoding='utf-8')
SAVE_KEY, GHOST_KEY, ARCH, GH_ARCH, NOTE = 'ichinyan-bowl-save-v3', 'ichinyan-bowl-ghost', 'ichinyan-bowl-arch-s20-v375', 'ichinyan-bowl-ghost-arch375', 'ichinyan-bowl-s20-note'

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


def open_page(b, init=None, ctx=None):
    if ctx is None:
        ctx = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True, locale='ja-JP', timezone_id='Asia/Tokyo')
        ctx.route('https://fonts.googleapis.com/**', lambda r: r.fulfill(status=200, content_type='text/css', body=''))
        ctx.route('https://fonts.gstatic.com/**', lambda r: r.fulfill(status=404, body=''))
        ctx.route(KIT.PATTERN, KIT._sync_handler)
        if init: ctx.add_init_script(init)
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.goto(BASE, wait_until='load')
    pg.wait_for_function('()=>window.__game&&window.__game.G', timeout=20000)
    pg.wait_for_timeout(500)
    pg.evaluate("()=>{ try{ __game.setSound(false); __game.setBgm(false); }catch(e){} }")
    return ctx, pg, errs

def to_home(pg):
    if pg.evaluate('__game.G.screen') == 'title':
        pg.mouse.click(195, 300)
    pg.wait_for_function("()=>__game.G.screen==='home'", timeout=10000); pg.wait_for_timeout(500)


with sync_playwright() as pw:
    b = pw.chromium.launch()
    # ---------------- 1・2：読みこみ・一言・ルート ----------------
    print('[1 1〜20面が読みこめる・名札の一言]')
    ctx, pg, errs = open_page(b)
    info = pg.evaluate("""()=>{ const g=__game,G=g.G; return g.STAGES.slice(0,20).map((s,i)=>{ g.G.screen='home'; g.loadCourse(i);
      return { id:s.id, name:s.name, par:s.par, rev:g.STAGE_REV.get(s.id), W:G.W, H:G.H, en:G.enemies.length, ball:[G.ball.x,G.ball.y], hint:document.getElementById('introHint').hidden?null:document.getElementById('introHint').textContent,
        intro:document.getElementById('introName').textContent, rt:!!g.HIO_ROUTES[s.id], ch:g.STAGE_CH[s.id]||null, gim:g.INTRO_GIM[s.id]||null }; }); }""")
    for i, (d, x) in enumerate(zip(DATA, info)):
        good = x['id'] == d['id'] and x['name'] == d['name'] and x['intro'] == d['name'] and x['par'] == 2 and x['rev'] == REV(d) and x['W'] == len(d['map'][0]) and x['H'] == len(d['map']) and x['en'] >= 2 and x['rt'] and x['ch'] == d['ch']
        ok(good, '%d面「%s」が読みこめる（%dx%d・敵 %d 体・rev 10・ルートあり）' % (i + 1, d['name'], x['W'], x['H'], x['en']), x)
        if d.get('intro'): ok(x['hint'] == d['intro'] and x['gim'] == d['intro'], '%d面の名札の一言「%s」' % (i + 1, d['intro']), x['hint'])
    ok(info[0]['hint'] and 'カップ' in info[0]['hint'], '1面の名札は今までどおりの説明', info[0]['hint'])
    ok(info[1]['hint'] and 'OB' in info[1]['hint'], '2面の名札は OB の一言', info[1]['hint'])
    ok(abs(DATA[0]['route']['p'] - 0.48) < 1e-9, '1面のルートの強さは 決まった強さ 0.48（ゲージなしでルートどおりに打てる）')
    names = [d['name'] for d in DATA]; ok(len(set(names)) == 20, '名前が20面ぜんぶちがう')
    ok(pg.evaluate("__game.STAGES.length") == 100 and pg.evaluate("__game.STAGES[20].id") == 'n021', '面の数（100）と 21面からの並びは同じ')

    print('[2 入っているルートで どの面もホールインワン・★3 も取れる]')
    for i, d in enumerate(DATA):
        r = pg.evaluate("""(i)=>{ const g=__game,G=g.G; G.screen='home'; g.loadCourse(i); let n=0; while(G.phase==='intro'&&n<1000){ g.update(1/60); n++; }
          const rt=g.HIO_ROUTES[G.stage.id], a=rt.a*Math.PI/180; g.shoot({x:Math.cos(a),y:Math.sin(a)}, rt.p, g.routeOpts(rt.c)); n=0;
          while(G.screen==='play'&&n<6000){ g.update(1/60); n++; }
          const rec=g.save().stages[G.stage.id]||{}; return { screen:G.screen, strokes:G.strokes, best:rec.best, hio:rec.hio, ch3:!!rec.ch3, rev:rec.rev, pts:rt.pts.length, techOk:g.techOk?true:false }; }""", i)
        ok(r['screen'] == 'clear' and r['strokes'] == 1 and r['best'] == 1 and r['hio'] is True and r['rev'] == REV(d), '%d面：ルートの1打でホールインワン（記録に HIO）' % (i + 1), r)
        ok(r['ch3'], '%d面：★3 の課題（%s）もルートで取れる' % (i + 1, d['ch']), r)
    tech = pg.evaluate("""()=>{ const g=__game; return g.STAGES.slice(0,10).map((s,i)=>{ g.G.screen='home'; g.loadCourse(i); let n=0; while(g.G.phase==='intro'&&n<1000){ g.update(1/60); n++; } return g.techOk(g.HIO_ROUTES[s.id].c); }); }""")
    ok(all(tech), '1〜10面のルートは その面で使える技だけ（1〜4 ころがし・5〜6 フライ・7〜9 回転・10 カーブ）', tech)
    ok(not errs, 'ここまで エラー 0', errs)
    ctx.close()

    print('[3 bot が どの面も打数の中でクリア]')
    ctx, pg, errs = open_page(b); pg.add_script_tag(content=BOT_JS)
    for i, d in enumerate(DATA):
        lv = 0 if i < 4 else 1
        r = pg.evaluate("([i,lv])=>S20BOT.bot(__game.STAGES[i], lv, 1000, 3, 0.03)", [i, lv])
        ok(r['clear'] and r['strokes'] <= 6, '%d面：bot がクリア（%s 打）' % (i + 1, r['strokes']), r)
    ok(not errs, 'bot エラー 0', errs)
    ctx.close()

    # ---------------- 4：記録 ----------------
    print('[4 記録：前の記録は写して残す・新しく始まる・お知らせは1回]')
    OLD = {'stages': {'n001': {'best': 1, 'hio': True, 'bestScore': 1500, 'rev': 1, 'ch3': True, 'rh': 2}, 'n003': {'best': 2, 'hio': False, 'bestScore': 800, 'rev': 2}, 'n011': {'best': 3, 'hio': False, 'bestScore': 300, 'rev': 4, 'rb': 1},
                      'n020': {'best': 2, 'hio': False, 'bestScore': 700, 'rev': 3}, 'b09': {'best': 2, 'hio': True, 'bestScore': 900, 'rev': 2}, 'b01': {'best': 3, 'hio': False, 'bestScore': 400, 'rev': 2}}, 'sc': 2, 'pm': 1700000000000, 'skin': 'yu'}
    for k in range(2, 21):
        OLD['stages'].setdefault('n%03d' % k, {'best': 3, 'hio': False, 'bestScore': 100, 'rev': 1})
    GH = {'v': 1, 's': {'n001': {'r': 1, 'n': 1, 'sc': 1500, 'd': [0.05], 'p': [[[2.5, 5.5, 0], [2.5, 2.5, 0]]]}, 'b09': {'r': 2, 'n': 1, 'sc': 900, 'd': [0.05], 'p': [[[1.5, 1.5, 0], [2.5, 2.5, 0]]]}}}
    init = """try{ if(!localStorage.getItem('__seed')){ localStorage.setItem('__seed','1'); localStorage.setItem('%s', %s); localStorage.setItem('%s', %s); localStorage.setItem('ichinyan-bowl-skin','yu'); localStorage.setItem('ichinyan-bowl-skin363','1'); localStorage.setItem('ichinyan-bowl-cal', '{"keep":1}'); localStorage.setItem('ichinyan-bowl-login-v1', JSON.stringify({d:'2099-01-01',n:1,wk:0})); } }catch(e){}""" % (SAVE_KEY, json.dumps(json.dumps(OLD)), GHOST_KEY, json.dumps(json.dumps(GH)))
    ctx, pg, errs = open_page(b, init=init)
    sv = pg.evaluate("__game.save()")
    ok(sv['stages']['n001'] == {'best': None, 'hio': False, 'bestScore': None, 'rev': 10} and sv['stages']['n019'] == {'best': None, 'hio': False, 'bestScore': None, 'rev': 11}, '1面（と 第3.77版で直した19面）：クリア済みのまま ベスト・HIO・得点・ルートの印は新しく始まる', sv['stages']['n001'])
    ok(all(sv['stages']['n%03d' % k]['best'] is None and sv['stages']['n%03d' % k]['rev'] == REV(DATA[k - 1]) for k in range(1, 21)), '1〜20面ぜんぶ 新しく始まる（rev 10。7・11・17・19・20面は rev 11）')
    ok(sv['stages']['b09'] == OLD['stages']['b09'] and sv['stages']['b01'] == OLD['stages']['b01'], 'ボス（b09・b01）の記録はそのまま', [sv['stages']['b09'], sv['stages']['b01']])
    ok(pg.evaluate("__game.nextStageIndex()") == 20, '進み（開いた面）はそのまま：次は21面（この確かめの記録は 1〜20面・ボス。第3.80版で 81面も作りなおしたので、例をボス b09 に変えた）', pg.evaluate("__game.nextStageIndex()"))
    ar = json.loads(pg.evaluate("localStorage.getItem('%s')" % ARCH) or 'null')
    ok(ar and ar['stages']['n001'] == OLD['stages']['n001'] and ar['stages']['n011'] == OLD['stages']['n011'] and len(ar['stages']) == 20 and 'b09' not in ar['stages'], '前の記録は %s に そのまま残る（20面ぶん・ボスは入れない）' % ARCH, ar)
    gh = pg.evaluate("()=>{ __game.ghLoad(); return [JSON.parse(localStorage.getItem('%s')||'null'), JSON.parse(localStorage.getItem('%s')||'null')]; }" % (GH_ARCH, GHOST_KEY))
    ok(gh[0] and gh[0]['s'].get('n001') == GH['s']['n001'] and 'n001' not in gh[1]['s'] and gh[1]['s'].get('b09') == GH['s']['b09'], '前のゴースト（1面）は %s に残り、ボス b09 のゴーストはそのまま' % GH_ARCH, gh)
    ok(pg.evaluate("localStorage.getItem('ichinyan-bowl-skin')") == 'yu' and pg.evaluate("localStorage.getItem('ichinyan-bowl-cal')") == '{"keep":1}', 'きせかえ・カレンダーはさわらない')
    ok(pg.evaluate("localStorage.getItem('%s')" % NOTE) == '0', 'お知らせは まだ（ホームで出す）')
    to_home(pg)
    pg.wait_for_function("()=>!document.getElementById('s20Pop').hidden", timeout=5000)
    txt = pg.locator('#s20Pop').inner_text()
    ok(txt.strip().startswith('1〜40面が新しくなりました') and '消さずに' in txt, 'ホームで「1〜40面が新しくなりました」が出る（第3.77版：7・19・20面も直したので 1つにまとめたお知らせ）', txt)
    box = pg.locator('#s20Pop .lb-card').bounding_box()
    ok(box and box['x'] >= 0 and box['x'] + box['width'] <= 390 and box['y'] >= 0 and box['y'] + box['height'] <= 844, 'お知らせの札は画面の中', box)
    ok(pg.evaluate("localStorage.getItem('%s')" % NOTE) == '1', '出したら 印が付く（1回だけ）')
    pg.mouse.click(30, 800); pg.wait_for_timeout(300)
    ok(pg.evaluate("document.getElementById('s20Pop').hidden") and pg.evaluate("__game.G.screen") == 'home', 'タップでとじる（ホームのまま）')
    ok(not errs, '記録 エラー 0', errs)
    pg.close()
    ctx2, pg, errs = open_page(b, ctx=ctx)
    to_home(pg); pg.wait_for_timeout(600)
    ok(pg.evaluate("document.getElementById('s20Pop').hidden"), '再読みこみのあとは お知らせを出さない')
    ar2 = json.loads(pg.evaluate("localStorage.getItem('%s')" % ARCH) or 'null')
    ok(ar2 == ar, '控えは再読みこみでも変わらない')
    # 新しい記録を出しても控えは変わらない・新しい記録は入る
    r = pg.evaluate("""()=>{ const g=__game,G=g.G; g.loadCourse(0); let n=0; while(G.phase==='intro'&&n<1000){ g.update(1/60); n++; } const rt=g.HIO_ROUTES.n001, a=rt.a*Math.PI/180; g.shoot({x:Math.cos(a),y:Math.sin(a)}, rt.p, g.routeOpts(rt.c)); n=0; while(G.screen==='play'&&n<6000){ g.update(1/60); n++; } return g.save().stages.n001; }""")
    ok(r['best'] == 1 and r['hio'] is True and r['rev'] == 10, '新しい1面でホールインワン → 新しい記録が入る', r)
    ok(json.loads(pg.evaluate("localStorage.getItem('%s')" % ARCH)) == ar, '控えはそのまま')
    ok(not errs, '再読みこみ エラー 0', errs)
    ctx.close()
    # はじめての人
    ctx, pg, errs = open_page(b)
    to_home(pg); pg.wait_for_timeout(500)
    st = pg.evaluate("[document.getElementById('s20Pop').hidden, localStorage.getItem('%s'), localStorage.getItem('%s'), localStorage.getItem('%s')]" % (NOTE, ARCH, GH_ARCH))
    ok(st == [True, None, None, None], 'はじめての人：お知らせなし・控えなし', st)

    # ---------------- 5：引き継ぎ ----------------
    print('[5 引き継ぎのキー]')
    rx = re.compile(r'^ichinyan-bowl-[a-z0-9-]{1,40}$')
    ok(all(rx.match(k) for k in (ARCH, GH_ARCH, NOTE)), '新しいキーは ichinyan-bowl-* の形（引き継ぎコードのキーの形）')
    src = (REPO / 'index.html').read_text(encoding='utf-8')
    ok('const XF_SKIP = ["ichinyan-bowl-ghost", "ichinyan-bowl-ghost-arch375"' in src and 'const XF_LOCAL = ["ichinyan-bowl-cal"]' in src, 'ゴーストの控えは端末の中だけ・カレンダーは今までどおり出さない')
    kit = pg.evaluate("""()=>{ const R=window.KyuppoBrand&&KyuppoBrand.records; if(!R||!R.isGameKey) return null; return ['%s','%s','ichinyan-bowl-cal','ichinyan-bowl-save-v3'].map(k=>!!R.isGameKey(k)); }""" % (ARCH, NOTE))
    ok(kit is None or kit == [True, True, False, True], 'キュッポ工房キットの許可リスト：控え・お知らせの印は入る／カレンダーは入らない', kit)
    if kit is None: print('  （キットが読めないので キットの確かめはとばした）')
    ok(not errs, '引き継ぎ エラー 0', errs)
    ctx.close()
    b.close()

print('\n' + ('すべて OK' if not fails else 'NG %d 件: ' % len(fails) + ' / '.join(fails)))
sys.exit(1 if fails else 0)
