# line.py 番号[@敵] a,p,打ち方[,ab] ... : その打ちが まん中近くを通ったマス（i,j d v 空中）と止まった所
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
        r = pg.evaluate("""([st,a,p,o])=>{ const g=__game,G=g.G; LAB.load(st); const rr=a*Math.PI/180; g.shoot({x:Math.cos(rr),y:Math.sin(rr)},p,Object.assign({},o));
          const seq=[]; let n=0; const b=G.ball;
          while(n<12000&&G.phase==='roll'){ g.update(1/240); n++; const i=Math.floor(b.x),j=Math.floor(b.y),d=Math.hypot(b.x-i-.5,b.y-j-.5); const last=seq[seq.length-1];
            if(last&&last.i===i&&last.j===j){ if(d<last.d){ last.d=d; last.v=Math.hypot(b.vx,b.vy); last.air=b.air; } } else seq.push({i,j,d,v:Math.hypot(b.vx,b.vy),air:b.air,t:n/240}); }
          return { seq: seq.map(s=>[s.i,s.j,+s.d.toFixed(2),+s.v.toFixed(1),s.air?'A':'_',+s.t.toFixed(1)]), end:[+b.x.toFixed(2),+b.y.toFixed(2),+b.z.toFixed(2)], phase:G.phase, alive:G.enemies.filter(e=>e.alive).length, used:!!G.abilityUsed }; }""", [st, a, p, oo])
        print('--', ','.join(s), ' '.join('%d,%d(%.2f v%s%s)' % (q[0], q[1], q[2], q[3], q[4]) for q in r['seq']), '=>', r['end'], r['phase'], 'alive', r['alive'], 'used', r['used'])
    b.close()
