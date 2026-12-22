# 仕上げの数字（全方向 2°×0.02・窓 1°×0.01・2打の道・bot 6回）＋ 第3.81版の合格の線（a〜d）。fin81.py 25,27,...
import sys, json, time, os
TOP = int(os.environ.get('TOP', '6')); DA = int(os.environ.get('DA', '2'))
from lab81 import *
import scan as SC, ev, auto, win as WIN, finals81, auto81
C = {'roll': [0, 0, 0, 1, 1], 'fly': [1, 0, 0, 1, 1], 'back': [1, 0, -1, 1, 1], 'top': [1, 0, 1, 1, 1], 'cl': [0, -1, 0, 1, 1], 'cr': [0, 1, 0, 1, 1]}
def one(pg, n):
    F = finals81.get(n); st = F['st']; o = F.get('o', 'roll'); ab = F.get('ab'); t = time.time()
    res = dict(n=n, name=F['name'], opt=o, ab=ab, map=st['map'], h=st.get('h'), grid=DA)
    a0, a1 = (F['route'][0] - 30, F['route'][0] + 30) if ab is not None else (0, 359.99)
    rows = pg.evaluate("([st,o,da,dp,ab,a0,a1])=>LAB.scan3(st,o,da,dp,ab,a0,a1)", [st, o, DA, 0.02, ab, a0, a1])
    hits = [r[:2] for r in rows if r[3] & 1]; tot = (360 // DA) * 46
    cl = ev.clusters(hits, DA, 0.02); res.update(hits=len(hits), total=tot, rate=round(100 * len(hits) / tot, 2), nclus=len([c for c in cl if len(c) >= 6]))
    a, p = F['route']
    w = WIN.win(pg, st, a, p, o, ab)
    if not w:
        c = SC.center(cl[0], DA, 0.02); a, p = c[0], c[1]; w = WIN.win(pg, st, a, p, o, ab); print('  route moved', n, a, p)
    comp = next((c for c in cl if (round(a / DA), round((p - 0.1) / 0.02)) in set(c) or (round(a / DA + 0.01), round((p - 0.1) / 0.02)) in set(c)), cl[0] if cl else [])
    res.update(a=a, p=p, region=len(comp) * DA, awin=w['awin'], pwin=w['pwin'], twin=w.get('twin'))
    rt = pg.evaluate("([st,a,p,o,ab])=>LAB.routeAb(st,a,p,o,ab)", [st, a, p, o, ab]); res.update(hio=rt['hio'], pts=rt['pts'], chs=rt['chs'], abp=rt['abp'], c=C[o] + ([ab] if ab is not None else []))
    tr = pg.evaluate("([st,a,p,c])=>{ const r=AUD.trace(st,a,p,__game.routeOpts(c)); delete r.pts; return r; }", [st, a, p, res['c']]); res['trace'] = tr
    routes = []; hsig = {}
    for o2 in ('roll', 'fly'):
        rws = pg.evaluate("([st,o])=>LAB.scan2(st,o,0,359.99,3,0.1,1.0,0.05,0)", [st, o2]); first = {}
        for r in rws:
            if r[3] & 1: hsig.setdefault((o2, r[2]), []).append(r[:2])
            elif not (r[3] & 6): first.setdefault(r[2], []).append(r[:2])
        for sig, rs in sorted(first.items(), key=lambda kv: -len(kv[1]))[:TOP]:
            c1 = ev.clusters(rs, 3, 0.05)[0]
            if len(c1) < 4: continue
            ci = ev.cinfo(c1, 3, 0.05); s2 = pg.evaluate("([st,f])=>LAB.second(st,f,0)", [st, [ci['a'], ci['p'], o2]])
            if s2['ok'] >= 2: routes.append(dict(o=o2, sig=sig, n=len(c1), a=ci['a'], p=ci['p'], ok2=s2['ok'], n2=s2['n']))
    res['routes2'] = routes; res['route_sigs'] = sorted(set(r['sig'] for r in routes))
    res['route_first'] = sorted(set(r['sig'][0] for r in routes))
    res['hio_routes'] = [dict(o=o2, sig=sig, n=len(c2)) for (o2, sig), rs in hsig.items() for c2 in ev.clusters(rs, 3, 0.05) if len(c2) >= 2]
    res['nosnack_hio'] = {o2: sum(len(rs) for (oo, sig), rs in hsig.items() if oo == o2) for o2 in ('roll', 'fly')}   # おやつなしの HIO（3°×0.05・ころがし／フライ）
    bots = [pg.evaluate("([st,lv,seed])=>LAB.botAb(st,lv,seed,3,0.03)", [st, 1, 1000 + s]) for s in range(6)]
    res['bot_clear'] = sum(1 for b in bots if b['clear']); res['bot_n'] = 6; res['bot_strokes'] = [b['strokes'] if b['clear'] else None for b in bots]
    cs = [b['strokes'] for b in bots if b['clear']]; res['bot_avg'] = round(sum(cs) / len(cs), 2) if cs else None
    # ---- 合格の線 ----
    g = auto81.gates(pg, st, a); res['gate'] = dict(direct=g['direct'], dnear=g['dnear'], col=g['col'], turnK=tr['turnK'], walls=tr.get('walls'), tiles=tr.get('shotTiles'))
    aim = pg.evaluate("st=>{ LAB.load(st); const d=__game.defaultAimDir(); return Math.atan2(d.y,d.x)*180/Math.PI; }", st); res['gate']['aim0'] = round(aim % 360); res['gate']['aim0_hio'] = pg.evaluate("([st,a])=>GATE.aimHio(st,a)", [st, aim])
    if ab is not None:
        ns = pg.evaluate("st=>GATE.noSnack(st,[['roll',2,0.04],['fly',2,0.04],['cl',3,0.05],['cr',3,0.05],['top',3,0.05],['back',3,0.05]])", st); res['gate']['nosnack'] = {k: v['n'] for k, v in ns.items()}; res['gate']['nosnack_ex'] = {k: v['ex'] for k, v in ns.items() if v['n']}
        nb = [pg.evaluate("([st,lv,seed])=>LAB.bot(st,lv,seed,3,0.03)", [st, 1, 1000 + s]) for s in range(6)]; res['bot_nosnack'] = [b['strokes'] if b['clear'] else None for b in nb]
    res['sec'] = round(time.time() - t); return res
def line(r):
    g = r['gate']
    return 'S%02d %s [%s%s] rate %.2f%% (%d) a=%s p=%s 窓 %d°×%.2f%s hio=%s 道 %s(+HIO %d) 入口 %s bot %s avg %s chs %s | 門 a直打ち %s b最寄り差 %s° c一列度 %s 曲がり %s° 照準%s°で%d%s (%ds)' % (r['n'], r['name'], r['opt'], '' if r['ab'] is None else ' ab=%s' % r['ab'], r['rate'], r['hits'], r['a'], r['p'],
        r['awin'][1] - r['awin'][0] + 1, r['pwin'][1] - r['pwin'][0] + 0.01, (' t%.2f〜%.2f' % tuple(r['twin'])) if r.get('twin') else '', r['hio'], r['route_sigs'], len(r['hio_routes']), r['route_first'], r['bot_strokes'], r['bot_avg'], {k: v for k, v in r['chs'].items() if v},
        g['direct'], g['dnear'], g['col'], g['turnK'], g['aim0'], g['aim0_hio'], (' d おやつなし %s bot %s' % (g['nosnack'], r.get('bot_nosnack'))) if 'nosnack' in g else '', r['sec'])
if __name__ == '__main__':
    os.makedirs('res81', exist_ok=True)
    with sync_playwright() as pw:
        for n in [int(x) for x in sys.argv[1].split(',')]:
            b, ctx, pg, errs = open_page(pw)
            r = one(pg, n); json.dump(r, open('res81/res_%02d.json' % n, 'w'), ensure_ascii=False); print(line(r), flush=True)
            if errs: print('ERR', errs[:3])
            b.close()
