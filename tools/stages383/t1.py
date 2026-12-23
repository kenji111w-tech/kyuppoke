import sys
from lab81 import *
import st81
n=int(sys.argv[1])
with sync_playwright() as pw:
    b, ctx, pg, errs = open_page(pw); st=st81.st(n)
    for arg in sys.argv[2:]:
        f=arg.split(':'); a=float(f[0]); p=float(f[1]); ab=float(f[2]) if len(f)>2 and f[2] else None; o=f[3] if len(f)>3 else 'roll'
        r=pg.evaluate("([st,a,p,o,ab])=>{ const oo=Object.assign({},LAB.OPTS[o]); if(ab!=null) oo.ab=ab; LAB.load(st); const r=LAB.sshot(a,p,oo); const G=__game.G; return [r, G.abilityUsed, G.ability, G.phase, +G.ball.x.toFixed(2), +G.ball.y.toFixed(2), G.enemies.map(e=>[e.x,e.y,e.alive,e.kind||e.type])]; }",[st,a,p,o,ab])
        print(arg, r, flush=True)
    b.close()
