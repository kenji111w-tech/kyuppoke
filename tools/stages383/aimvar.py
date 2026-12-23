from lab81 import *
JS = """([i,step,clear,first])=>{ const g=__game,G=g.G,c=g.STAGES[i]; g.startStage(c,i); G.phase='aim'; G.timer=0; const b=G.ball, ts=G.enemies.map(e=>Math.atan2(e.y-b.y,e.x-b.x));
 const free=a=>ts.every(t=>{let d=Math.abs(t-a)%(2*Math.PI); if(d>Math.PI) d=2*Math.PI-d; return d>=clear*Math.PI/180;}); let A=-Math.PI/2, done=false;
 for(let k=0;k<=24&&!done;k++) for(const sg of k?[first,-first]:[1]){ const a=-Math.PI/2+sg*k*step*Math.PI/180; if(free(a)){A=a;done=true;break;} }
 const deg=A*180/Math.PI; return [Math.round((deg+360)%360), GATE.aimHio({map:c.map,h:c.h}, deg)]; }"""
with sync_playwright() as pw:
    b, ctx, pg, errs = open_page(pw)
    for step, clear, first in ((15,12,-1),(20,12,1),(20,12,-1),(10,15,1),(10,15,-1),(15,20,1),(15,20,-1)):
        out = [(i+1,)+tuple(pg.evaluate(JS,[i,step,clear,first])) for i in range(3,100)]
        print(step, clear, first, [o for o in out if o[2]], flush=True)
    b.close()
