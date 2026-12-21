import sys, json, time
from lab import *
import stages20, scan
LV = lambda n: 0 if n <= 4 else 1 if n <= 6 else 2 if n <= 9 else 3
def one(pg, n, full=True):
    st = stages20.STAGES[n - 1]; o = st['opts'][0]; res = dict(n=n, name=st['name'], opt=o)
    t = time.time()
    da, dp = (1, 0.02) if full else (2, 0.04)
    hits, tot, comp = scan.run(pg, st, o, da, dp)
    c = scan.center(comp, da, dp)
    if st.get('fix'):
        fa, fp = st['fix']; assert [fa, fp] in [[round(h[0]), h[1]] for h in hits], 'fix not hio'
        As = [h[0] for h in hits if h[1] == fp and abs(h[0] - fa) < 12]; Ps = [h[1] for h in hits if round(h[0]) == fa]
        c = (fa, fp, 1, (min(As), max(As)), (min(Ps), max(Ps)))
    res.update(hits=len(hits), total=tot, rate=round(100 * len(hits) / tot, 2), region=len(comp), a=c[0], p=c[1], margin=c[2], arange=c[3], prange=c[4])
    rt = pg.evaluate("([st,a,p,o])=>LAB.route(st,a,p,o,0)", [st, c[0], c[1], o])
    res.update(hio=rt['hio'], pts=rt['pts'], chs=rt['chs'])
    # ほかの技の HIO（お手本用）
    res['alt'] = {}
    for o2 in st.get('alt', []):
        h2, t2, c2 = scan.run(pg, st, o2, 2, 0.04)
        if c2:
            cc = scan.center(c2, 2, 0.04); r2 = pg.evaluate("([st,a,p,o])=>LAB.route(st,a,p,o,0)", [st, cc[0], cc[1], o2])
            res['alt'][o2] = dict(a=cc[0], p=cc[1], region=len(c2), hio=r2['hio'])
    # チョークン：待つ時間ごとの HIO
    if any('c' in r for r in st['map']):
        res['waits'] = {str(w): pg.evaluate("([st,a,p,o,w])=>LAB.route(st,a,p,o,w).hio", [st, c[0], c[1], o, w]) for w in [0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5, 5.5, 6, 6.5, 7, 7.5]}
    # bot
    bots = [pg.evaluate("([st,lv,seed])=>LAB.bot(st,lv,seed,3,0.03)", [st, LV(n), 1000 + s]) for s in range(6)]
    res['bot_clear'] = sum(1 for b in bots if b['clear']); res['bot_n'] = len(bots)
    cs = [b['strokes'] for b in bots if b['clear']]; res['bot_avg'] = round(sum(cs) / len(cs), 2) if cs else None; res['bot_par'] = sum(1 for b in bots if b['clear'] and b['strokes'] <= 2)
    res['sec'] = round(time.time() - t)
    return res
if __name__ == '__main__':
    ids = [int(x) for x in sys.argv[1].split(',')]; full = '--coarse' not in sys.argv
    with sync_playwright() as pw:
        b, ctx, pg, errs = open_page(pw)
        for n in ids:
            r = one(pg, n, full)
            json.dump(r, open('res_%02d.json' % n, 'w'), ensure_ascii=False)
            print('S%02d %-5s rate %.2f%% region %d route a=%s p=%s margin %d a%s p%s hio=%s bot %d/%d avg %s par %d alt %s waits %s chs %s (%ds)' % (n, r['opt'], r['rate'], r['region'], r['a'], r['p'], r['margin'], r['arange'], r['prange'], r['hio'], r['bot_clear'], r['bot_n'], r['bot_avg'], r['bot_par'], r['alt'], r.get('waits'), r['chs'], r['sec']), flush=True)
        if errs: print('ERR', errs[:3])
        b.close()
