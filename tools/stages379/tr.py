# tr.py 番号[@敵のマス|…] a,p,打ち方[,ab] ...
import sys
from lab import *
import stagesB, auto
f = sys.argv[1].split('@'); n = int(f[0]); st = stagesB.ST[n]
if len(f) > 1: st = auto.put(auto.strip(st, 'gjzpt'), f[1].split('|'))
with sync_playwright() as pw:
    b, ctx, pg, errs = open_page(pw)
    for s in [x.split(',') for x in sys.argv[2:]]:
        a, p, o = float(s[0]), float(s[1]), s[2]; ab = float(s[3]) if len(s) > 3 else None
        oo = dict(pg.evaluate("(o)=>LAB.OPTS[o]", o))
        if ab is not None: oo['ab'] = ab
        t = pg.evaluate("([st,a,p,o])=>LAB.trace(st,a,p,o,0)", [st, a, p, oo])
        print('--', s, ' '.join('%s:%.1f,%.1f,%.1f%s v%s k%d' % (q[0], q[1], q[2], q[3], q[5], q[4], q[6]) for q in t[::3]), t[-1][1:4], t[-1][7])
    b.close()
