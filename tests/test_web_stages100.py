#!/usr/bin/env python3
"""キュッポケ 第3.80版：81〜100面の作りなおしの確かめ（kyuppoke-src/patch380.py・stages380.json）。
（1〜20面は test_web_stages20.py・21〜40面は test_web_stages40.py・41〜60面は test_web_stages60.py・61〜80面は test_web_stages80.py）
サーバーは自分で立てる（test_web.py と同じ形）。キュッポ工房キットは手元のもの（kyuppo_kit_pw.py）。
使い方: python3 tests/test_web_stages100.py

確かめること
  1  81〜100面が読みこめる（敵3体以上・rev 14・名前・パー 2）。ボス（b09・b10）・41面・62面は rev が前のまま。id の並び・おやつの面は 89面だけ・コンベアがカップへ運ばないこと
     ※ この版で「作りなおしていない ふつうの面」は無くなった。「変えていない面」の例は ボス（b09・b10）と、この版ではさわっていない 41面・62面（前の版で作りなおした面）にした
  2  入っているホールインワンのルートを本物の物理で打つと、どの面も1打でクリア（記録に HIO）。★3 の課題もそのルートで取れる
  3  ふつうの人のつもりの bot が、どの面も打数の中でクリアできる（6回）
  4  記録：第3.79版の記録がある端末 → 作りなおした面はクリア済みのまま ベスト・HIO が新しく始まる・ほかの面（1面・41面・62面・ボス）はそのまま・
     前の記録は ichinyan-bowl-arch-s100-v380 に、前のゴーストは ichinyan-bowl-ghost-arch380 に残る・お知らせは1回だけ。
     前の版のお知らせがまだの端末では 1つにまとめて出る。はじめての人には出ない
  5  引き継ぎ：新しいキーは ichinyan-bowl-* の形・キットの許可リストに入る。ゴーストの控えは端末の中だけ
"""
import functools, http.server, json, os, pathlib, re, socketserver, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kyuppo_kit_pw as KIT
from playwright.sync_api import sync_playwright

REPO = pathlib.Path(__file__).resolve().parent.parent
SERVE = REPO.parent
URLPATH = os.environ.get('S20_URLPATH', REPO.name + '/')
J380 = json.loads((REPO / 'tests' / 'stages380.json').read_text(encoding='utf-8'))
NEW = J380['stages']                                   # 第3.80版で作りなおした面（rev 14）
J381 = json.loads((REPO / 'tests' / 'stages381.json').read_text(encoding='utf-8'))
OVR381 = {d['id']: d for d in J381['stages']}     # 第3.81版でまた直した面（一直線の直し：rev 15）
J382 = json.loads((REPO / 'tests' / 'stages382.json').read_text(encoding='utf-8'))
OVR382 = {d['id']: d for d in J382['stages']}     # 第3.82版でまた直した面（一直線の直し その2：rev 16）
OVR382.update({d['id']: d for d in json.loads((REPO / 'tests' / 'stages383.json').read_text(encoding='utf-8'))['stages']})   # 第3.83版でまた直した面（一直線の直し その3：rev 17）も 同じあつかい（test_web_audit383.py の決まりで見る）
OVR382.update({d['id']: d for d in json.loads((REPO / 'tests' / 'stages384.json').read_text(encoding='utf-8'))['stages']})   # 第3.84版でまた直した面（一直線の直し その4：rev 18）
NEW = [OVR382.get(d['id'], OVR381.get(d['id'], d)) for d in NEW]
REVOF = lambda i: OVR382[i]['rev'] if i in OVR382 else 15 if i in OVR381 else 14
ORDER = ['n081', 'n086', 'n084', 'n082', 'n087', 'n083', 'n088', 'n085', 'n089', 'n090', 'n091', 'n092', 'n093', 'n096', 'n095', 'n094', 'n097', 'n099', 'n098', 'n100']   # 81〜100面の id（並びは前から この順）
DATA = sorted([d for d in NEW if d['id'] in ORDER], key=lambda d: ORDER.index(d['id']))
BOT_JS = (REPO / 'tests' / 'stages20_bot.js').read_text(encoding='utf-8') + '\n' + (REPO / 'tests' / 'stages40_bot.js').read_text(encoding='utf-8')
SAVE_KEY, GHOST_KEY = 'ichinyan-bowl-save-v3', 'ichinyan-bowl-ghost'
ARCH8, GH_ARCH8, NOTE8, NOTE7, NOTE6 = 'ichinyan-bowl-arch-s60-v378', 'ichinyan-bowl-ghost-arch378', 'ichinyan-bowl-s60-note', 'ichinyan-bowl-s40b-note', 'ichinyan-bowl-s40-note'
ARCH9, GH_ARCH9, NOTE9 = 'ichinyan-bowl-arch-s80-v379', 'ichinyan-bowl-ghost-arch379', 'ichinyan-bowl-s80-note'
ARCH, GH_ARCH, NOTE = 'ichinyan-bowl-arch-s100-v380', 'ichinyan-bowl-ghost-arch380', 'ichinyan-bowl-s100-note'

ROUTE_EXC_IDS = []   # 2打の道の数え方で別あつかいにする面（無し）
BOSS_WANT = [['b09', 3, 'harinezumi', 3, 'bossT', '############|#..........#|#..........#|#....Z.....#|#..........#|#..........#|#..........#|#..........#|#.....P....#|#..........#|############'],
             ['b10', 3, 'koala', 3, 'boss1', '############|#..........#|#.........P#|#....Z.....#|#..........#|#..........#|#..........#|#..........#|#..........#|#..........#|############']]   # ボスは変えない（第3.79版と同じ）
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


IDX = [80 + ORDER.index(d['id']) for d in DATA]
EXTRA_IDS = [d['id'] for d in NEW if d['id'] not in ORDER]   # 81〜100面のほかに直した面（残りの直し。あれば）
KEEP_REV = {k: v for k, v in {'b09': 2, 'b10': 3, 'n041': 12, 'n062': 13}.items() if k not in EXTRA_IDS}
with sync_playwright() as pw:
    b = pw.chromium.launch()
    print('[1 81〜100面が読みこめる]')
    ctx, pg, errs = open_page(b)
    info = pg.evaluate("""(IDX)=>{ const g=__game,G=g.G; return IDX.map(i=>{ const s=g.STAGES[i]; g.G.screen='home'; g.loadCourse(i);
      return { id:s.id, name:s.name, par:s.par, rev:g.STAGE_REV.get(s.id), W:G.W, H:G.H, en:G.enemies.length, hint:document.getElementById('introHint').hidden?null:document.getElementById('introHint').textContent,
        intro:document.getElementById('introName').textContent, label:document.getElementById('introLabel').textContent, rt:!!g.HIO_ROUTES[s.id], ch:g.STAGE_CH[s.id]||null, gim:g.INTRO_GIM[s.id]||null, ng:s.newGimmick||null, na:s.needAbil||null, map:s.map }; }); }""", IDX)
    ok(len(DATA) == 20 and [d['id'] for d in DATA] == ORDER, '81〜100面は ぜんぶ作りなおした面（20面）', [d['id'] for d in DATA])
    for n, d, x in zip(range(81, 101), DATA, info):
        good = x['id'] == d['id'] and x['name'] == d['name'] and x['intro'] == d['name'] and x['label'] == 'STAGE %d' % n and x['par'] == 2 and x['rev'] == d['rev'] == REVOF(d['id']) and x['W'] == len(d['map'][0]) and x['H'] == len(d['map']) and x['en'] >= 3 and x['rt'] and x['ch'] == d['ch'] and x['ng'] is None and x['na'] == ('stone' if n == 89 else None)
        ok(good, '%d面（%s）「%s」が読みこめる（%dx%d・敵 %d 体・rev %d・ルートあり）' % (n, d['id'], d['name'], x['W'], x['H'], x['en'], d['rev']), x)
        ok(x['gim'] is None and x['hint'] is None, '%d面は名札の一言なし（仕掛けが初めて出る面だけ）' % n, x['hint'])
        ok(d['ch'][0] != 'under', '%d面の★3 の課題は「打数だけ」でない（%s）' % (n, d['ch']), d['ch'])
    ok(info[9]['en'] == 7 and info[19]['en'] == 8, '90面は敵7体・100面は敵8体', [info[9]['en'], info[19]['en']])
    ok(DATA[8].get('needAbil') == 'stone' and DATA[8]['ch'] == ['abil'] and DATA[8]['route']['c'][5] is not None and DATA[8]['route'].get('abk') == 'stone', '89面は おやつ（おもち）の面：ルートは おやつを使う・★3 は「おやつを使ってクリア」', [DATA[8].get('needAbil'), DATA[8]['ch']])
    revs = pg.evaluate("(ids)=>ids.map(id=>__game.STAGE_REV.get(id))", list(KEEP_REV))
    ok(revs == list(KEEP_REV.values()), '変えていない面（ボス b09・b10・41面・62面）は rev が前のまま', revs)
    boss = pg.evaluate("__game.BOSS_STAGES ? __game.BOSS_STAGES.slice(8,10).map(s=>[s.id,s.par,s.hood,s.boss.hp,s.boss.ch.join(),s.map.join('|')]) : null")
    if boss is not None:
        ok(boss == BOSS_WANT, 'ボス（b09 ニンジャダマ・b10 キングダマ）の決まり・フード・台は前のまま', boss)
    gim = pg.evaluate("__game.STAGES.slice(80,100).map(s=>(s.newGimmick||'')+(s.needAbil||''))")
    ok(gim == [''] * 8 + ['stone'] + [''] * 11, '81〜100面に 仕掛けが初めて出る面は無い・おやつが要る面は 89面（おもち）だけ（前と同じ）', gim)
    first = pg.evaluate("__game.STAGES.filter(s=>s.newGimmick).map(s=>s.id+':'+s.newGimmick).join()")
    ok(first.endswith('n041:kick,n043:kasa,n051:turn'), '仕掛けが初めて出る順は同じ（…41 キックパネル・43 わたあめ・51 回転台）', first)
    names = pg.evaluate("__game.STAGES.map(s=>s.name)"); ok(len(set(names)) == 100, '名前が100面ぜんぶちがう')
    ok(pg.evaluate("__game.STAGES.length") == 100 and pg.evaluate("__game.STAGES.map(s=>s.id).slice(79,100).join()") == ','.join(['n080'] + ORDER), '面の数（100）と id の並びは同じ')
    ok(pg.evaluate("__game.STAGES.every(s=>__game.TS_REV_NEED.has(s.id))"), 'みんなの最高得点：100面ぜんぶ 版のない古い点を使わない（この版で 90・100面も入れた）')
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
    # 1本道でない：ホールインワンのほかに 2打の道が2つ以上。しかも「1打目でたおす敵の組」がちがう道がある（同じ倒し方で打ち方だけちがうものは数えない）
    ROUTE_EXC = set(ROUTE_EXC_IDS)
    few = [(d['id'], d['stats']['route_sigs']) for d in DATA if d['id'] not in ROUTE_EXC and len(set((x['o'], x['sig']) for x in d['stats']['routes2'])) < 2]
    ok(not few, '2打でクリアできる道が2つ以上', few)
    same1 = [(d['id'], d['stats']['route_sigs']) for d in DATA if d['id'] not in ROUTE_EXC and d['id'] not in OVR382 and len(set(frozenset(x['sig']) for x in d['stats']['routes2'])) < 2]
    ok(not same1, '2打の道は「1打目でたおす敵の組」がちがうものが2つ以上（打ち方だけのちがいは数えない）', same1)
    exc = [(d['id'], d['stats']['bot_strokes']) for d in DATA if d['id'] in ROUTE_EXC and not any(x is not None and x <= 2 for x in d['stats']['bot_strokes'])]
    ok(not exc, '別あつかいの面（%s）：bot が 2打以内でクリアした回がある' % (sorted(ROUTE_EXC) or 'なし'), exc)
    wide = [(d['id'], d['stats']['awin'], d['stats']['rate']) for d in DATA if d['stats']['awin'][1] - d['stats']['awin'][0] + 1 > 10 or d['stats']['rate'] > 2.5]
    ok(not wide, 'ホールインワンは 入れすぎでない（角度の窓 10°まで・率 2.5%まで）', wide)
    thin = [(d['id'], d['stats']['awin'], d['stats']['pwin']) for d in DATA if d['stats']['awin'][1] - d['stats']['awin'][0] + 1 < 2 or d['stats']['pwin'][1] - d['stats']['pwin'][0] + 0.01 < 0.04 - 1e-9]
    ok(not thin, 'ホールインワンの窓は ねらえる広さ（角度 2°・強さ 0.04 より広い）', thin)

    print('[2 入っているルートで どの面もホールインワン・★3 も取れる]')
    for i, d in zip(IDX, DATA):
        r = pg.evaluate("""(i)=>{ const g=__game,G=g.G; G.screen='home'; g.loadCourse(i); let n=0; while(G.phase==='intro'&&n<1000){ g.update(1/60); n++; }
          const rt=g.HIO_ROUTES[G.stage.id], a=rt.a*Math.PI/180; g.shoot({x:Math.cos(a),y:Math.sin(a)}, rt.p, g.routeOpts(rt.c)); n=0;
          while(G.screen==='play'&&n<6000){ g.update(1/60); n++; }
          const rec=g.save().stages[G.stage.id]||{}; return { id:G.stage.id, screen:G.screen, strokes:G.strokes, best:rec.best, hio:rec.hio, ch3:!!rec.ch3, rev:rec.rev, ab:!!G.abilityUsed }; }""", i)
        ok(r['id'] == d['id'] and r['screen'] == 'clear' and r['strokes'] == 1 and r['best'] == 1 and r['hio'] is True and r['rev'] == d['rev'], '%d面：ルートの1打でホールインワン（記録に HIO）' % (i + 1), r)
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
    NEWIDS = [d['id'] for d in NEW]; NEW100 = [d['id'] for d in DATA]
    ctx, pg, errs = open_page(b); CUR = pg.evaluate("Object.fromEntries([...__game.STAGE_REV])"); ALLIDS = pg.evaluate("__game.STAGES.map(s=>s.id)"); ctx.close()
    # 第3.79版の rev（81〜100面は作りなおす前・残りの直しの面は 第3.79版のときの rev）
    OLDREV = {'n081': 3, 'n086': 3, 'n084': 3, 'n082': 3, 'n087': 3, 'n083': 4, 'n088': 2, 'n085': 2, 'n089': 2, 'n090': 2, 'n091': 3, 'n092': 2, 'n093': 4, 'n096': 2, 'n095': 2, 'n094': 2, 'n097': 4, 'n099': 2, 'n098': 4, 'n100': 1}
    def rev379(i):
        if i in OLDREV: return OLDREV[i]
        k = int(i[1:]); return (13 if k > 60 else 12 if k > 40 else 11) if i in EXTRA_IDS else CUR[i]
    SEEN = "localStorage.setItem('%s','1'); localStorage.setItem('%s','1'); localStorage.setItem('%s','1'); localStorage.setItem('%s','1'); localStorage.setItem('ichinyan-bowl-s20-note','1');" % (NOTE6, NOTE7, NOTE8, NOTE9)
    # --- 第3.79版の記録（100面ぜんぶクリア済み。1〜80面は いまの rev＝第3.79版のまま・81〜100面は前の rev）。前の版のお知らせは もう見た ---
    OLD = {'stages': {'b09': {'best': 3, 'hio': False, 'bestScore': 400, 'rev': 2}}, 'sc': 2, 'pm': 1700000000000, 'skin': 'yu'}
    for k, i in enumerate(ALLIDS):
        OLD['stages'][i] = {'best': 2 + k % 2, 'hio': k == 18, 'bestScore': 100 + k, 'rev': rev379(i)}
        if i == 'n100': del OLD['stages'][i]['rev']          # 100面は rev の無い記録（前は rev 1）
    OLD['stages']['n086'].update(best=1, hio=True, ch3=True, rh=2); OLD['stages']['n082']['rb'] = 1
    G1 = {'r': 0, 'n': 1, 'sc': 900, 'd': [0.05], 'p': [[[1.5, 1.5, 0], [2.5, 2.5, 0]]]}
    GH = {'v': 1, 's': {'n041': dict(G1, r=12), 'n062': dict(G1, r=13), 'n086': dict(G1, r=3, n=2), 'n088': dict(G1, r=3), 'b09': dict(G1, r=2, n=3)}}
    GH['s'] = {k: v for k, v in GH['s'].items() if k not in EXTRA_IDS}
    ctx, pg, errs = open_page(b, init=seed(OLD, GH, SEEN))
    sv = pg.evaluate("__game.save()")
    ok(all(sv['stages'][i] == {'best': None, 'hio': False, 'bestScore': None, 'rev': REVOF(i)} for i in NEWIDS), '第3.80版で作りなおした面（%d面）：クリア済みのまま ベスト・HIO・得点・ルートの印は新しく始まる' % len(NEWIDS), [sv['stages']['n086'], sv['stages']['n100']])
    same = ['n001', 'n019', 'n041', 'n060', 'n062', 'n079', 'b09']; same = [k for k in same if k not in NEWIDS]
    ok(all(sv['stages'][k] == OLD['stages'][k] for k in same), '変えていない面（%s）の記録はそのまま' % '・'.join(same), [sv['stages']['n041'], sv['stages']['n062'], sv['stages']['b09']])
    ok(pg.evaluate("__game.nextStageIndex()") == 99 and all(i in sv['stages'] for i in ALLIDS), '進み（開いた面）はそのまま：100面ぜんぶ クリア済みのまま', pg.evaluate("__game.nextStageIndex()"))
    ar = json.loads(pg.evaluate("localStorage.getItem('%s')" % ARCH) or 'null')
    ok(ar and sorted(ar['stages']) == sorted(NEWIDS) and all(ar['stages'][i] == OLD['stages'][i] for i in NEWIDS), '前の記録は %s に そのまま残る（作りなおした面だけ）' % ARCH, ar and sorted(ar['stages']))
    ok(pg.evaluate("localStorage.getItem('%s')" % ARCH9) is None and pg.evaluate("localStorage.getItem('%s')" % NOTE9) == '1' and pg.evaluate("localStorage.getItem('%s')" % ARCH8) is None, '前の版の控え（%s など）は 新しく作らない・前のお知らせも出しなおさない' % ARCH9)
    gh = pg.evaluate("()=>{ __game.ghLoad(); return [JSON.parse(localStorage.getItem('%s')||'null'), JSON.parse(localStorage.getItem('%s')||'null')]; }" % (GH_ARCH, GHOST_KEY))
    gh84 = json.loads(pg.evaluate("localStorage.getItem('ichinyan-bowl-ghost-arch384')") or 'null')
    if gh84 and gh84['s'].get('n086'): gh[0] = gh[0] or {'v': 1, 's': {}}; gh[0]['s']['n086'] = gh84['s']['n086']   # 第3.84版でまた直した82面（n086）の前のゴーストは 第3.84版の控えに入る（新しい控えを先に見る決まり）
    ok(gh[0] and gh[0]['s'].get('n086') == GH['s']['n086'] and gh[0]['s'].get('n088') == GH['s']['n088'] and 'n086' not in gh[1]['s'] and 'n088' not in gh[1]['s'] and gh[1]['s'].get('b09') == GH['s']['b09'] and all(gh[1]['s'].get(k) == GH['s'][k] for k in ('n041', 'n062') if k in GH['s']),
       '前のゴースト（82・87面＝n086・n088）は %s に残り、41・62面・ボスのゴーストはそのまま' % GH_ARCH, gh)
    ok(pg.evaluate("localStorage.getItem('ichinyan-bowl-skin')") == 'yu' and pg.evaluate("localStorage.getItem('ichinyan-bowl-cal')") == '{"keep":1}', 'きせかえ・カレンダーはさわらない')
    ok(pg.evaluate("localStorage.getItem('%s')" % NOTE) == '0', 'お知らせは まだ（ホームで出す）')
    to_home(pg)
    pg.wait_for_function("()=>!document.getElementById('s20Pop').hidden", timeout=5000)
    txt = pg.locator('#s20Pop').inner_text()
    ok(txt.strip().startswith('81〜100面が新しくなりました') and '消さずに' in txt and 'ステージ 81〜100 を' in txt, 'ホームで「81〜100面が新しくなりました」が出る', txt)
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
    r = pg.evaluate("""()=>{ const g=__game,G=g.G; g.loadCourse(81); let n=0; while(G.phase==='intro'&&n<1000){ g.update(1/60); n++; } const rt=g.HIO_ROUTES.n086, a=rt.a*Math.PI/180; g.shoot({x:Math.cos(a),y:Math.sin(a)}, rt.p, g.routeOpts(rt.c)); n=0; while(G.screen==='play'&&n<6000){ g.update(1/60); n++; } return g.save().stages.n086; }""")
    ok(r['best'] == 1 and r['hio'] is True and r['rev'] == REVOF('n086'), '新しい82面でホールインワン → 新しい記録が入る', r)
    ok(json.loads(pg.evaluate("localStorage.getItem('%s')" % ARCH)) == ar, '控えはそのまま')
    ok(not errs, '再読みこみ エラー 0', errs)
    ctx.close()
    def note_case(OLDx, GHx, extra, head, what, also=None):
        ctx, pg, errs = open_page(b, init=seed(OLDx, GHx, extra))
        sv = pg.evaluate("__game.save()")
        to_home(pg)
        pg.wait_for_function("()=>!document.getElementById('s20Pop').hidden", timeout=5000)
        txt = pg.locator('#s20Pop').inner_text()
        ok(txt.strip().startswith(head + '面が新しくなりました') and ('ステージ ' + head + ' を') in txt, '%s：お知らせは1つ「%s面が新しくなりました」' % (what, head), txt)
        if also: also(pg, sv)
        pg.mouse.click(30, 800); pg.wait_for_timeout(400)
        ok(pg.evaluate("document.getElementById('s20Pop').hidden"), '%s：とじたあと 2つ目のお知らせは出ない' % what)
        ok(not errs, '%s エラー 0' % what, errs)
        ctx.close()
    # --- 第3.78版の記録（62面は rev 4・81面は rev 3）：第3.79版と第3.80版のお知らせを 1つにまとめる「61〜100面」 ---
    OLD1 = {'stages': {'n001': {'best': 1, 'hio': True, 'bestScore': 1500, 'rev': 10}, 'n041': {'best': 1, 'hio': True, 'bestScore': 900, 'rev': 12}, 'n062': {'best': 3, 'hio': False, 'bestScore': 300, 'rev': 4}, 'n081': {'best': 2, 'hio': False, 'bestScore': 700, 'rev': 3}}, 'sc': 2}
    def also1(pg, sv):
        ok(sv['stages']['n081'] == {'best': None, 'hio': False, 'bestScore': None, 'rev': REVOF('n081')} and sv['stages']['n062'] == {'best': None, 'hio': False, 'bestScore': None, 'rev': CUR['n062']} and sv['stages']['n041'] == OLD1['stages']['n041'], '第3.78版の記録：62面・81面は新しく始まる・41面はそのまま', [sv['stages']['n062'], sv['stages']['n081']])
        ok(pg.evaluate("[localStorage.getItem('%s'), localStorage.getItem('%s'), localStorage.getItem('ichinyan-bowl-s20-note')]" % (NOTE9, NOTE)) == ['1', '1', '1'], '第3.79版・第3.80版の両方に「出した」の印')
        a2 = pg.evaluate("[JSON.parse(localStorage.getItem('%s')).stages, JSON.parse(localStorage.getItem('%s')).stages]" % (ARCH9, ARCH))
        ok(a2[0].get('n062') == OLD1['stages']['n062'] and a2[1].get('n081') == OLD1['stages']['n081'] and 'n081' not in a2[0] and 'n062' not in a2[1], '控え：62面は第3.79版のキーに・81面は第3.80版のキーに残る', a2)
        g2 = pg.evaluate("()=>{ __game.ghLoad(); return JSON.parse(localStorage.getItem('%s')||'null'); }" % ('ichinyan-bowl-ghost-arch381' if 'n081' in OVR381 else GH_ARCH))   # 第3.81版でまた直した面のゴーストは いちばん新しい控え（arch381）に入る（新しい控えを先に見る決まり）
        ok(g2 and 'n081' in g2['s'], '81面の前のゴーストは 控えに残る（第3.81版でまた直したので arch381。そうでなければ 第3.80版の控え）', g2)
    if 'n062' not in EXTRA_IDS:
        note_case(OLD1, {'v': 1, 's': {'n081': dict(G1, r=3)}}, "localStorage.setItem('%s','1'); localStorage.setItem('%s','1'); localStorage.setItem('%s','1'); localStorage.setItem('ichinyan-bowl-s20-note','1');" % (NOTE6, NOTE7, NOTE8), '61〜100', '第3.78版の記録', also1)
    # --- 第3.77版の記録（41面は rev 4）：「41〜100面」 ---
    OLD5 = {'stages': {'n001': {'best': 1, 'hio': True, 'bestScore': 1500, 'rev': 10}, 'n021': {'best': 1, 'hio': True, 'bestScore': 900, 'rev': 10}, 'n041': {'best': 3, 'hio': False, 'bestScore': 300, 'rev': 4}, 'n090': {'best': 2, 'hio': False, 'bestScore': 700, 'rev': 2}}, 'sc': 2}
    note_case(OLD5, {'v': 1, 's': {}}, "localStorage.setItem('%s','1'); localStorage.setItem('%s','1'); localStorage.setItem('ichinyan-bowl-s20-note','1');" % (NOTE6, NOTE7), '41〜100', '第3.77版の記録')
    # --- 第3.75版の記録（21面は rev 3。1〜20面のお知らせは もう見た）：「21〜100面」 ---
    OLD4 = {'stages': {'n001': {'best': 1, 'hio': True, 'bestScore': 1500, 'rev': 10}, 'n021': {'best': 2, 'hio': False, 'bestScore': 900, 'rev': 3}, 'n100': {'best': 2, 'hio': False, 'bestScore': 700}}, 'sc': 2}
    note_case(OLD4, {'v': 1, 's': {}}, "localStorage.setItem('ichinyan-bowl-s20-note','1');", '21〜100', '第3.75版の記録')
    # --- 第3.74版までの記録（1〜20面も前のまま）：「1〜100面」 ---
    OLD2 = {'stages': {'n001': {'best': 1, 'hio': True, 'bestScore': 1500, 'rev': 1}, 'n021': {'best': 2, 'hio': False, 'bestScore': 900, 'rev': 3}, 'n045': {'best': 2, 'hio': False, 'bestScore': 700, 'rev': 5}, 'n077': {'best': 2, 'hio': False, 'bestScore': 600, 'rev': 3}, 'n098': {'best': 2, 'hio': False, 'bestScore': 610, 'rev': 4}}, 'sc': 2}
    def also2(pg, sv):
        ok(pg.evaluate("[localStorage.getItem('%s'), localStorage.getItem('%s'), localStorage.getItem('%s'), localStorage.getItem('%s'), localStorage.getItem('ichinyan-bowl-s20-note')]" % (NOTE6, NOTE8, NOTE9, NOTE)) == ['1', '1', '1', '1', '1'], 'どれも「出した」の印')
        a2 = pg.evaluate("[JSON.parse(localStorage.getItem('ichinyan-bowl-arch-s40-v376')).stages.n021.best, JSON.parse(localStorage.getItem('%s')).stages.n045.best, JSON.parse(localStorage.getItem('%s')).stages.n077.best, JSON.parse(localStorage.getItem('%s')).stages.n098.best, JSON.parse(localStorage.getItem('ichinyan-bowl-arch-s20-v375')).stages.n001.best]" % (ARCH8, ARCH9, ARCH))
        ok(a2 == [2, 2, 2, 2, 1], '控えは それぞれのキーに残る（21面は v376・45面は v378・n077 は v379・n098 は v380・1面は s20）', a2)
    note_case(OLD2, {'v': 1, 's': {}}, '', '1〜100', '第3.74版までの記録', also2)
    # --- 81〜100面の記録が無い端末（61〜80面だけ 前の rev）：お知らせは第3.79版の文のまま ---
    OLD3 = {'stages': {'n001': {'best': 1, 'hio': True, 'bestScore': 1500, 'rev': 10}, 'n063': {'best': 2, 'hio': False, 'bestScore': 700, 'rev': 4}}, 'sc': 2}
    ctx, pg, errs = open_page(b, init=seed(OLD3, {'v': 1, 's': {}}, "localStorage.setItem('%s','1'); localStorage.setItem('%s','1'); localStorage.setItem('%s','1'); localStorage.setItem('ichinyan-bowl-s20-note','1');" % (NOTE6, NOTE7, NOTE8)))
    to_home(pg)
    pg.wait_for_function("()=>!document.getElementById('s20Pop').hidden", timeout=5000)
    txt = pg.locator('#s20Pop').inner_text()
    ok(txt.strip().startswith('61〜80面が新しくなりました') and pg.evaluate("localStorage.getItem('%s')" % NOTE) is None, '81〜100面の記録が無い端末：お知らせは「61〜80面が新しくなりました」のまま', txt)
    ctx.close()
    # --- 第3.80版の記録（もう rev 14）：何も写さない・お知らせも出ない ---
    OLD6 = {'stages': {i: {'best': 2, 'hio': False, 'bestScore': 500, 'rev': CUR[i]} for i in ALLIDS}, 'sc': 2}
    ctx, pg, errs = open_page(b, init=seed(OLD6, {'v': 1, 's': {'n086': dict(G1, r=REVOF('n086'))}}, SEEN))
    sv = pg.evaluate("__game.save()")
    to_home(pg); pg.wait_for_timeout(500)
    st = pg.evaluate("()=>{ __game.ghLoad(); return [document.getElementById('s20Pop').hidden, localStorage.getItem('%s'), localStorage.getItem('%s'), localStorage.getItem('%s'), localStorage.getItem('%s'), !!JSON.parse(localStorage.getItem('%s')).s.n086]; }" % (NOTE, ARCH, GH_ARCH, ARCH9, GHOST_KEY))
    ok(st == [True, None, None, None, None, True] and all(sv['stages'][i] == OLD6['stages'][i] for i in ALLIDS), '第3.80版の記録（いまの rev）：そのまま・控えなし・お知らせなし', st)
    ctx.close()
    # はじめての人
    ctx, pg, errs = open_page(b)
    to_home(pg); pg.wait_for_timeout(500)
    st = pg.evaluate("[document.getElementById('s20Pop').hidden, localStorage.getItem('%s'), localStorage.getItem('%s'), localStorage.getItem('%s'), localStorage.getItem('%s')]" % (NOTE, ARCH, GH_ARCH, NOTE9))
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
