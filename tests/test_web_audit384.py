#!/usr/bin/env python3
"""キュッポケ 第3.84版：「敵まで一直線」の直し その1〜その4 の確かめ（kyuppoke-src/patch381.py〜patch384.py・stages381.json〜stages384.json・監査 docs/stages-audit-380.md）。
第3.83版の確かめ（test_web_audit383.py）を引きついで、第3.84版で作りなおした面（rev 18）を足したもの。
サーバーは自分で立てる（test_web.py と同じ形）。キュッポ工房キットは手元のもの（kyuppo_kit_pw.py）。
使い方: python3 tests/test_web_audit384.py

確かめること
  1  作りなおした面（第3.81版 rev 15・第3.82版 rev 16・第3.83版 rev 17・第3.84版 rev 18）が読みこめる（敵3体以上・パー 2・id・仕掛けが初めて出る順・おやつの面のしるし）。ほかの面の rev は前のまま
  2  合格の線（作りなおした面ぜんぶ・本物の物理）
     a 敵1体のまん中へ まっすぐ打っても HIO にならない（ころがし・強さ 0.2〜1.0 を 0.02 きざみ）
     b HIO のルートの向きは いちばん近い敵の向きと 5°以上ちがう
     c 敵がスタートから1本の線に並ばない（一列度 1.0マス以上）
     d おやつの面（needAbil）：おやつを使わない HIO が無い（ころがし・フライ 2°×0.04、カーブ左右・トップ・バック 3°×0.05）
     と、前からの決まり（2打の道が2つ以上・1打目で最初にたおす敵がちがう道が2つ以上・窓 2°×0.04 以上 10°まで・率 2.5%まで・コンベアまかせでない）
  3  最初の照準（100面ぜんぶ＋ボス）：1〜3面は いちばん近い敵。ほかは 敵のいない向き（±12°に敵がいない）で、その向きのまま強さだけ変えても HIO にならない。
     2打目からは 前の打の向き・面を始めなおすと消える
  4  入っているルートで どの面も1打でクリア（記録に HIO）・★3 も取れる。bot が 6回ともクリア
  5  記録：第3.83版の記録がある端末 → 第3.84版で作りなおした面だけ 新しく始まる・前の記録は ichinyan-bowl-arch-fix-v384 に、ゴーストは ichinyan-bowl-ghost-arch384 に残る・お知らせは1回だけ（前の版の分がまだなら まとめて1つ）
  6  引き継ぎのキー
"""
import functools, http.server, json, os, pathlib, re, socketserver, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kyuppo_kit_pw as KIT
from playwright.sync_api import sync_playwright

REPO = pathlib.Path(__file__).resolve().parent.parent
SERVE = REPO.parent
URLPATH = os.environ.get('S20_URLPATH', REPO.name + '/')
J381 = json.loads((REPO / 'tests' / 'stages381.json').read_text(encoding='utf-8'))
J382 = json.loads((REPO / 'tests' / 'stages382.json').read_text(encoding='utf-8'))
J383 = json.loads((REPO / 'tests' / 'stages383.json').read_text(encoding='utf-8'))
J384 = json.loads((REPO / 'tests' / 'stages384.json').read_text(encoding='utf-8'))
NEW = sorted(J381['stages'] + J382['stages'] + J383['stages'] + J384['stages'], key=lambda d: d['pos'])   # 第3.81版（rev 15）・第3.82版（rev 16）・第3.83版（rev 17）で作りなおした面
IDS381 = [d['id'] for d in J381['stages']]; IDS382 = [d['id'] for d in J382['stages']]; IDS383 = [d['id'] for d in J383['stages']]; IDS384 = [d['id'] for d in J384['stages']]
assert not (set(IDS383) & set(IDS381 + IDS382)) and not (set(IDS384) & set(IDS381 + IDS382 + IDS383))
OLDREV = {d['id']: d['old_rev'] for d in J384['stages']}   # 第3.83版のときの rev
LAB_JS = (REPO / 'tests' / 'audit381_lab.js').read_text(encoding='utf-8')
BOT_JS = (REPO / 'tests' / 'stages20_bot.js').read_text(encoding='utf-8') + '\n' + (REPO / 'tests' / 'stages40_bot.js').read_text(encoding='utf-8')
SAVE_KEY, GHOST_KEY = 'ichinyan-bowl-save-v3', 'ichinyan-bowl-ghost'
ARCH, GH_ARCH, NOTE = 'ichinyan-bowl-arch-fix-v384', 'ichinyan-bowl-ghost-arch384', 'ichinyan-bowl-fix384-note'
ARCH83, GH_ARCH83, NOTE83 = 'ichinyan-bowl-arch-fix-v383', 'ichinyan-bowl-ghost-arch383', 'ichinyan-bowl-fix383-note'
ARCH82, GH_ARCH82, NOTE82 = 'ichinyan-bowl-arch-fix-v382', 'ichinyan-bowl-ghost-arch382', 'ichinyan-bowl-fix382-note'
ARCH81, GH_ARCH81, NOTE81 = 'ichinyan-bowl-arch-fix-v381', 'ichinyan-bowl-ghost-arch381', 'ichinyan-bowl-fix381-note'
ARCH10, GH_ARCH10, NOTE10 = 'ichinyan-bowl-arch-s100-v380', 'ichinyan-bowl-ghost-arch380', 'ichinyan-bowl-s100-note'
OLD_NOTES = ['ichinyan-bowl-s40-note', 'ichinyan-bowl-s40b-note', 'ichinyan-bowl-s60-note', 'ichinyan-bowl-s80-note', NOTE10, 'ichinyan-bowl-s20-note', NOTE81, NOTE82, NOTE83]
AIM0 = {'n010': 315, 'n015': 300, 'n016': 330, 'n018': 300, 'n038': 330}   # 決まりの向きが HIO の線に重なる面（patch381.py と同じ）
for _k, _v in list((J382.get('aim0') or {}).items()) + list((J383.get('aim0') or {}).items()) + list((J384.get('aim0') or {}).items()):   # 第3.82・3.83版で足した・消した分（stages38x.json の aim0）
    if _v is None: AIM0.pop(_k, None)
    else: AIM0[_k] = _v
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


NEWIDS = [d['id'] for d in NEW]
NEEDABIL = J384.get('needabil', '25:stone,26:jump,27:dash,43:kasa,89:stone')
ENC = 'rctkfgjzp'
with sync_playwright() as pw:
    b = pw.chromium.launch()
    print('[1 作りなおした面が読みこめる]')
    ctx, pg, errs = open_page(b)
    ALLIDS = pg.evaluate("__game.STAGES.map(s=>s.id)"); CUR = pg.evaluate("Object.fromEntries([...__game.STAGE_REV])")
    IDX = [ALLIDS.index(i) for i in NEWIDS]
    ok(len(NEW) >= 1 and all(d['pos'] == i + 1 for d, i in zip(NEW, IDX)), '作りなおした面 %d面：%s' % (len(NEW), ' '.join(str(d['pos']) for d in NEW)), [(d['pos'], i) for d, i in zip(NEW, IDX)])
    info = pg.evaluate("""(IDX)=>{ const g=__game,G=g.G; return IDX.map(i=>{ const s=g.STAGES[i]; g.G.screen='home'; g.loadCourse(i);
      return { id:s.id, name:s.name, par:s.par, rev:g.STAGE_REV.get(s.id), W:G.W, H:G.H, en:G.enemies.length, intro:document.getElementById('introName').textContent, label:document.getElementById('introLabel').textContent, rt:!!g.HIO_ROUTES[s.id], ch:g.STAGE_CH[s.id]||null, ng:s.newGimmick||null, na:s.needAbil||null, map:s.map, h:s.h||null }; }); }""", IDX)
    for d, x in zip(NEW, info):
        good = x['id'] == d['id'] and x['name'] == d['name'] == x['intro'] and x['label'] == 'STAGE %d' % d['pos'] and x['par'] == 2 and x['rev'] == d['rev'] == (18 if d['id'] in IDS384 else 17 if d['id'] in IDS383 else 16 if d['id'] in IDS382 else 15) and x['map'] == d['map'] and x['h'] == d.get('h') and x['en'] >= (3 if d['pos'] > 20 else 2) and x['rt'] and x['ch'] == d['ch'] and x['ng'] == d.get('newGimmick') and x['na'] == d.get('needAbil')
        ok(good, '%d面（%s）「%s」が読みこめる（%dx%d・敵 %d 体・rev %d・ルートあり）' % (d['pos'], d['id'], d['name'], x['W'], x['H'], x['en'], d['rev']), x)
        ok(d['ch'][0] != 'under', '%d面の★3 の課題は「打数だけ」でない（%s）' % (d['pos'], d['ch']), d['ch'])
    first = pg.evaluate("__game.STAGES.filter(s=>s.newGimmick).map(s=>s.id+':'+s.newGimmick).join()")
    ok(first == 'n002:ob,n003:slope,n004:step,n005:fly,n006:curve,n007:water,n008:sand,n009:bumper,n011:dash,n012:chokun,n013:tramp,n014:toge,n015:rack,n016:fuwa,n017:warp,n018:mix,n019:mix,n020:mix,n021:lawn,n022:spike,n023:conv,n024:air,n025:stone,n026:jump,n027:dash,n031:togebo,n034:togebo2,n041:kick,n043:kasa,n051:turn', '仕掛けが初めて出る順は前と同じ', first)
    na = pg.evaluate("__game.STAGES.map((s,i)=>s.needAbil?(i+1)+':'+s.needAbil:null).filter(Boolean).join()")
    ok(na == NEEDABIL, 'おやつの面のしるし（needAbil）：%s' % NEEDABIL, na)
    names = pg.evaluate("__game.STAGES.map(s=>s.name)"); ok(len(names) == 100 and len(set(names)) == 100, '面は100・名前が100面ぜんぶちがう')
    ok(ALLIDS[:20] == ['n%03d' % k for k in range(1, 21)] and len(set(ALLIDS)) == 100, 'id の並びは前と同じ（100面）')
    other = [i for i in ALLIDS if i not in NEWIDS and CUR[i] >= 15]
    ok(not other and all(CUR[d['id']] == d['rev'] for d in NEW), '作りなおした面だけ rev 15〜18（ほかの面・ボスの rev は前のまま）', other)
    # 仕掛けの順：作りなおした面の地図の字は、その面より前（か その面）で初めて出た字だけ
    seen = set(); bad = []
    for i, mp in enumerate(pg.evaluate("__game.STAGES.map(s=>s.map)")):
        cs = set(''.join(mp))
        if ALLIDS[i] in NEWIDS:
            old_first = {'#': 1, '.': 1, 'r': 1, 'P': 1, ' ': 2, 'W': 7, 'S': 8, 'B': 9, '^': 11, 'v': 11, '<': 11, '>': 11, 'c': 12, 'T': 13, 't': 14, 'k': 15, 'f': 16, '1': 17, 'U': 21, 'D': 21, 'L': 21, 'R': 21, 'X': 22, 'e': 23, 'w': 23, 'n': 23, 's': 23, 'A': 24, 'g': 25, 'j': 26, 'z': 27, 'o': 31, '2': 32, 'q': 34, 'i': 41, 'm': 41, 'h': 41, 'l': 41, 'p': 43, '@': 51, '&': 51}
            bad += [(i + 1, c) for c in cs if old_first.get(c, 999) > i + 1]
    ok(not bad, '作りなおした面は その面までに出た仕掛けだけを使う', bad)
    # コンベアは カップまで運ばない
    DIRS = {'n': (0, -1), 's': (0, 1), 'w': (-1, 0), 'e': (1, 0)}; bad = []
    for d in NEW:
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
                        if mp[yy][xx] in ENC: bad.append((d['id'], xx, yy))
    ok(not bad, 'コンベアの流れの先に敵（カップ）を置いていない', bad)
    few = [(d['pos'], d['stats']['route_sigs']) for d in NEW if len(set((x['o'], x['sig']) for x in d['stats']['routes2'])) < 2]
    ok(not few, '2打でクリアできる道が2つ以上', few)
    # 100面（8体の決戦）だけ別：2打の道は2つ（'76'・'7650231'）あるが 1打目で最初にたおす敵は同じ（前の版 rev 14 のときから同じ。8体を1打でつなぐ面で 別の入口は作れていない。tools/stages384/NOTES.md）
    ONE_FIRST = [100]
    one = [(d['pos'], d['stats']['route_first']) for d in NEW if not d.get('needAbil') and d['pos'] > 20 and d['pos'] not in ONE_FIRST and len(set(x['sig'][0] for x in d['stats']['routes2'])) < 2]
    ok(not one, '2打の道は「1打目で最初にたおす敵」がちがうものが2つ以上（本当にちがう道。おやつの面は別：1打目は おやつの敵から。4〜20面の練習の面は 2打の道が2つ以上あればよい）', one)
    # 89面（難関・おもち）だけ別：2打の道は1本（下の3体を1打 → 上の1体。おやつあり・なし どちらでも通れる）・おやつなしの bot は 6回中5回クリア（tools/stages382/NOTES.md）
    SN_ONE = [89]
    sn = [(d['pos'], d['stats']['route_sigs']) for d in NEW if d.get('needAbil') and d['pos'] not in SN_ONE and (len(set(frozenset(x['sig']) for x in d['stats']['routes2'])) < 2 or not any('+' not in x['o'] for x in d['stats']['routes2']) or not all(v is not None for v in d['stats']['bot_nosnack']))]
    sn += [(d['pos'], d['stats']['route_sigs'], d['stats']['bot_nosnack']) for d in NEW if d['pos'] in SN_ONE and (not any('+' not in x['o'] for x in d['stats']['routes2']) or not any('+' in x['o'] for x in d['stats']['routes2']) or sum(v is not None for v in d['stats']['bot_nosnack']) < 5)]
    ok(not sn, 'おやつの面：2打の道は たおす敵の組がちがうものが2つ以上・おやつを使わない2打の道もある・おやつなしの bot も 6回ともクリア（89面は別：道は1本で おやつあり・なし両方・おやつなしの bot は 5回以上）', sn)
    wide = [(d['pos'], d['stats']['awin'], d['stats']['rate']) for d in NEW if d['stats']['awin'][1] - d['stats']['awin'][0] + 1 > 10 or d['stats']['rate'] > 2.5]
    ok(not wide, 'ホールインワンは 入れすぎでない（角度の窓 10°まで・率 2.5%まで）', wide)
    thin = [(d['pos'], d['stats']['awin'], d['stats']['pwin']) for d in NEW if d['stats']['awin'][1] - d['stats']['awin'][0] + 1 < 2 or d['stats']['pwin'][1] - d['stats']['pwin'][0] + 0.01 < 0.04 - 1e-9]
    ok(not thin, 'ホールインワンの窓は ねらえる広さ（角度 2°・強さ 0.04 より広い）', thin)
    ok(not errs, 'ここまで エラー 0', errs)

    print('[2 合格の線 a〜d（作りなおした面・本物の物理）]')
    pg.add_script_tag(content=LAB_JS)
    for d in NEW:
        st = {'map': d['map'], 'h': d.get('h')}
        g = pg.evaluate("st=>GATE.geo(st)", st); dr = pg.evaluate("st=>GATE.direct(st)", st)
        ok(sum(x['n'] for x in dr) == 0, '%d面 a：敵1体のまん中へ まっすぐ打っても HIO にならない' % d['pos'], dr)
        dn = abs((d['route']['a'] - g['near'] + 180) % 360 - 180)
        ok(dn >= 5, '%d面 b：ルートの向き（%s°）は いちばん近い敵の向き（%s°）と 5°以上ちがう（%.1f°）' % (d['pos'], d['route']['a'], g['near'], dn), dn)
        ok(g['col'] >= 1.0, '%d面 c：敵がスタートから1本の線に並ばない（一列度 %.2f マス）' % (d['pos'], g['col']), g)
        if d.get('needAbil'):
            ns = pg.evaluate("st=>GATE.noSnack(st,[['roll',2,0.04],['fly',2,0.04],['cl',3,0.05],['cr',3,0.05],['top',3,0.05],['back',3,0.05]])", st)
            ok(all(v['n'] == 0 for v in ns.values()), '%d面 d：おやつ（%s）を使わない HIO は無い（ころがし・フライ・カーブ・トップ・バック）' % (d['pos'], d['needAbil']), ns)
            ok(d['ch'] == ['abil'] and d['route']['c'][5] is not None and d['route'].get('abk') == d['needAbil'], '%d面：ルートは おやつを使う・★3 は「おやつを使ってクリア」' % d['pos'], [d['ch'], d['route']['c']])
    ok(not errs, '合格の線 エラー 0', errs)
    ctx.close()

    print('[3 最初の照準（100面＋ボス）]')
    ctx, pg, errs = open_page(b); pg.add_script_tag(content=LAB_JS)
    aims = [pg.evaluate("i=>{ const r=GATE.defAim(i); const g=__game,G=g.G; g.startStage(g.STAGES[i],i); G.phase='aim'; const b=G.ball; r.en=G.enemies.map(e=>Math.atan2(e.y-b.y,e.x-b.x)*180/Math.PI); const n=g.nearAimDir(); r.near=Math.atan2(n.y,n.x)*180/Math.PI; return r; }", i) for i in range(100)]
    dif = lambda a, c: abs((a - c + 180) % 360 - 180)
    ok(all(dif(aims[i]['a'], aims[i]['near']) < 0.2 for i in range(3)), '1〜3面（練習）：最初の照準は いちばん近い敵のほう（前と同じ）', [(r['a'], r['near']) for r in aims[:3]])
    hit = [(i + 1, r['a'], r['n'], r['ps']) for i, r in enumerate(aims) if i >= 3 and r['n']]
    ok(not hit, '4〜100面：最初の照準のまま 強さだけ変えても HIO にならない（0面）', hit)
    onen = [(i + 1, r['a']) for i, r in enumerate(aims) if i >= 3 and r['id'] not in AIM0 and min(dif(r['a'], e) for e in r['en']) < 12 - 0.05]
    ok(not onen, '4〜100面：最初の照準の先（±12°）に敵がいない', onen)
    up = [i + 1 for i, r in enumerate(aims) if i >= 3 and abs(r['a'] - 270) < 0.05]
    ok(len(up) >= 30, '奥（↑）に敵がいない面は 奥向きのまま（%d面）' % len(up), len(up))
    ok(all(dif(aims[ALLIDS.index(k)]['a'], v) < 0.2 for k, v in AIM0.items()), '向きを決めてある面（%s）は その向き' % ' '.join(AIM0), [(k, aims[ALLIDS.index(k)]['a']) for k in AIM0])
    r = pg.evaluate("""()=>{ const g=__game,G=g.G, deg=d=>Math.round(((Math.atan2(d.y,d.x)*180/Math.PI)%360+360)%360); g.G.screen='home'; g.loadCourse(49); let n=0; while(G.phase==='intro'&&n<1000){ g.update(1/60); n++; }
      const a0=deg(g.aimInfo().dir); const t=200*Math.PI/180; g.shoot({x:Math.cos(t),y:Math.sin(t)},0.2,{fly:false,curve:0,spin:0}); n=0; while(G.phase!=='aim'&&G.screen==='play'&&n<3000){ g.update(1/60); n++; }
      const a1=G.phase==='aim'?deg(g.aimInfo().dir):null, st=G.strokes; g.loadCourse(49); n=0; while(G.phase==='intro'&&n<1000){ g.update(1/60); n++; } return [a0,a1,st,deg(g.aimInfo().dir)]; }""")
    ok(r[0] == r[3] and r[1] == 200 and r[2] == 1, '2打目の照準は 前の打の向き（200°）・面を始めなおすと 最初の向きにもどる', r)
    boss = pg.evaluate("""()=>__game.BOSS_STAGES.map((c,k)=>{ const g=__game,G=g.G; g.startStage(c,-5); G.phase='aim'; const b=G.ball,d=g.defaultAimDir(), a=Math.atan2(d.y,d.x); return Math.min(...G.enemies.map(e=>{ let x=Math.abs(Math.atan2(e.y-b.y,e.x-b.x)-a)%(2*Math.PI); if(x>Math.PI) x=2*Math.PI-x; return x*180/Math.PI; })); })""")
    ok(all(x >= 12 - 0.05 for x in boss), 'ボス（10面）：最初の照準は ボスのほうを向かない（±12°）', boss)
    ok(not errs, '照準 エラー 0', errs)
    ctx.close()

    print('[4 入っているルートで ホールインワン・★3、bot 6回]')
    ctx, pg, errs = open_page(b)
    for i, d in zip(IDX, NEW):
        r = pg.evaluate("""(i)=>{ const g=__game,G=g.G; G.screen='home'; g.loadCourse(i); let n=0; while(G.phase==='intro'&&n<1000){ g.update(1/60); n++; }
          const rt=g.HIO_ROUTES[G.stage.id], a=rt.a*Math.PI/180; g.shoot({x:Math.cos(a),y:Math.sin(a)}, rt.p, g.routeOpts(rt.c)); n=0;
          while(G.screen==='play'&&n<6000){ g.update(1/60); n++; }
          const rec=g.save().stages[G.stage.id]||{}; return { id:G.stage.id, screen:G.screen, strokes:G.strokes, best:rec.best, hio:rec.hio, ch3:!!rec.ch3, rev:rec.rev, ab:!!G.abilityUsed }; }""", i)
        ok(r['id'] == d['id'] and r['screen'] == 'clear' and r['strokes'] == 1 and r['best'] == 1 and r['hio'] is True and r['rev'] == d['rev'], '%d面：ルートの1打でホールインワン（記録に HIO）' % d['pos'], r)
        ok(r['ch3'], '%d面：★3 の課題（%s）もルートで取れる' % (d['pos'], d['ch']), r)
        if d.get('needAbil'): ok(r['ab'], '%d面：ルートは おやつを使う' % d['pos'], r)
    ctx.close()
    ctx, pg, errs2 = open_page(b); pg.add_script_tag(content=BOT_JS)
    for i, d in zip(IDX, NEW):
        rs = [pg.evaluate("([i,lv,seed])=>S20BOT.botAb(__game.STAGES[i], lv, seed, 3, 0.03)", [i, 1, 1000 + k]) for k in range(6)]
        ok(all(r['clear'] and r['strokes'] <= 6 for r in rs), '%d面：bot が 6回ともクリア（%s 打）' % (d['pos'], [r['strokes'] for r in rs]), rs)
    ok(not errs and not errs2, 'ルート・bot エラー 0', errs + errs2)
    ctx.close()

    print('[5 記録：前の記録は写して残す・新しく始まる・お知らせは1回]')
    def seed(OLD, GH, extra=''):
        return """try{ if(!localStorage.getItem('__seed')){ localStorage.setItem('__seed','1'); localStorage.setItem('%s', %s); localStorage.setItem('%s', %s); localStorage.setItem('ichinyan-bowl-skin','yu'); localStorage.setItem('ichinyan-bowl-skin363','1'); localStorage.setItem('ichinyan-bowl-cal', '{"keep":1}'); localStorage.setItem('ichinyan-bowl-login-v1', JSON.stringify({d:'2099-01-01',n:1,wk:0})); %s } }catch(e){}""" % (SAVE_KEY, json.dumps(json.dumps(OLD)), GHOST_KEY, json.dumps(json.dumps(GH)), extra)
    SEEN = ''.join("localStorage.setItem('%s','1');" % k for k in OLD_NOTES)
    def rev381(i): return OLDREV.get(i, CUR[i])   # 第3.82版のときの rev
    N2 = IDS384
    # --- 第3.81版の記録（100面ぜんぶクリア済み）。前の版のお知らせ（第3.81版の分も）は もう見た ---
    OLD = {'stages': {'b09': {'best': 3, 'hio': False, 'bestScore': 400, 'rev': 2}}, 'sc': 2, 'pm': 1700000000000, 'skin': 'yu'}
    for k, i in enumerate(ALLIDS): OLD['stages'][i] = {'best': 2 + k % 2, 'hio': k == 18, 'bestScore': 100 + k, 'rev': rev381(i)}
    A, B = N2[0], N2[-1]
    OLD['stages'][A].update(best=1, hio=True, ch3=True, rh=2); OLD['stages'][B]['rb'] = 1
    G1 = {'r': 0, 'n': 1, 'sc': 900, 'd': [0.05], 'p': [[[1.5, 1.5, 0], [2.5, 2.5, 0]]]}
    KEEPG = next(i for i in ('n041', 'n062', 'n090', 'n025') if i not in N2)
    GH = {'v': 1, 's': {KEEPG: dict(G1, r=CUR[KEEPG]), A: dict(G1, r=rev381(A), n=2), B: dict(G1, r=rev381(B)), 'b09': dict(G1, r=2, n=3)}}
    ctx, pg, errs = open_page(b, init=seed(OLD, GH, SEEN))
    sv = pg.evaluate("__game.save()")
    ok(all(sv['stages'][i] == {'best': None, 'hio': False, 'bestScore': None, 'rev': 18} for i in N2), '第3.84版で作りなおした面（%d面）：クリア済みのまま ベスト・HIO・得点・ルートの印は新しく始まる' % len(N2), [sv['stages'][A], sv['stages'][B]])
    same = [k for k in ALLIDS + ['b09'] if k not in N2]
    ok(all(sv['stages'][k] == OLD['stages'][k] for k in same), '変えていない面（%d面とボス。第3.81版で直した面も）の記録はそのまま' % (len(same) - 1), [k for k in same if sv['stages'][k] != OLD['stages'][k]][:5])
    ok(pg.evaluate("__game.nextStageIndex()") == 99 and all(i in sv['stages'] for i in ALLIDS), '進み（開いた面）はそのまま：100面ぜんぶ クリア済みのまま', pg.evaluate("__game.nextStageIndex()"))
    ar = json.loads(pg.evaluate("localStorage.getItem('%s')" % ARCH) or 'null')
    ok(ar and sorted(ar['stages']) == sorted(N2) and all(ar['stages'][i] == OLD['stages'][i] for i in N2), '前の記録は %s に そのまま残る（作りなおした面だけ）' % ARCH, ar and sorted(ar['stages']))
    olds = pg.evaluate("['%s','%s','ichinyan-bowl-arch-s80-v379','ichinyan-bowl-arch-s60-v378','ichinyan-bowl-arch-s40-v377','ichinyan-bowl-arch-s40-v376','%s','ichinyan-bowl-arch-s20-v375','%s'].map(k=>localStorage.getItem(k))" % (ARCH81, ARCH10, ARCH82, ARCH83))
    ok(olds == [None] * 9 and pg.evaluate("[localStorage.getItem('%s'),localStorage.getItem('%s'),localStorage.getItem('%s')].join()" % (NOTE81, NOTE82, NOTE83)) == '1,1,1', '前の版の控え（v375〜v383）は 新しく作らない・前のお知らせの印もそのまま', olds)
    gh = pg.evaluate("()=>{ __game.ghLoad(); return [JSON.parse(localStorage.getItem('%s')||'null'), JSON.parse(localStorage.getItem('%s')||'null'), localStorage.getItem('%s'), localStorage.getItem('%s'), localStorage.getItem('%s'), localStorage.getItem('%s')]; }" % (GH_ARCH, GHOST_KEY, GH_ARCH81, GH_ARCH10, GH_ARCH82, GH_ARCH83))
    ok(gh[0] and gh[0]['s'].get(A) == GH['s'][A] and gh[0]['s'].get(B) == GH['s'][B] and A not in gh[1]['s'] and B not in gh[1]['s'] and gh[1]['s'].get('b09') == GH['s']['b09'] and gh[1]['s'].get(KEEPG) == GH['s'][KEEPG] and gh[2] is None and gh[3] is None and gh[4] is None and gh[5] is None,
       '前のゴースト（%s・%s）は %s に残り、ほかの面・ボスのゴーストはそのまま（前の版のゴーストの控えは作らない）' % (A, B, GH_ARCH), gh)
    ok(pg.evaluate("localStorage.getItem('ichinyan-bowl-skin')") == 'yu' and pg.evaluate("localStorage.getItem('ichinyan-bowl-cal')") == '{"keep":1}', 'きせかえ・カレンダーはさわらない')
    ok(pg.evaluate("localStorage.getItem('%s')" % NOTE) == '0', 'お知らせは まだ（ホームで出す）')
    to_home(pg)
    pg.wait_for_function("()=>!document.getElementById('s20Pop').hidden", timeout=5000)
    txt = pg.locator('#s20Pop').inner_text()
    ok(txt.strip().startswith(J381['tx']['t']) and J381['tx']['p'] in txt and '消さずに' in txt, 'ホームで「%s」が出る' % J381['tx']['t'], txt)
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
    I0 = ALLIDS.index(A)
    r = pg.evaluate("""(i)=>{ const g=__game,G=g.G; g.loadCourse(i); let n=0; while(G.phase==='intro'&&n<1000){ g.update(1/60); n++; } const rt=g.HIO_ROUTES[G.stage.id], a=rt.a*Math.PI/180; g.shoot({x:Math.cos(a),y:Math.sin(a)}, rt.p, g.routeOpts(rt.c)); n=0; while(G.screen==='play'&&n<6000){ g.update(1/60); n++; } return g.save().stages[G.stage.id]; }""", I0)
    ok(r['best'] == 1 and r['hio'] is True and r['rev'] == 18, '新しい %d面でホールインワン → 新しい記録が入る' % (I0 + 1), r)
    ok(json.loads(pg.evaluate("localStorage.getItem('%s')" % ARCH)) == ar, '控えはそのまま')
    ok(not errs, '再読みこみ エラー 0', errs)
    ctx.close()
    # --- 第3.80版の記録で 第3.81版のお知らせもまだ：まとめて1つ（文は同じ）。控えは 第3.81版の面は v381 のキー・第3.82版の面は v382 のキー ---
    R80 = {'n025': 11, 'n076': 13, 'n081': 14, 'n091': 14}; A81 = IDS381[0]
    OLD1 = {'stages': {'n001': {'best': 1, 'hio': True, 'bestScore': 1500, 'rev': 10}, A81: {'best': 2, 'hio': False, 'bestScore': 700, 'rev': R80[A81]}, A: {'best': 3, 'hio': False, 'bestScore': 300, 'rev': rev381(A)}}, 'sc': 2}
    ctx, pg, errs = open_page(b, init=seed(OLD1, {'v': 1, 's': {A81: dict(G1, r=R80[A81]), A: dict(G1, r=rev381(A))}}, ''.join("localStorage.setItem('%s','1');" % k for k in OLD_NOTES if k != NOTE81)))
    sv = pg.evaluate("__game.save()")
    to_home(pg)
    pg.wait_for_function("()=>!document.getElementById('s20Pop').hidden", timeout=5000)
    txt = pg.locator('#s20Pop').inner_text()
    ok(txt.strip().startswith(J381['tx']['t']) and J381['tx']['p'] in txt, '第3.80版の記録：お知らせは まとめて1つ（「%s」）' % J381['tx']['t'], txt)
    ok(pg.evaluate("[localStorage.getItem('%s'), localStorage.getItem('%s')]" % (NOTE81, NOTE)) == ['1', '1'] and sv['stages'][A] == {'best': None, 'hio': False, 'bestScore': None, 'rev': 18} and sv['stages'][A81] == {'best': None, 'hio': False, 'bestScore': None, 'rev': 15}, '両方に「出した」の印・作りなおした面は新しく始まる', [sv['stages'][A], sv['stages'][A81]])
    a2 = pg.evaluate("[JSON.parse(localStorage.getItem('%s')||'{\"stages\":{}}').stages, JSON.parse(localStorage.getItem('%s')||'{\"stages\":{}}').stages]" % (ARCH, ARCH81))
    ok(a2[0] == {A: OLD1['stages'][A]} and a2[1] == {A81: OLD1['stages'][A81]}, '控え：第3.84版の面は v384 のキーに・第3.81版の面は v381 のキーに残る（まざらない）', a2)
    g2 = pg.evaluate("()=>{ __game.ghLoad(); return [JSON.parse(localStorage.getItem('%s')||'null'), JSON.parse(localStorage.getItem('%s')||'null')]; }" % (GH_ARCH, GH_ARCH81))
    ok(g2[0] and list(g2[0]['s']) == [A] and g2[1] and list(g2[1]['s']) == [A81], 'ゴーストの控えも 版ごとのキーに残る', g2)
    pg.mouse.click(30, 800); pg.wait_for_timeout(400)
    ok(pg.evaluate("document.getElementById('s20Pop').hidden"), 'とじたあと 2つ目のお知らせは出ない')
    ok(not errs, 'まとめ エラー 0', errs)
    ctx.close()
    # --- 第3.82版の記録（もう いまの rev）：何も写さない・お知らせも出ない ---
    OLD6 = {'stages': {i: {'best': 2, 'hio': False, 'bestScore': 500, 'rev': CUR[i]} for i in ALLIDS}, 'sc': 2}
    ctx, pg, errs = open_page(b, init=seed(OLD6, {'v': 1, 's': {A: dict(G1, r=18)}}, SEEN))
    sv = pg.evaluate("__game.save()")
    to_home(pg); pg.wait_for_timeout(500)
    st = pg.evaluate("()=>{ __game.ghLoad(); return [document.getElementById('s20Pop').hidden, localStorage.getItem('%s'), localStorage.getItem('%s'), localStorage.getItem('%s'), localStorage.getItem('%s'), !!JSON.parse(localStorage.getItem('%s')).s['%s']]; }" % (NOTE, ARCH, GH_ARCH, ARCH81, GHOST_KEY, A))
    ok(st == [True, None, None, None, None, True] and all(sv['stages'][i] == OLD6['stages'][i] for i in ALLIDS), '第3.84版の記録（いまの rev）：そのまま・控えなし・お知らせなし', st)
    ctx.close()
    # はじめての人
    ctx, pg, errs = open_page(b)
    to_home(pg); pg.wait_for_timeout(500)
    st = pg.evaluate("[document.getElementById('s20Pop').hidden, localStorage.getItem('%s'), localStorage.getItem('%s'), localStorage.getItem('%s')]" % (NOTE, ARCH, GH_ARCH))
    ok(st == [True, None, None, None], 'はじめての人：お知らせなし・控えなし', st)

    print('[6 引き継ぎのキー]')
    rx = re.compile(r'^ichinyan-bowl-[a-z0-9-]{1,40}$')
    ok(all(rx.match(k) for k in (ARCH, GH_ARCH, NOTE)), '新しいキーは ichinyan-bowl-* の形（引き継ぎコードのキーの形）')
    src = (REPO / 'index.html').read_text(encoding='utf-8')
    ok('"ichinyan-bowl-ghost-arch380", "ichinyan-bowl-ghost-arch381", "ichinyan-bowl-ghost-arch382", "ichinyan-bowl-ghost-arch383", "ichinyan-bowl-ghost-arch384"]' in src and 'const XF_LOCAL = ["ichinyan-bowl-cal"]' in src, 'ゴーストの控えは端末の中だけ・カレンダーは今までどおり出さない')
    kit = pg.evaluate("""()=>{ const R=window.KyuppoBrand&&KyuppoBrand.records; if(!R||!R.isGameKey) return null; return ['%s','%s','ichinyan-bowl-cal','ichinyan-bowl-save-v3'].map(k=>!!R.isGameKey(k)); }""" % (ARCH, NOTE))
    ok(kit is None or kit == [True, True, False, True], 'キュッポ工房キットの許可リスト：控え・お知らせの印は入る／カレンダーは入らない', kit)
    if kit is None: print('  （キットが読めないので キットの確かめはとばした）')
    ok(not errs, '引き継ぎ エラー 0', errs)
    ctx.close()
    b.close()

print('\n' + ('すべて OK' if not fails else 'NG %d 件: ' % len(fails) + ' / '.join(fails)))
sys.exit(1 if fails else 0)
