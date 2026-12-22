import sys, json, time
from lab import *
import scan as SC, stages40, ev
# 面の番号 → 設計（stages40 の番号）と名前
FINE = '--fine' in sys.argv
FINAL = {21: (21, None), 23: (23, None), 28: (32, "段々とすり鉢"), 29: (38, "トランポリンのくぼ地"), 30: (39, "崖の段々をくだれ"), 31: (31, None), 32: (33, "ワープの二つの入口"),
         34: (34, None), 38: (29, "風で谷こえ コンベアの島")}
def one(pg, slot):
    key, name = FINAL[slot]; st = dict(stages40.ST[key]); 
    if name: st['name'] = name
    res = dict(grid=(1 if FINE else 2), n=slot, name=st['name'], opt='roll', map=st['map'], h=st.get('h')); t = time.time()
    G_ = (1, 0.02) if FINE else (2, 0.04); hits, tot, comp = SC.run(pg, st, 'roll', G_[0], G_[1])
    c = SC.center(comp, G_[0], G_[1])
    res.update(hits=len(hits), total=tot, rate=round(100 * len(hits) / tot, 2), region=len(comp), a=c[0], p=c[1], margin=c[2], arange=c[3], prange=c[4])
    rt = pg.evaluate("([st,a,p,o])=>LAB.route(st,a,p,o,0)", [st, c[0], c[1], 'roll']); res.update(hio=rt['hio'], pts=rt['pts'], chs=rt['chs'])
    # 道の数：1打目の倒し方ごとに、2打目でクリアできるか
    routes = []; hsig = {}
    for o in ('roll', 'fly'):
        rows = pg.evaluate("([st,o])=>LAB.scan2(st,o,0,359.99,3,0.1,1.0,0.05,0)", [st, o]); first = {}
        for r in rows:
            if r[3] & 1: hsig.setdefault((o, r[2]), []).append(r[:2])
            elif not (r[3] & 6): first.setdefault(r[2], []).append(r[:2])
        for sig, rs in first.items():
            cl = ev.clusters(rs, 3, 0.05)[0]
            if len(cl) < 4: continue
            ci = ev.cinfo(cl, 3, 0.05); s2 = pg.evaluate("([st,f])=>LAB.second(st,f,0)", [st, [ci['a'], ci['p'], o]])
            if s2['ok'] >= 2: routes.append(dict(o=o, sig=sig, n=len(cl), a=ci['a'], p=ci['p'], ok2=s2['ok'], n2=s2['n']))
    res['routes2'] = routes; res['route_sigs'] = sorted(set(r['sig'] for r in routes))
    res['hio_routes'] = [dict(o=o, sig=sig, n=len(c2)) for (o, sig), rs in hsig.items() for c2 in ev.clusters(rs, 3, 0.05) if len(c2) >= 2]
    if any('q' in r or 'c' in r for r in st['map']):
        res['waits'] = {str(w / 2): pg.evaluate("([st,a,p,o,w])=>LAB.route(st,a,p,o,w).hio", [st, c[0], c[1], 'roll', w / 2]) for w in range(0, 14)}
    bots = [pg.evaluate("([st,lv,seed])=>LAB.bot(st,lv,seed,3,0.03)", [st, 1, 1000 + s]) for s in range(6 if FINE else 3)]
    res['bot_clear'] = sum(1 for b in bots if b['clear']); res['bot_n'] = len(bots)
    cs = [b['strokes'] for b in bots if b['clear']]; res['bot_avg'] = round(sum(cs) / len(cs), 2) if cs else None; res['bot_par'] = sum(1 for b in bots if b['clear'] and b['strokes'] <= 2)
    res['sec'] = round(time.time() - t); return res
if __name__ == '__main__':
    with sync_playwright() as pw:
        b, ctx, pg, errs = open_page(pw)
        for n in [int(x) for x in sys.argv[1].split(',')]:
            r = one(pg, n); json.dump(r, open('res_%02d.json' % n, 'w'), ensure_ascii=False)
            print('S%02d %s rate %.2f%% region %d a=%s p=%s m%d a%s p%s hio=%s 道 %s(+HIO %d) bot %d/%d avg %s par %d waits %s chs %s (%ds)' % (n, r['name'], r['rate'], r['region'], r['a'], r['p'], r['margin'], r['arange'], r['prange'], r['hio'],
                  r['route_sigs'], len(r['hio_routes']), r['bot_clear'], r['bot_n'], r['bot_avg'], r['bot_par'], r.get('waits') and sum(r['waits'].values()), r['chs'], r['sec']), flush=True)
        if errs: print('ERR', errs[:3])
        b.close()
