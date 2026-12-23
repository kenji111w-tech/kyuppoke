# pert.py 番号 [R] : いまの面の敵を1体だけ R マスまで動かして、a 直打ち 0・c 一列度 1.0・b 5°・いまのルートの近くで HIO が残る置き方を出す
import sys, json
from lab81 import *
import st81
n = int(sys.argv[1]); R = int(sys.argv[2]) if len(sys.argv) > 2 else 2
JS = """([st,id,R])=>{ const g=__game,G=g.G, rt=g.HIO_ROUTES[id], oo=g.routeOpts(rt.c); const mp=st.map.map(r=>r.split('')); const ens=[]; mp.forEach((r,j)=>r.forEach((c,i)=>{ if(c==='r') ens.push([i,j]); }));
  const out=[]; const test=(m)=>{ const s={map:m.map(r=>r.join('')),h:st.h}; const d=GATE.direct(s); const ds=d.reduce((x,y)=>x+y.n,0); if(ds) return null; const ge=GATE.geo(s); if(ge.col<1) return null;
    let hit=0, best=null; for(const da of [0,-1,1,-2,2,-3,3,-4,4]) for(const dp of [0,-0.03,0.03,-0.06,0.06]){ const p=Math.round((rt.p+dp)*100)/100; if(p>1||p<0.1) continue; if(GATE.hioShot(s,rt.a+da,p,oo)){ hit++; if(!best) best=[rt.a+da,p]; } }
    if(!hit) return null; const dn=Math.abs(((best[0]-ge.near+540)%360)-180); return {hit,best,col:ge.col,dn:+dn.toFixed(1)}; };
  for(let e=0;e<ens.length;e++){ const [i0,j0]=ens[e]; for(let dj=-R;dj<=R;dj++) for(let di=-R;di<=R;di++){ if(!di&&!dj) continue; const i=i0+di,j=j0+dj; if(!mp[j]||mp[j][i]!=='.') continue;
      const m=mp.map(r=>r.slice()); m[j0][i0]='.'; m[j][i]='r'; const r=test(m); if(r&&r.dn>=5) out.push([ens.map((x,q)=>q===e?[i,j]:x).map(x=>x.join(',')).join('|'), r]); } }
  return {rt:[rt.a,rt.p,rt.c], ens, out}; }"""
with sync_playwright() as pw:
    b, ctx, pg, errs = open_page(pw)
    sid = st81._CUR[str(n)]['id']; r = pg.evaluate(JS, [st81.st(n), sid, R])
    print(n, 'route', r['rt'], 'ens', r['ens'])
    for cs, v in sorted(r['out'], key=lambda x: -x[1]['hit']): print('  ', cs, v)
    b.close()
