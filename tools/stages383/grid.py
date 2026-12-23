# grid.py 面 a0 a1 p0 p1 : finals の面で HIO の表（1°×0.01）
import sys
from lab81 import *
import finals81
n=int(sys.argv[1]); a0,a1=int(sys.argv[2]),int(sys.argv[3]); p0,p1=float(sys.argv[4]),float(sys.argv[5])
with sync_playwright() as pw:
    b, ctx, pg, errs = open_page(pw); st=finals81.get(n)['st']
    r=pg.evaluate("([st,a0,a1,p0,p1])=>{ const out=[]; for(let a=a0;a<=a1;a++){ let s=''; for(let p=p0;p<=p1+1e-9;p+=0.01) s+=GATE.hioShot(st,a,Math.round(p*100)/100,'roll')?'#':'.'; out.push(a+' '+s); } return out; }",[st,a0,a1,p0,p1])
    print('\n'.join(r)); b.close()
