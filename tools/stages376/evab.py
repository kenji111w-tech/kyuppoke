import sys, json, time
from lab import *
import stages40, ev
def run(pg, n, o='roll', a0=0, a1=359.99, da=3, p0=0.3, p1=1.0, dp=0.05, t0=0.1, t1=2.5, dt=0.1):
    st = stages40.ST[n]
    print('== %d %s 敵:%s' % (n, st['name'], ev.enemies(st)), flush=True)
    t = time.time(); rows = pg.evaluate("([st,o,a0,a1,da,p0,p1,dp,t0,t1,dt])=>LAB.scanAb(st,o,a0,a1,da,p0,p1,dp,t0,t1,dt)", [st, o, a0, a1, da, p0, p1, dp, t0, t1, dt])
    by = {}
    for a, p, tt, sig in rows: by.setdefault((a, p), []).append(tt)
    print('  [%s+おやつ] HIO の (a,p) %d 通り・(a,p,t) %d 通り (%.0fs)' % (o, len(by), len(rows), time.time() - t))
    for (a, p), ts in sorted(by.items(), key=lambda kv: -len(kv[1]))[:12]: print('     a=%s p=%s t=%s〜%s (%d)' % (a, p, min(ts), max(ts), len(ts)))
    return rows
if __name__ == '__main__':
    with sync_playwright() as pw:
        b, ctx, pg, errs = open_page(pw)
        for n in [int(x) for x in sys.argv[1].split(',')]:
            ev.quick(pg, n, 3, 0.05, show=1)
            run(pg, n)
        b.close()
