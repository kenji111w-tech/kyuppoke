import json, sys
from lab import *
import stages20
FIX = {2: (316, .52), 3: (270, .5), 4: (270, .54), 5: (270, .5), 6: (222, .62), 7: (270, .88), 8: (270, .68), 9: (270, .6), 10: (286, .88), 11: (176, .66), 12: (270, .62), 13: (270, .5), 14: (270, .58),
       15: (270, .78), 16: (270, .5), 17: (225, .54), 18: (270, .52), 19: (180, .62), 20: (270, .42)}
with sync_playwright() as pw:
    b, ctx, pg, errs = open_page(pw)
    for n in ([int(x) for x in sys.argv[1:]] or range(1, 21)):
        st = stages20.STAGES[n - 1]; r = json.load(open('res_%02d.json' % n)); o = r['opt']
        if n in FIX:
            a, p = FIX[n]; rt = pg.evaluate("([st,a,p,o])=>LAB.route(st,a,p,o,0)", [st, a, p, o])
            if rt['hio']: r.update(a=a, p=p, pts=rt['pts'], chs=rt['chs'], hio=True)
            else: print('  FIX not hio', n, a, p)
        a, p = r['a'], r['p']
        # ルートのまわりの窓（つながっている角度の幅・強さの幅）
        f = lambda a2, p2: pg.evaluate("([st,a,p,o])=>{ LAB.load(st); LAB.shot(a,p,o); const G=__game.G; return G.phase==='sink'&&G.strokes===1; }", [st, a2, round(p2, 2), o])
        lo = a
        while a - lo < 25 and f(lo - 1, p): lo -= 1
        hi = a
        while hi - a < 25 and f(hi + 1, p): hi += 1
        pl = p
        while pl > 0.11 and f(a, pl - 0.01): pl = round(pl - 0.01, 2)
        ph = p
        while ph < 0.995 and f(a, ph + 0.01): ph = round(ph + 0.01, 2)
        r['awin'] = [lo, hi]; r['pwin'] = [pl, ph]
        if 'waits' in r:
            r['waits'] = {str(w / 4): pg.evaluate("([st,a,p,o,w])=>LAB.route(st,a,p,o,w).hio", [st, a, p, o, w / 4]) for w in range(0, 33)}
        json.dump(r, open('res_%02d.json' % n, 'w'), ensure_ascii=False)
        print('S%02d %s a=%s p=%s  角度の窓 %d〜%d（%d°）  強さの窓 %.2f〜%.2f  bot %d/%d avg %s  waits %s' % (n, o, a, p, lo, hi, hi - lo + 1, pl, ph, r['bot_clear'], r['bot_n'], r['bot_avg'],
              (sum(1 for v in r['waits'].values() if v), len(r['waits'])) if 'waits' in r else ''), flush=True)
    b.close()
