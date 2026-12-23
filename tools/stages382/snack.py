# おやつの面を手で決める：snack.py 番号 a0 a1 p0 p1 t0 t1 [da dp dt]  → おやつありの HIO（a,p,t）と、その面の おやつなしの HIO（ころがし 3°×0.05）
import sys, collections
from lab81 import *
import st81
NS = "--ns" in sys.argv; sys.argv = [x for x in sys.argv if x != "--ns"]
n = int(sys.argv[1]); a0, a1, p0, p1, t0, t1 = map(float, sys.argv[2:8]); da, dp, dt = (list(map(float, sys.argv[8:11])) + [1, 0.05, 0.1])[:3] if len(sys.argv) > 8 else (1, 0.05, 0.1)
with sync_playwright() as pw:
    b, ctx, pg, errs = open_page(pw); st = st81.st(n)
    ab = pg.evaluate("([st,a0,a1,da,p0,p1,dp,t0,t1,dt])=>LAB.scanAb(st,'roll',a0,a1,da,p0,p1,dp,t0,t1,dt)", [st, a0, a1, da, p0, p1, dp, t0, t1, dt])
    by = collections.defaultdict(list)
    for a, p, t, sig in ab: by[(a, p)].append(t)
    print(n, 'おやつあり HIO', len(ab), '（a,p の組 %d）' % len(by))
    for (a, p), ts in sorted(by.items()): print('   a=%s p=%s t=%s..%s (%d)' % (a, p, min(ts), max(ts), len(ts)))
    if NS:
        rows = pg.evaluate("st=>LAB.scan2(st,'roll',0,359.9,3,0.1,1.0,0.05,0)", st); h = [r for r in rows if r[3] & 1]
        print('   おやつなし ころがし HIO', len(h), h[:6])
    b.close()
