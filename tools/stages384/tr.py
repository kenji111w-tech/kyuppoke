import sys
from lab81 import *
import st81
n=int(sys.argv[1])
with sync_playwright() as pw:
    b, ctx, pg, errs = open_page(pw); st=st81.st(n)
    for arg in sys.argv[2:]:
        f=arg.split(':'); a=float(f[0]); p=float(f[1]); ab=float(f[2]) if len(f)>2 and f[2] else None; o=f[3] if len(f)>3 else 'roll'
        r=pg.evaluate("([st,a,p,o,ab])=>{ const oo=Object.assign({},LAB.OPTS[o]); if(ab!=null) oo.ab=ab; return LAB.trace(st,a,p,oo,0); }",[st,a,p,o,ab])
        print(arg, ' '.join('%s:(%.1f,%.1f)v%s%s' % (q[0],q[1],q[2],q[4],q[5] if q[5]=='A' else '') + ('[%d]'%q[6]) for q in r[::2]), r[-1][7], flush=True)
    b.close()
