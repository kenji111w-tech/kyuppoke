# ルートを「まっすぐの道」に決めなおす（FIX）・ルートのまわりの窓（角度・強さ）
import json, sys
from lab import *
import stages40, fin
FIX = {23: (212, 0.64), 31: (315, 0.66), 34: (316, 0.66)}
with sync_playwright() as pw:
    b, ctx, pg, errs = open_page(pw)
    for n in sorted(fin.FINAL):
        r = json.load(open('res_%02d.json' % n)); st = dict(map=r['map'], h=r.get('h') or None)
        if st['h'] is None: del st['h']
        if n in FIX:
            a, p = FIX[n]; rt = pg.evaluate("([st,a,p,o])=>LAB.route(st,a,p,o,0)", [st, a, p, 'roll'])
            if rt['hio']: r.update(a=a, p=p, pts=rt['pts'], chs=rt['chs'], hio=True)
            else: print('  FIX not hio', n)
        a, p = r['a'], r['p']
        f = lambda a2, p2: pg.evaluate("([st,a,p])=>{ LAB.load(st); LAB.shot(a,p,'roll'); const G=__game.G; return G.phase==='sink'&&G.strokes===1; }", [st, a2, round(p2, 2)])
        lo = a
        while a - lo < 25 and f(lo - 1, p): lo -= 1
        hi = a
        while hi - a < 25 and f(hi + 1, p): hi += 1
        pl = p
        while pl > 0.11 and f(a, pl - 0.01): pl = round(pl - 0.01, 2)
        ph = p
        while ph < 0.995 and f(a, ph + 0.01): ph = round(ph + 0.01, 2)
        r['awin'] = [lo, hi]; r['pwin'] = [pl, ph]
        json.dump(r, open('res_%02d.json' % n, 'w'), ensure_ascii=False)
        print('S%02d a=%s p=%s 角度の窓 %s〜%s（%d°） 強さの窓 %.2f〜%.2f rate %.2f%%(%d°きざみ) 道 %s +HIO %d bot %d/%d avg %s waits %s' % (n, a, p, lo, hi, hi - lo + 1, pl, ph, r['rate'], r.get('grid', 1), r['route_sigs'], len(r['hio_routes']), r['bot_clear'], r['bot_n'], r['bot_avg'], r.get('waits') and '%d/%d' % (sum(r['waits'].values()), len(r['waits']))), flush=True)
    b.close()
