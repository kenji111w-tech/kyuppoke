# paths.py 番号[@敵] a0 a1 da p1,p2.. [打ち方] : まん中近く（d<0.3）を通ったマスの列
import sys
from lab import *
import stagesB, auto
f = sys.argv[1].split('@'); n = int(f[0]); st = stagesB.ST[n]
if len(f) > 1: st = auto.put(auto.strip(st, 'gjzpt'), f[1].split('|'))
a0, a1, da = map(float, sys.argv[2:5]); ps = [float(x) for x in sys.argv[5].split(',')]; o = sys.argv[6] if len(sys.argv) > 6 else 'roll'
with sync_playwright() as pw:
    b, ctx, pg, errs = open_page(pw)
    a = a0
    while a <= a1 + 1e-9:
        for p in ps:
            r = pg.evaluate("""([st,a,p,o])=>{ const g=__game,G=g.G; LAB.load(st); const rr=a*Math.PI/180; g.shoot({x:Math.cos(rr),y:Math.sin(rr)},p,Object.assign({},LAB.OPTS[o]));
              const seq=[]; let n=0; const b=G.ball;
              while(n<12000&&G.phase==='roll'){ g.update(1/240); n++; const i=Math.floor(b.x),j=Math.floor(b.y),d=Math.hypot(b.x-i-.5,b.y-j-.5); const last=seq[seq.length-1];
                if(last&&last.i===i&&last.j===j){ if(d<last.d){ last.d=d; last.v=Math.hypot(b.vx,b.vy); last.air=b.air; } } else seq.push({i,j,d,v:Math.hypot(b.vx,b.vy),air:b.air}); }
              return { seq: seq.filter(s=>s.d<0.3).map(s=>[s.i,s.j,+s.d.toFixed(2),+s.v.toFixed(1),s.air?'A':'']), end:[+b.x.toFixed(2),+b.y.toFixed(2)], phase:G.phase, hurt:(G.chs&&G.chs.hurt)||0 }; }""", [st, a, p, o])
            print('%5.1f %.2f %s%s' % (a, p, ' '.join('%d,%d%s' % (q[0], q[1], q[4]) for q in r['seq']), ' => %s %s%s' % (r['end'], r['phase'], ' HURT' if r['hurt'] else '')))
        a += da
    b.close()
