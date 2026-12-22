#!/usr/bin/env python3
"""キュッポケ 第3.76版：21〜40面の作りなおし（12面：21・23・28〜32・34・38）の確かめ（kyuppoke-src/patch376.py・stages376.json）。
（1〜20面は test_web_stages20.py）
サーバーは自分で立てる（test_web.py と同じ形）。キュッポ工房キットは手元のもの（kyuppo_kit_pw.py）。
使い方: python3 tests/test_web_stages40.py

確かめること
  1  作りなおした9面が読みこめる（敵2体以上・rev 10・名前・パー 2・名札の一言）。変えていない面（22・24〜27・33・35〜37・39・40・ボス）は rev が前のまま
  2  入っているホールインワンのルートを本物の物理で打つと、どの面も1打でクリア（記録に HIO）。★3 の課題もそのルートで取れる
  3  ふつうの人のつもりの bot が、どの面も打数の中でクリアできる
  4  記録：第3.75版の記録がある端末 → 作りなおした面はクリア済みのまま ベスト・HIO が新しく始まる・ほかの面（1面・22面・ボス）はそのまま・
     前の記録は ichinyan-bowl-arch-s40-v376 に、前のゴーストは ichinyan-bowl-ghost-arch376 に残る・お知らせは1回だけ。
     第3.74版までの記録（1〜20面も前のまま）なら お知らせは1つにまとめて出る。はじめての人には出ない
  5  引き継ぎ：新しいキーは ichinyan-bowl-* の形・キットの許可リストに入る。ゴーストの控えは端末の中だけ
"""
import functools, http.server, json, os, pathlib, re, socketserver, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kyuppo_kit_pw as KIT
from playwright.sync_api import sync_playwright

REPO = pathlib.Path(__file__).resolve().parent.parent
SERVE = REPO.parent
URLPATH = os.environ.get('S20_URLPATH', REPO.name + '/')
DATA = json.loads((REPO / 'tests' / 'stages376.json').read_text(encoding='utf-8'))['stages']
BOT_JS = (REPO / 'tests' / 'stages20_bot.js').read_text(encoding='utf-8')
SAVE_KEY, GHOST_KEY, ARCH, GH_ARCH, NOTE = 'ichinyan-bowl-save-v3', 'ichinyan-bowl-ghost', 'ichinyan-bowl-arch-s40-v376', 'ichinyan-bowl-ghost-arch376', 'ichinyan-bowl-s40-note'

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


IDX = [int(d['id'][1:]) - 1 for d in DATA]
KEEP_REV = {'n033': 3, 'n037': 5, 'n039': 5, 'n022': 3, 'n024': 3, 'n025': 4, 'n026': 4, 'n027': 4, 'n035': 3, 'n036': 5, 'n040': 4, 'b03': 4, 'b04': 4, 'n020': 10, 'n041': 4}
with sync_playwright() as pw:
    b = pw.chromium.launch()
    print('[1 作りなおした9面が読みこめる・名札の一言]')
    ctx, pg, errs = open_page(b)
    info = pg.evaluate("""(IDX)=>{ const g=__game,G=g.G; return IDX.map(i=>{ const s=g.STAGES[i]; g.G.screen='home'; g.loadCourse(i);
      return { id:s.id, name:s.name, par:s.par, rev:g.STAGE_REV.get(s.id), W:G.W, H:G.H, en:G.enemies.length, hint:document.getElementById('introHint').hidden?null:document.getElementById('introHint').textContent,
        intro:document.getElementById('introName').textContent, rt:!!g.HIO_ROUTES[s.id], ch:g.STAGE_CH[s.id]||null, gim:g.INTRO_GIM[s.id]||null, ng:s.newGimmick||null }; }); }""", IDX)
    ok(len(DATA) == 9, '作りなおした面は 9面', len(DATA))
    for d, x in zip(DATA, info):
        n = int(d['id'][1:])
        good = x['id'] == d['id'] and x['name'] == d['name'] and x['intro'] == d['name'] and x['par'] == 2 and x['rev'] == 10 and x['W'] == len(d['map'][0]) and x['H'] == len(d['map']) and x['en'] >= 3 and x['rt'] and x['ch'] == d['ch'] and x['ng'] == d.get('newGimmick')
        ok(good, '%d面「%s」が読みこめる（%dx%d・敵 %d 体・rev 10・ルートあり）' % (n, d['name'], x['W'], x['H'], x['en']), x)
        if d.get('intro'): ok(x['hint'] == d['intro'] and x['gim'] == d['intro'], '%d面の名札の一言「%s」' % (n, d['intro']), x['hint'])
        else: ok(x['hint'] is None and x['gim'] is None, '%d面は名札の一言なし（仕掛けが初めて出る面だけ）' % n, x['hint'])
    revs = pg.evaluate("(ids)=>ids.map(id=>__game.STAGE_REV.get(id))", list(KEEP_REV))
    ok(revs == list(KEEP_REV.values()), '変えていない面（22・24〜27・33・35〜37・39・40・ボス・20・41）は rev が前のまま', revs)
    gim = pg.evaluate("__game.STAGES.slice(20,40).map(s=>s.newGimmick||'')")
    ok(gim == ['lawn', 'spike', 'conv', 'air', 'stone', 'jump', 'dash', '', '', '', 'togebo', '', '', 'togebo2', '', '', '', '', '', ''], '仕掛けが初めて出る順は同じ', gim)
    names = pg.evaluate("__game.STAGES.map(s=>s.name)"); ok(len(set(names)) == 100, '名前が100面ぜんぶちがう')
    ok(pg.evaluate("__game.STAGES.length") == 100 and pg.evaluate("__game.STAGES.map(s=>s.id).slice(20,41).join()") == ','.join('n%03d' % k for k in range(21, 42)), '面の数（100）と並びは同じ')

    print('[2 入っているルートで どの面もホールインワン・★3 も取れる]')
    for i, d in zip(IDX, DATA):
        r = pg.evaluate("""(i)=>{ const g=__game,G=g.G; G.screen='home'; g.loadCourse(i); let n=0; while(G.phase==='intro'&&n<1000){ g.update(1/60); n++; }
          const rt=g.HIO_ROUTES[G.stage.id], a=rt.a*Math.PI/180; g.shoot({x:Math.cos(a),y:Math.sin(a)}, rt.p, g.routeOpts(rt.c)); n=0;
          while(G.screen==='play'&&n<6000){ g.update(1/60); n++; }
          const rec=g.save().stages[G.stage.id]||{}; return { screen:G.screen, strokes:G.strokes, best:rec.best, hio:rec.hio, ch3:!!rec.ch3, rev:rec.rev }; }""", i)
        ok(r['screen'] == 'clear' and r['strokes'] == 1 and r['best'] == 1 and r['hio'] is True and r['rev'] == 10, '%d面：ルートの1打でホールインワン（記録に HIO）' % (i + 1), r)
        ok(r['ch3'], '%d面：★3 の課題（%s）もルートで取れる' % (i + 1, d['ch']), r)
    ok(not errs, 'ここまで エラー 0', errs)
    ctx.close()

    print('[3 bot が どの面も打数の中でクリア]')
    ctx, pg, errs = open_page(b); pg.add_script_tag(content=BOT_JS)
    for i, d in zip(IDX, DATA):
        r = pg.evaluate("([i,lv])=>S20BOT.bot(__game.STAGES[i], lv, 1000, 3, 0.03)", [i, 1])
        ok(r['clear'] and r['strokes'] <= 6, '%d面：bot がクリア（%s 打）' % (i + 1, r['strokes']), r)
    ok(not errs, 'bot エラー 0', errs)
    ctx.close()

    print('[4 記録：前の記録は写して残す・新しく始まる・お知らせは1回]')
    def seed(OLD, GH):
        return """try{ if(!localStorage.getItem('__seed')){ localStorage.setItem('__seed','1'); localStorage.setItem('%s', %s); localStorage.setItem('%s', %s); localStorage.setItem('ichinyan-bowl-skin','yu'); localStorage.setItem('ichinyan-bowl-skin363','1'); localStorage.setItem('ichinyan-bowl-cal', '{"keep":1}'); localStorage.setItem('ichinyan-bowl-login-v1', JSON.stringify({d:'2099-01-01',n:1,wk:0})); } }catch(e){}""" % (SAVE_KEY, json.dumps(json.dumps(OLD)), GHOST_KEY, json.dumps(json.dumps(GH)))
    # 第3.75版の記録（1〜20面は rev 10・21面からは前の rev）
    OLD = {'stages': {'n001': {'best': 1, 'hio': True, 'bestScore': 1500, 'rev': 10, 'ch3': True}, 'n021': {'best': 1, 'hio': True, 'bestScore': 900, 'rev': 3, 'ch3': True, 'rh': 2}, 'n022': {'best': 2, 'hio': False, 'bestScore': 700, 'rev': 3},
                      'n023': {'best': 3, 'hio': False, 'bestScore': 300, 'rev': 4, 'rb': 1}, 'n039': {'best': 2, 'hio': False, 'bestScore': 500, 'rev': 5}, 'n040': {'best': 2, 'hio': False, 'bestScore': 600, 'rev': 4}, 'b03': {'best': 3, 'hio': False, 'bestScore': 400, 'rev': 4}}, 'sc': 2, 'pm': 1700000000000, 'skin': 'yu'}
    for k in range(2, 21): OLD['stages']['n%03d' % k] = {'best': 2, 'hio': False, 'bestScore': 100, 'rev': 10}
    for k in range(24, 39): OLD['stages'].setdefault('n%03d' % k, {'best': 3, 'hio': False, 'bestScore': 100, 'rev': 3 if k in (24, 28, 29, 30, 32, 33, 34, 35) else 4 if k in (25, 26, 27, 38) else 5})
    GH = {'v': 1, 's': {'n021': {'r': 3, 'n': 1, 'sc': 900, 'd': [0.05], 'p': [[[1.5, 1.5, 0], [2.5, 2.5, 0]]]}, 'n022': {'r': 3, 'n': 2, 'sc': 700, 'd': [0.05], 'p': [[[1.5, 1.5, 0], [2.5, 2.5, 0]]]}}}
    ctx, pg, errs = open_page(b, init=seed(OLD, GH))
    sv = pg.evaluate("__game.save()")
    ok(all(sv['stages'][d['id']] == {'best': None, 'hio': False, 'bestScore': None, 'rev': 10} for d in DATA if d['id'] in OLD['stages']), '作りなおした面：クリア済みのまま ベスト・HIO・得点・ルートの印は新しく始まる', sv['stages']['n021'])
    ok(all(sv['stages'][k] == OLD['stages'][k] for k in ('n001', 'n020', 'n022', 'n024', 'n025', 'n035', 'n036', 'n040', 'b03')), '変えていない面（1・20・22・24・25・35・36・40・ボス）の記録はそのまま', [sv['stages']['n022'], sv['stages']['n040']])
    ok(pg.evaluate("__game.nextStageIndex()") == 40, '進み（開いた面）はそのまま：次は41面', pg.evaluate("__game.nextStageIndex()"))
    ar = json.loads(pg.evaluate("localStorage.getItem('%s')" % ARCH) or 'null')
    ok(ar and ar['stages']['n021'] == OLD['stages']['n021'] and ar['stages']['n023'] == OLD['stages']['n023'] and sorted(ar['stages']) == sorted(d['id'] for d in DATA) and 'n022' not in ar['stages'], '前の記録は %s に そのまま残る（9面ぶん・変えていない面は入れない）' % ARCH, ar)
    gh = pg.evaluate("()=>{ __game.ghLoad(); return [JSON.parse(localStorage.getItem('%s')||'null'), JSON.parse(localStorage.getItem('%s')||'null')]; }" % (GH_ARCH, GHOST_KEY))
    ok(gh[0] and gh[0]['s'].get('n021') == GH['s']['n021'] and 'n021' not in gh[1]['s'] and gh[1]['s'].get('n022') == GH['s']['n022'], '前のゴースト（21面）は %s に残り、22面のゴーストはそのまま' % GH_ARCH, gh)
    ok(pg.evaluate("localStorage.getItem('ichinyan-bowl-skin')") == 'yu' and pg.evaluate("localStorage.getItem('ichinyan-bowl-cal')") == '{"keep":1}', 'きせかえ・カレンダーはさわらない')
    ok(pg.evaluate("localStorage.getItem('%s')" % NOTE) == '0' and pg.evaluate("localStorage.getItem('ichinyan-bowl-s20-note')") is None, 'お知らせは まだ（ホームで出す）。1〜20面のお知らせは関係なし')
    to_home(pg)
    pg.wait_for_function("()=>!document.getElementById('s20Pop').hidden", timeout=5000)
    txt = pg.locator('#s20Pop').inner_text()
    ok('21〜38面の 9面が新しくなりました' in txt and '消さずに' in txt and '1〜20面' not in txt, 'ホームで「21〜38面の 9面が新しくなりました」が出る', txt)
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
    ok(json.loads(pg.evaluate("localStorage.getItem('%s')" % ARCH) or 'null') == ar, '控えは再読みこみでも変わらない')
    r = pg.evaluate("""()=>{ const g=__game,G=g.G; g.loadCourse(20); let n=0; while(G.phase==='intro'&&n<1000){ g.update(1/60); n++; } const rt=g.HIO_ROUTES.n021, a=rt.a*Math.PI/180; g.shoot({x:Math.cos(a),y:Math.sin(a)}, rt.p, g.routeOpts(rt.c)); n=0; while(G.screen==='play'&&n<6000){ g.update(1/60); n++; } return g.save().stages.n021; }""")
    ok(r['best'] == 1 and r['hio'] is True and r['rev'] == 10, '新しい21面でホールインワン → 新しい記録が入る', r)
    ok(json.loads(pg.evaluate("localStorage.getItem('%s')" % ARCH)) == ar, '控えはそのまま')
    ok(not errs, '再読みこみ エラー 0', errs)
    ctx.close()
    # 第3.74版までの記録（1〜20面も前のまま）：お知らせは1つにまとめる
    OLD2 = {'stages': {'n001': {'best': 1, 'hio': True, 'bestScore': 1500, 'rev': 1}, 'n021': {'best': 2, 'hio': False, 'bestScore': 900, 'rev': 3}, 'n022': {'best': 2, 'hio': False, 'bestScore': 700, 'rev': 3}}, 'sc': 2}
    ctx, pg, errs = open_page(b, init=seed(OLD2, {'v': 1, 's': {}}))
    to_home(pg)
    pg.wait_for_function("()=>!document.getElementById('s20Pop').hidden", timeout=5000)
    txt = pg.locator('#s20Pop').inner_text()
    ok('1〜20面と 21〜38面の9面が新しくなりました' in txt, '第3.74版までの記録：お知らせは1つにまとめて出る', txt)
    ok(pg.evaluate("[localStorage.getItem('%s'), localStorage.getItem('ichinyan-bowl-s20-note')]" % NOTE) == ['1', '1'], '両方に「出した」の印')
    a2 = pg.evaluate("[JSON.parse(localStorage.getItem('%s')).stages.n021.best, JSON.parse(localStorage.getItem('ichinyan-bowl-arch-s20-v375')).stages.n001.best]" % ARCH)
    ok(a2 == [2, 1], '控えは それぞれのキーに残る（21面は s40・1面は s20）', a2)
    pg.mouse.click(30, 800); pg.wait_for_timeout(400)
    ok(pg.evaluate("document.getElementById('s20Pop').hidden"), 'とじたあと 2つ目のお知らせは出ない')
    ok(not errs, 'まとめ エラー 0', errs)
    ctx.close()
    # はじめての人
    ctx, pg, errs = open_page(b)
    to_home(pg); pg.wait_for_timeout(500)
    st = pg.evaluate("[document.getElementById('s20Pop').hidden, localStorage.getItem('%s'), localStorage.getItem('%s'), localStorage.getItem('%s')]" % (NOTE, ARCH, GH_ARCH))
    ok(st == [True, None, None, None], 'はじめての人：お知らせなし・控えなし', st)

    print('[5 引き継ぎのキー]')
    rx = re.compile(r'^ichinyan-bowl-[a-z0-9-]{1,40}$')
    ok(all(rx.match(k) for k in (ARCH, GH_ARCH, NOTE)), '新しいキーは ichinyan-bowl-* の形（引き継ぎコードのキーの形）')
    src = (REPO / 'index.html').read_text(encoding='utf-8')
    ok('const XF_SKIP = ["ichinyan-bowl-ghost", "ichinyan-bowl-ghost-arch375", "ichinyan-bowl-ghost-arch376"]' in src and 'const XF_LOCAL = ["ichinyan-bowl-cal"]' in src, 'ゴーストの控えは端末の中だけ・カレンダーは今までどおり出さない')
    kit = pg.evaluate("""()=>{ const R=window.KyuppoBrand&&KyuppoBrand.records; if(!R||!R.isGameKey) return null; return ['%s','%s','ichinyan-bowl-cal','ichinyan-bowl-save-v3'].map(k=>!!R.isGameKey(k)); }""" % (ARCH, NOTE))
    ok(kit is None or kit == [True, True, False, True], 'キュッポ工房キットの許可リスト：控え・お知らせの印は入る／カレンダーは入らない', kit)
    if kit is None: print('  （キットが読めないので キットの確かめはとばした）')
    ok(not errs, '引き継ぎ エラー 0', errs)
    ctx.close()
    b.close()

print('\n' + ('すべて OK' if not fails else 'NG %d 件: ' % len(fails) + ' / '.join(fails)))
sys.exit(1 if fails else 0)
