#!/usr/bin/env python3
"""キュッポケ 第3.77版：21〜40面の作りなおし（ぜんぶ）と 7・19・20面の直しの確かめ（kyuppoke-src/patch377.py・stages377.json。第3.76版の面は stages377.json の keep376）。
第3.78版で直した面（22・26面は rev 12。33・39面はルートと★3 の課題だけ）は stages378.json の中身で確かめる。
（1〜20面は test_web_stages20.py）
サーバーは自分で立てる（test_web.py と同じ形）。キュッポ工房キットは手元のもの（kyuppo_kit_pw.py）。
使い方: python3 tests/test_web_stages40.py

確かめること
  1  21〜40面が読みこめる（敵3体以上・rev・名前・パー 2・名札の一言）。ボス・41面は rev が前のまま。おやつの面（25〜27）の決まり・コンベアがカップへ運ばないこと
  2  入っているホールインワンのルートを本物の物理で打つと、どの面も1打でクリア（記録に HIO）。★3 の課題もそのルートで取れる
  3  ふつうの人のつもりの bot が、どの面も打数の中でクリアできる（6回）
  4  記録：第3.76版の記録がある端末 → 第3.77版で作りなおした面はクリア済みのまま ベスト・HIO が新しく始まる・ほかの面（1面・21面・ボス）はそのまま・
     前の記録は ichinyan-bowl-arch-s40-v377 に、前のゴーストは ichinyan-bowl-ghost-arch377 に残る・お知らせは1回だけ。
     第3.75版まで・第3.74版までの記録なら お知らせは1つにまとめて出る。はじめての人には出ない
  5  引き継ぎ：新しいキーは ichinyan-bowl-* の形・キットの許可リストに入る。ゴーストの控えは端末の中だけ
"""
import functools, http.server, json, os, pathlib, re, socketserver, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kyuppo_kit_pw as KIT
from playwright.sync_api import sync_playwright

REPO = pathlib.Path(__file__).resolve().parent.parent
SERVE = REPO.parent
URLPATH = os.environ.get('S20_URLPATH', REPO.name + '/')
J377 = json.loads((REPO / 'tests' / 'stages377.json').read_text(encoding='utf-8'))
NEW = J377['stages']                                   # 第3.77版で作りなおした面（rev 11。7・19・20面も入っている）
NEW40 = [d for d in NEW if int(d['id'][1:]) > 20]
J378 = json.loads((REPO / 'tests' / 'stages378.json').read_text(encoding='utf-8'))
OVR = {d['id']: d for d in J378['stages'] if int(d['id'][1:]) <= 40}     # 第3.78版で直した 1〜40面（22・26 は rev 12。33・39 は地図・rev はそのまま、ルートと★3 の課題だけ）
J380 = json.loads((REPO / 'tests' / 'stages380.json').read_text(encoding='utf-8'))
OVR.update({d['id']: d for d in J380['stages'] if int(d['id'][1:]) <= 40})     # 第3.80版でまた直した 1〜40面（26面：rev 14。おやつなしの2打の道）
REV12 = [i for i, d in OVR.items() if d['rev'] == 12]
J381 = json.loads((REPO / 'tests' / 'stages381.json').read_text(encoding='utf-8'))
OVR381 = {d['id']: d for d in J381['stages']}     # 第3.81版でまた直した面（一直線の直し：rev 15）
OVR.update({i: d for i, d in OVR381.items() if int(i[1:]) <= 40})
J382 = json.loads((REPO / 'tests' / 'stages382.json').read_text(encoding='utf-8'))
OVR382 = {d['id']: d for d in J382['stages']}     # 第3.82版でまた直した面（一直線の直し その2：rev 16）
OVR382.update({d['id']: d for d in json.loads((REPO / 'tests' / 'stages383.json').read_text(encoding='utf-8'))['stages']})   # 第3.83版でまた直した面（一直線の直し その3：rev 17）も 同じあつかい（test_web_audit383.py の決まりで見る）
OVR382.update({d['id']: d for d in json.loads((REPO / 'tests' / 'stages384.json').read_text(encoding='utf-8'))['stages']})   # 第3.84版でまた直した面（一直線の直し その4：rev 18）
OVR.update({i: d for i, d in OVR382.items() if int(i[1:]) <= 40})
REV14 = [i for i, d in OVR.items() if d['rev'] == 14]
REV15 = [i for i, d in OVR.items() if d['rev'] == 15]
REV16 = [i for i, d in OVR.items() if d['rev'] >= 16]   # 第3.82版（rev 16）・第3.83版（rev 17）
REVOF = lambda i: OVR[i]['rev'] if i in REV16 else 15 if i in REV15 else 14 if i in REV14 else 12 if i in REV12 else 11
_ovr = lambda d: dict(OVR[d['id']], **({'intro': d['intro']} if d.get('intro') and 'intro' not in OVR[d['id']] else {})) if d['id'] in OVR382 else OVR.get(d['id'], d)   # 名札の一言は前のまま
KEEP376 = [_ovr(d) for d in J377['keep376']]   # 第3.76版の面（第3.82版でまた直した面は 新しい形）
NEW = [_ovr(d) for d in NEW]; NEW40 = [_ovr(d) for d in NEW40]
DATA = sorted(NEW40 + KEEP376, key=lambda d: d['id'])   # 21〜40面のうち 作りなおした面ぜんぶ
BOT_JS = (REPO / 'tests' / 'stages20_bot.js').read_text(encoding='utf-8') + '\n' + (REPO / 'tests' / 'stages40_bot.js').read_text(encoding='utf-8')
SAVE_KEY, GHOST_KEY = 'ichinyan-bowl-save-v3', 'ichinyan-bowl-ghost'
ARCH6, GH_ARCH6, NOTE6 = 'ichinyan-bowl-arch-s40-v376', 'ichinyan-bowl-ghost-arch376', 'ichinyan-bowl-s40-note'
ARCH, GH_ARCH, NOTE = 'ichinyan-bowl-arch-s40-v377', 'ichinyan-bowl-ghost-arch377', 'ichinyan-bowl-s40b-note'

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
KEEP_REV = {'b03': 4, 'b04': 4, 'n010': 10, 'b09': 2}   # 第3.80版：81面も作りなおしたので、「変えていない面」の例を 81面からボス b09 に変えた
with sync_playwright() as pw:
    b = pw.chromium.launch()
    print('[1 21〜40面が読みこめる・名札の一言]')
    ctx, pg, errs = open_page(b)
    info = pg.evaluate("""(IDX)=>{ const g=__game,G=g.G; return IDX.map(i=>{ const s=g.STAGES[i]; g.G.screen='home'; g.loadCourse(i);
      return { id:s.id, name:s.name, par:s.par, rev:g.STAGE_REV.get(s.id), W:G.W, H:G.H, en:G.enemies.length, hint:document.getElementById('introHint').hidden?null:document.getElementById('introHint').textContent,
        intro:document.getElementById('introName').textContent, rt:!!g.HIO_ROUTES[s.id], ch:g.STAGE_CH[s.id]||null, gim:g.INTRO_GIM[s.id]||null, ng:s.newGimmick||null, na:s.needAbil||null, abk:(g.HIO_ROUTES[s.id]||{}).abk||null, map:s.map }; }); }""", IDX)
    ok(len(DATA) == 20 and [d['id'] for d in DATA] == ['n%03d' % k for k in range(21, 41)], '21〜40面は ぜんぶ作りなおした面（20面）', [d['id'] for d in DATA])
    for d, x in zip(DATA, info):
        n = int(d['id'][1:])
        good = x['id'] == d['id'] and x['name'] == d['name'] and x['intro'] == d['name'] and x['par'] == 2 and x['rev'] == d['rev'] and x['W'] == len(d['map'][0]) and x['H'] == len(d['map']) and x['en'] >= 3 and x['rt'] and x['ch'] == d['ch'] and x['ng'] == d.get('newGimmick') and x['na'] == d.get('needAbil')
        ok(good, '%d面「%s」が読みこめる（%dx%d・敵 %d 体・rev %d・ルートあり）' % (n, d['name'], x['W'], x['H'], x['en'], d['rev']), x)
        if d.get('intro'): ok(x['hint'] == d['intro'] and x['gim'] == d['intro'], '%d面の名札の一言「%s」' % (n, d['intro']), x['hint'])
        else: ok(x['gim'] is None, '%d面は名札の一言なし（仕掛けが初めて出る面だけ）' % n, x['hint'])
        if d.get('needAbil'): ok(x['abk'] == d['needAbil'] and d['route']['c'][5] is not None and d['ch'] == ['abil'], '%d面：おやつ（%s）の面。ルートは おやつを使う・★3 は「おやつを使ってクリア」' % (n, d['needAbil']), x['abk'])
    ok(all(d['rev'] == REVOF(d['id']) for d in NEW) and all(d['rev'] == (REVOF(d['id']) if d['id'] in REV16 else 10) for d in KEEP376), '第3.77版で作りなおした面は rev 11（第3.78版でまた直した %s は rev 12）・第3.76版のままの面は rev 10' % '・'.join(REV12))
    revs = pg.evaluate("(ids)=>ids.map(id=>__game.STAGE_REV.get(id))", list(KEEP_REV))
    ok(revs == list(KEEP_REV.values()), '変えていない面（ボス・10面・ボス b09。第3.84版で 18面も作りなおしたので 例を 10面に）は rev が前のまま', revs)
    gim = pg.evaluate("__game.STAGES.slice(20,40).map(s=>s.newGimmick||'')")
    ok(gim == ['lawn', 'spike', 'conv', 'air', 'stone', 'jump', 'dash', '', '', '', 'togebo', '', '', 'togebo2', '', '', '', '', '', ''], '仕掛けが初めて出る順は同じ', gim)
    na = pg.evaluate("__game.STAGES.slice(20,40).map(s=>s.needAbil||'')")
    ok(na == ['', '', '', '', 'stone', 'jump', 'dash'] + [''] * 13, 'おやつの面（25 おもち・26 ポップコーン・27 ラムネ）は同じ', na)
    names = pg.evaluate("__game.STAGES.map(s=>s.name)"); ok(len(set(names)) == 100, '名前が100面ぜんぶちがう')
    ok(pg.evaluate("__game.STAGES.length") == 100 and pg.evaluate("__game.STAGES.map(s=>s.id).slice(20,41).join()") == ','.join('n%03d' % k for k in range(21, 42)), '面の数（100）と並びは同じ')
    # コンベアは カップまで運ばない：コンベアのマスの上・流れの先（出口からまっすぐ3マス）に敵（＝カップになるもの）を置かない
    DIRS = {'n': (0, -1), 's': (0, 1), 'w': (-1, 0), 'e': (1, 0)}; bad = []
    for d in DATA:
        mp = d['map']
        for j, row in enumerate(mp):
            for i, ch in enumerate(row):
                if ch not in DIRS: continue
                dx, dy = DIRS[ch]; x, y = i + dx, j + dy
                while 0 <= y < len(mp) and 0 <= x < len(mp[0]) and mp[y][x] == ch: x += dx; y += dy
                for k in range(3):
                    xx, yy = x + dx * k, y + dy * k
                    if 0 <= yy < len(mp) and 0 <= xx < len(mp[0]):
                        if mp[yy][xx] in '# W': break
                        if mp[yy][xx] in 'rctkfgjzp': bad.append((d['id'], xx, yy))
    ok(not bad, 'コンベアの流れの先に敵（カップ）を置いていない（コンベアまかせでカップに入らない）', bad)

    print('[2 入っているルートで どの面もホールインワン・★3 も取れる]')
    for i, d in zip(IDX, DATA):
        r = pg.evaluate("""(i)=>{ const g=__game,G=g.G; G.screen='home'; g.loadCourse(i); let n=0; while(G.phase==='intro'&&n<1000){ g.update(1/60); n++; }
          const rt=g.HIO_ROUTES[G.stage.id], a=rt.a*Math.PI/180; g.shoot({x:Math.cos(a),y:Math.sin(a)}, rt.p, g.routeOpts(rt.c)); n=0;
          while(G.screen==='play'&&n<6000){ g.update(1/60); n++; }
          const rec=g.save().stages[G.stage.id]||{}; return { screen:G.screen, strokes:G.strokes, best:rec.best, hio:rec.hio, ch3:!!rec.ch3, rev:rec.rev, ab:!!G.abilityUsed }; }""", i)
        ok(r['screen'] == 'clear' and r['strokes'] == 1 and r['best'] == 1 and r['hio'] is True and r['rev'] == d['rev'], '%d面：ルートの1打でホールインワン（記録に HIO）' % (i + 1), r)
        ok(r['ch3'], '%d面：★3 の課題（%s）もルートで取れる' % (i + 1, d['ch']), r)
    ok(not errs, 'ここまで エラー 0', errs)
    ctx.close()

    print('[3 bot が どの面も打数の中でクリア（6回ずつ）]')
    ctx, pg, errs = open_page(b); pg.add_script_tag(content=BOT_JS)
    for i, d in zip(IDX, DATA):
        rs = [pg.evaluate("([i,lv,seed])=>S20BOT.botAb(__game.STAGES[i], lv, seed, 3, 0.03)", [i, 1, 1000 + k]) for k in range(6)]
        ok(all(r['clear'] and r['strokes'] <= 6 for r in rs), '%d面：bot が 6回ともクリア（%s 打）' % (i + 1, [r['strokes'] for r in rs]), rs)
    ok(not errs, 'bot エラー 0', errs)
    ctx.close()

    print('[4 記録：前の記録は写して残す・新しく始まる・お知らせは1回]')
    def seed(OLD, GH, extra=''):
        return """try{ if(!localStorage.getItem('__seed')){ localStorage.setItem('__seed','1'); localStorage.setItem('%s', %s); localStorage.setItem('%s', %s); localStorage.setItem('ichinyan-bowl-skin','yu'); localStorage.setItem('ichinyan-bowl-skin363','1'); localStorage.setItem('ichinyan-bowl-cal', '{"keep":1}'); localStorage.setItem('ichinyan-bowl-login-v1', JSON.stringify({d:'2099-01-01',n:1,wk:0})); %s } }catch(e){}""" % (SAVE_KEY, json.dumps(json.dumps(OLD)), GHOST_KEY, json.dumps(json.dumps(GH)), extra)
    NEWIDS = [d['id'] for d in NEW]; K376 = [d['id'] for d in J377['keep376']]
    OLDREV = {'n022': 3, 'n024': 3, 'n025': 4, 'n026': 4, 'n027': 4, 'n033': 3, 'n035': 3, 'n036': 5, 'n037': 5, 'n039': 5, 'n040': 4}
    # --- 第3.76版の記録（1〜20面と 第3.76版の9面は rev 10・ほかは前の rev）。第3.76版のお知らせは もう見た ---
    OLD = {'stages': {'n001': {'best': 1, 'hio': True, 'bestScore': 1500, 'rev': 10, 'ch3': True}, 'b03': {'best': 3, 'hio': False, 'bestScore': 400, 'rev': 4}, 'n041': {'best': 2, 'hio': False, 'bestScore': 444, 'rev': 12}}, 'sc': 2, 'pm': 1700000000000, 'skin': 'yu'}
    for k in range(2, 21): OLD['stages']['n%03d' % k] = {'best': 2, 'hio': k == 19, 'bestScore': 100 + k, 'rev': 10}
    for k in range(21, 41): OLD['stages']['n%03d' % k] = {'best': 2 + k % 2, 'hio': False, 'bestScore': 200 + k, 'rev': OLDREV.get('n%03d' % k, 10)}
    OLD['stages']['n022'].update(best=1, hio=True, ch3=True, rh=2); OLD['stages']['n023']['rb'] = 1
    GH = {'v': 1, 's': {'n021': {'r': 10, 'n': 1, 'sc': 900, 'd': [0.05], 'p': [[[1.5, 1.5, 0], [2.5, 2.5, 0]]]}, 'n022': {'r': 3, 'n': 2, 'sc': 700, 'd': [0.05], 'p': [[[1.5, 1.5, 0], [2.5, 2.5, 0]]]},
                        'n023': {'r': 10, 'n': 1, 'sc': 800, 'd': [0.05], 'p': [[[1.5, 1.5, 0], [2.5, 2.5, 0]]]}, 'n041': {'r': 12, 'n': 2, 'sc': 700, 'd': [0.05], 'p': [[[1.5, 1.5, 0], [2.5, 2.5, 0]]]}}}
    ctx, pg, errs = open_page(b, init=seed(OLD, GH, "localStorage.setItem('%s','1'); localStorage.setItem('ichinyan-bowl-s20-note','1');" % NOTE6))
    sv = pg.evaluate("__game.save()")
    ok(all(sv['stages'][i] == {'best': None, 'hio': False, 'bestScore': None, 'rev': REVOF(i)} for i in NEWIDS), '第3.77版で作りなおした面（%d面）：クリア済みのまま ベスト・HIO・得点・ルートの印は新しく始まる' % len(NEWIDS), [sv['stages']['n022'], sv['stages']['n019']])
    ok(all(sv['stages'][k] == OLD['stages'][k] for k in ['n001', 'n006', 'n010', 'b03', 'n041'] + [k for k in K376 if k not in REV16]) and all(sv['stages'][k] == {'best': None, 'hio': False, 'bestScore': None, 'rev': REVOF(k)} for k in K376 if k in REV16), '変えていない面（1・6・10面・第3.76版の面・ボス・41面）の記録はそのまま', [sv['stages']['n021'], sv['stages']['n041']])
    ok(pg.evaluate("__game.nextStageIndex()") == 41, '進み（開いた面）はそのまま：次は42面', pg.evaluate("__game.nextStageIndex()"))
    ar = json.loads(pg.evaluate("localStorage.getItem('%s')" % ARCH) or 'null')
    ok(ar and sorted(ar['stages']) == sorted(NEWIDS) and all(ar['stages'][i] == OLD['stages'][i] for i in NEWIDS), '前の記録は %s に そのまま残る（作りなおした面だけ）' % ARCH, ar and sorted(ar['stages']))
    ar8 = json.loads(pg.evaluate("localStorage.getItem('ichinyan-bowl-arch-s60-v378')") or 'null')
    ok((ar8 is None and not REV12) or (ar8 and sorted(ar8['stages']) == sorted(REV12)), '第3.78版でまた直した面（%s）の前の記録は 第3.78版の控えにも残る' % '・'.join(REV12), ar8 and sorted(ar8['stages']))
    ok(pg.evaluate("localStorage.getItem('%s')" % ARCH6) is None, '第3.76版の控え（%s）は 新しく作らない（もう rev 10 の面は そのまま）' % ARCH6)
    gh = pg.evaluate("()=>{ __game.ghLoad(); return [JSON.parse(localStorage.getItem('%s')||'null'), JSON.parse(localStorage.getItem('%s')||'null')]; }" % (GH_ARCH, GHOST_KEY))
    gh8 = json.loads(pg.evaluate("localStorage.getItem('ichinyan-bowl-ghost-arch378')") or 'null')
    gh82 = json.loads(pg.evaluate("localStorage.getItem('ichinyan-bowl-ghost-arch382')") or 'null')
    if 'n023' in REV16 and gh82: gh[0] = gh[0] or {'v': 1, 's': {}}; gh[0]['s'].setdefault('n023', gh82['s'].get('n023'))   # 第3.82版でまた直した23面の前のゴーストは 第3.82版の控えに入る（新しい控えを先に見る決まり）
    if 'n022' in REV12 and gh8 and gh[0]: gh[0]['s'].setdefault('n022', gh8['s'].get('n022'))   # 第3.78版でまた直した22面の前のゴーストは 第3.78版の控えに入る
    gh84 = json.loads(pg.evaluate("localStorage.getItem('ichinyan-bowl-ghost-arch384')") or 'null')
    if gh84 and gh84['s'].get('n022'): gh[0] = gh[0] or {'v': 1, 's': {}}; gh[0]['s']['n022'] = gh84['s']['n022']   # 第3.84版でまた直した22面の前のゴーストは 第3.84版の控えに入る（新しい控えを先に見る決まり）
    ok(gh[0] and gh[0]['s'].get('n022') == GH['s']['n022'] and gh[0]['s'].get('n023') == GH['s']['n023'] and 'n022' not in gh[1]['s'] and 'n023' not in gh[1]['s'] and (gh84 and gh84['s'].get('n021') == GH['s']['n021'] and 'n021' not in gh[1]['s']) and gh[1]['s'].get('n041') == GH['s']['n041'],
       '前のゴースト（22・23面）は %s に残り、21・41面のゴーストはそのまま' % GH_ARCH, gh)
    ok(pg.evaluate("localStorage.getItem('ichinyan-bowl-skin')") == 'yu' and pg.evaluate("localStorage.getItem('ichinyan-bowl-cal')") == '{"keep":1}', 'きせかえ・カレンダーはさわらない')
    ok(pg.evaluate("localStorage.getItem('%s')" % NOTE) == '0', 'お知らせは まだ（ホームで出す）')
    to_home(pg)
    pg.wait_for_function("()=>!document.getElementById('s20Pop').hidden", timeout=5000)
    txt = pg.locator('#s20Pop').inner_text()
    T1 = '21〜100面が新しくなりました' if REV14 else '21〜60面が新しくなりました' if REV12 else '21〜40面が新しくなりました'   # 第3.80版でまた直した面（26面）の記録があると、第3.80版のお知らせとまとめて「21〜100面」になる
    ok(txt.strip().startswith(T1) and '消さずに' in txt and ('ステージ 21〜100 を' if REV14 else 'ステージ 21〜60 を' if REV12 else 'ステージ 21〜40 を') in txt, 'ホームで「%s」が出る（第3.77版・第3.78版のお知らせは1つにまとめる）' % T1, txt)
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
    r = pg.evaluate("""()=>{ const g=__game,G=g.G; g.loadCourse(21); let n=0; while(G.phase==='intro'&&n<1000){ g.update(1/60); n++; } const rt=g.HIO_ROUTES.n022, a=rt.a*Math.PI/180; g.shoot({x:Math.cos(a),y:Math.sin(a)}, rt.p, g.routeOpts(rt.c)); n=0; while(G.screen==='play'&&n<6000){ g.update(1/60); n++; } return g.save().stages.n022; }""")
    ok(r['best'] == 1 and r['hio'] is True and r['rev'] == REVOF('n022'), '新しい22面でホールインワン → 新しい記録が入る', r)
    ok(json.loads(pg.evaluate("localStorage.getItem('%s')" % ARCH)) == ar, '控えはそのまま')
    ok(not errs, '再読みこみ エラー 0', errs)
    ctx.close()
    # --- 第3.75版の記録（1〜20面は rev 10・21面からは前の rev）：第3.76版と第3.77版のお知らせを 1つにまとめる ---
    OLD1 = {'stages': {'n001': {'best': 1, 'hio': True, 'bestScore': 1500, 'rev': 10}, 'n021': {'best': 1, 'hio': True, 'bestScore': 900, 'rev': 3}, 'n022': {'best': 2, 'hio': False, 'bestScore': 700, 'rev': 3}, 'n023': {'best': 3, 'hio': False, 'bestScore': 300, 'rev': 4}}, 'sc': 2}
    for k in range(2, 21): OLD1['stages']['n%03d' % k] = {'best': 2, 'hio': False, 'bestScore': 100, 'rev': 10}
    ctx, pg, errs = open_page(b, init=seed(OLD1, {'v': 1, 's': {'n021': {'r': 3, 'n': 1, 'sc': 900, 'd': [0.05], 'p': [[[1.5, 1.5, 0], [2.5, 2.5, 0]]]}}}))
    sv = pg.evaluate("__game.save()")
    ok(sv['stages']['n021'] == {'best': None, 'hio': False, 'bestScore': None, 'rev': REVOF('n021')} and sv['stages']['n022']['rev'] == REVOF('n022') and sv['stages']['n022']['best'] is None and sv['stages']['n001'] == OLD1['stages']['n001'], '第3.75版の記録：21面（rev 10）・22面（rev 11）は新しく始まる・1面はそのまま', [sv['stages']['n021'], sv['stages']['n022']])
    to_home(pg)
    pg.wait_for_function("()=>!document.getElementById('s20Pop').hidden", timeout=5000)
    txt = pg.locator('#s20Pop').inner_text()
    T1b = '21〜60面が新しくなりました' if REV12 else '21〜40面が新しくなりました'   # この記録には 26面が無い → 第3.80版のお知らせは まざらない
    ok(txt.strip().startswith(T1b), '第3.75版の記録：お知らせは1つ「%s」' % T1b, txt)
    ok(pg.evaluate("[localStorage.getItem('%s'), localStorage.getItem('%s'), localStorage.getItem('ichinyan-bowl-s20-note')]" % (NOTE6, NOTE)) == ['1', '1', None], '第3.76版・第3.77版の両方に「出した」の印（1〜20面のお知らせは関係なし）')
    a2 = pg.evaluate("[JSON.parse(localStorage.getItem('%s')).stages, JSON.parse(localStorage.getItem('%s')).stages]" % (ARCH6, ARCH))
    ok(a2[0].get('n021') == OLD1['stages']['n021'] and a2[1].get('n022') == OLD1['stages']['n022'] and a2[1].get('n023') == OLD1['stages']['n023'] and 'n021' not in a2[1] and a2[1].get('n019') == OLD1['stages']['n019'], '控え：21面は第3.76版のキーに・22・23・19面は第3.77版のキーに残る', a2)
    g2 = pg.evaluate("()=>{ __game.ghLoad(); return JSON.parse(localStorage.getItem('%s')||'null'); }" % GH_ARCH6)
    g84 = json.loads(pg.evaluate("localStorage.getItem('ichinyan-bowl-ghost-arch384')") or 'null'); ok((g2 and 'n021' in g2['s']) or (g84 and 'n021' in g84['s']), '21面の前のゴーストは 控えに残る（第3.84版でまた直したので 第3.84版の控え）', [g2, g84])
    pg.mouse.click(30, 800); pg.wait_for_timeout(400)
    ok(pg.evaluate("document.getElementById('s20Pop').hidden"), 'とじたあと 2つ目のお知らせは出ない')
    ok(not errs, '第3.75版 エラー 0', errs)
    ctx.close()
    # --- 第3.74版までの記録（1〜20面も前のまま）：お知らせは1つにまとめる ---
    OLD2 = {'stages': {'n001': {'best': 1, 'hio': True, 'bestScore': 1500, 'rev': 1}, 'n021': {'best': 2, 'hio': False, 'bestScore': 900, 'rev': 3}, 'n022': {'best': 2, 'hio': False, 'bestScore': 700, 'rev': 3}}, 'sc': 2}
    ctx, pg, errs = open_page(b, init=seed(OLD2, {'v': 1, 's': {}}))
    to_home(pg)
    pg.wait_for_function("()=>!document.getElementById('s20Pop').hidden", timeout=5000)
    txt = pg.locator('#s20Pop').inner_text()
    T2 = '1〜60面が新しくなりました' if REV12 else '1〜40面が新しくなりました'
    ok(txt.strip().startswith(T2), '第3.74版までの記録：お知らせは1つにまとめて出る（%s）' % T2, txt)
    ok(pg.evaluate("[localStorage.getItem('%s'), localStorage.getItem('%s'), localStorage.getItem('ichinyan-bowl-s20-note')]" % (NOTE6, NOTE)) == ['1', '1', '1'], '3つとも「出した」の印')
    a2 = pg.evaluate("[JSON.parse(localStorage.getItem('%s')).stages.n021.best, JSON.parse(localStorage.getItem('%s')).stages.n022.best, JSON.parse(localStorage.getItem('ichinyan-bowl-arch-s20-v375')).stages.n001.best]" % (ARCH6, ARCH))
    ok(a2 == [2, 2, 1], '控えは それぞれのキーに残る（21面は v376・22面は v377・1面は s20）', a2)
    pg.mouse.click(30, 800); pg.wait_for_timeout(400)
    ok(pg.evaluate("document.getElementById('s20Pop').hidden"), 'とじたあと 2つ目のお知らせは出ない')
    ok(not errs, 'まとめ エラー 0', errs)
    ctx.close()
    # はじめての人
    ctx, pg, errs = open_page(b)
    to_home(pg); pg.wait_for_timeout(500)
    st = pg.evaluate("[document.getElementById('s20Pop').hidden, localStorage.getItem('%s'), localStorage.getItem('%s'), localStorage.getItem('%s'), localStorage.getItem('%s')]" % (NOTE, ARCH, GH_ARCH, NOTE6))
    ok(st == [True, None, None, None, None], 'はじめての人：お知らせなし・控えなし', st)

    print('[5 引き継ぎのキー]')
    rx = re.compile(r'^ichinyan-bowl-[a-z0-9-]{1,40}$')
    ok(all(rx.match(k) for k in (ARCH, GH_ARCH, NOTE)), '新しいキーは ichinyan-bowl-* の形（引き継ぎコードのキーの形）')
    src = (REPO / 'index.html').read_text(encoding='utf-8')
    ok('const XF_SKIP = ["ichinyan-bowl-ghost", "ichinyan-bowl-ghost-arch375", "ichinyan-bowl-ghost-arch376", "ichinyan-bowl-ghost-arch377", "ichinyan-bowl-ghost-arch378", "ichinyan-bowl-ghost-arch379", "ichinyan-bowl-ghost-arch380", "ichinyan-bowl-ghost-arch381", "ichinyan-bowl-ghost-arch382", "ichinyan-bowl-ghost-arch383", "ichinyan-bowl-ghost-arch384"]' in src and 'const XF_LOCAL = ["ichinyan-bowl-cal"]' in src, 'ゴーストの控えは端末の中だけ・カレンダーは今までどおり出さない')
    kit = pg.evaluate("""()=>{ const R=window.KyuppoBrand&&KyuppoBrand.records; if(!R||!R.isGameKey) return null; return ['%s','%s','ichinyan-bowl-cal','ichinyan-bowl-save-v3'].map(k=>!!R.isGameKey(k)); }""" % (ARCH, NOTE))
    ok(kit is None or kit == [True, True, False, True], 'キュッポ工房キットの許可リスト：控え・お知らせの印は入る／カレンダーは入らない', kit)
    if kit is None: print('  （キットが読めないので キットの確かめはとばした）')
    ok(not errs, '引き継ぎ エラー 0', errs)
    ctx.close()
    b.close()

print('\n' + ('すべて OK' if not fails else 'NG %d 件: ' % len(fails) + ' / '.join(fails)))
sys.exit(1 if fails else 0)
