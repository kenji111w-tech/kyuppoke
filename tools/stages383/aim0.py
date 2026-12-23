from lab81 import *
JS = """([i])=>{ const g=__game,G=g.G,c=g.STAGES[i]; g.startStage(c,i); G.phase='aim'; G.timer=0; const b=G.ball, ts=G.enemies.map(e=>Math.atan2(e.y-b.y,e.x-b.x));
 const free=a=>ts.every(t=>{let d=Math.abs(t-a)%(2*Math.PI); if(d>Math.PI) d=2*Math.PI-d; return d>=12*Math.PI/180;});
 for(let k=0;k<=12;k++) for(const sg of k?[1,-1]:[1]){ const a=-Math.PI/2+sg*k*15*Math.PI/180; if(!free(a)) continue; const deg=Math.round((a*180/Math.PI+360)%360); if(GATE.aimHio({map:c.map,h:c.h}, deg)===0) return [c.id,deg]; } return [c.id,null]; }"""
with sync_playwright() as pw:
    b, ctx, pg, errs = open_page(pw)
    print({k: v for k, v in (pg.evaluate(JS, [n - 1]) for n in [int(x) for x in sys.argv[1:]])})
    b.close()
