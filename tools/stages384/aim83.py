import sys, math
from lab81 import *
import finals81
with sync_playwright() as pw:
    b, ctx, pg, errs = open_page(pw)
    for n in [int(x) for x in sys.argv[1:]]:
        st = finals81.get(n)['st']
        r = pg.evaluate("""st=>{ LAB.load(st); const G=__game.G,b=G.ball, ts=G.enemies.map(e=>Math.atan2(e.y-b.y,e.x-b.x)); const free=a=>ts.every(t=>{let d=Math.abs(t-a)%(2*Math.PI); if(d>Math.PI) d=2*Math.PI-d; return d>=12*Math.PI/180;}); const out=[];
          for(let k=0;k<=12;k++) for(const sg of k?[1,-1]:[1]){ const a=-Math.PI/2+sg*k*15*Math.PI/180; if(!free(a)) continue; const deg=Math.round((a*180/Math.PI+360)%360); const h=GATE.aimHio(st,deg); out.push([deg,h]); if(h===0) return out; } return out; }""", st)
        print(n, r)
    b.close()
