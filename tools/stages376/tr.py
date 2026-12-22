import sys
from lab import *
import stages40
n = int(sys.argv[1]); shots = [s.split(',') for s in sys.argv[2:]]
with sync_playwright() as pw:
    b, ctx, pg, errs = open_page(pw)
    st = stages40.ST[n]
    for s in shots:
        a, p, o = float(s[0]), float(s[1]), s[2]; ab = float(s[3]) if len(s) > 3 else None
        oo = dict(pg.evaluate("(o)=>LAB.OPTS[o]", o)); 
        if ab is not None: oo['ab'] = ab
        t = pg.evaluate("([st,a,p,o])=>LAB.trace(st,a,p,o,0)", [st, a, p, oo])
        print('--', s, ' '.join('%s:%.1f,%.1f,%.1f%s v%s k%d' % (q[0], q[1], q[2], q[3], q[5], q[4], q[6]) for q in t[::2]), t[-1][7])
    b.close()
