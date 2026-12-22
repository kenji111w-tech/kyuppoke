# tw.py 番号 a 打ち方 p0 p1 t0 t1 : 強さ×おやつの時刻の表
import sys
from lab import *
import stagesB
n = int(sys.argv[1]); a = float(sys.argv[2]); o = sys.argv[3]; p0, p1, t0, t1 = map(float, sys.argv[4:8])
with sync_playwright() as pw:
    b, ctx, pg, errs = open_page(pw); st = stagesB.ST[n]
    r = pg.evaluate("""([st,a,o,p0,p1,t0,t1])=>{ const out=[]; for(let p=p0;p<=p1+1e-9;p+=0.05){ let row=''; for(let t=t0;t<=t1+1e-9;t+=0.05){ LAB.load(st); const oo=Object.assign({},LAB.OPTS[o],{ab:+t.toFixed(2)}); LAB.shot(a,+p.toFixed(2),oo); const G=__game.G; row+=(G.phase==='sink'&&G.strokes===1)?(G.abilityUsed?'#':'o'):'.'; } out.push(p.toFixed(2)+' '+row); } return out; }""", [st, a, o, p0, p1, t0, t1])
    print('t %.2f..%.2f step .05' % (t0, t1)); print('\n'.join(r)); b.close()
