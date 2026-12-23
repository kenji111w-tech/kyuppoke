# pert2.py 地図番号 a p 敵の番号,.. R [da=4] [dp=0.1] [minhit=3] : 敵を いくつか同時に R マスまで動かして（番号は 上の行から・左から）
#   ルート (a,p) の近く（a±da を 2°・p±dp を 0.05 きざみ）に HIO が残り、a 直打ち 0・c 一列度 1.0 以上 の置き方を出す（HIO の数が多い順）
import sys, json
from lab81 import *
import st81
n = int(sys.argv[1]); a0 = float(sys.argv[2]); p0 = float(sys.argv[3]); IDX = [int(x) for x in sys.argv[4].split(',')]; R = int(sys.argv[5]); DA = int(sys.argv[6]) if len(sys.argv) > 6 else 4; DP = float(sys.argv[7]) if len(sys.argv) > 7 else 0.1; MH = int(sys.argv[8]) if len(sys.argv) > 8 else 3
JS = """([st,a0,p0,IDX,R,DA,DP,MH])=>{ const mp=st.map.map(r=>r.split('')); const ens=[]; mp.forEach((r,j)=>r.forEach((c,i)=>{ if(c==='r') ens.push([i,j]); }));
  const out=[]; let tested=0; const As=[], Ps=[]; for(let a=a0-DA;a<=a0+DA+1e-9;a+=2) As.push(a); for(let p=p0-DP;p<=Math.min(1,p0+DP)+1e-9;p+=0.05) Ps.push(Math.round(p*100)/100);
  const opts=IDX.map(e=>{ const [i0,j0]=ens[e], o=[]; for(let dj=-R;dj<=R;dj++) for(let di=-R;di<=R;di++){ const i=i0+di,j=j0+dj; if(mp[j]&&(mp[j][i]==='.'||(di===0&&dj===0))) o.push([i,j]); } return o; });
  const cur=IDX.map(()=>0); const rec=(k)=>{ if(k===IDX.length){ const m=mp.map(r=>r.slice()); for(const e of IDX) m[ens[e][1]][ens[e][0]]='.'; const pos=ens.map(x=>x.slice());
        for(let q=0;q<IDX.length;q++){ const [i,j]=opts[q][cur[q]]; if(m[j][i]!=='.') return; m[j][i]='r'; pos[IDX[q]]=[i,j]; }
        for(let x=0;x<pos.length;x++) for(let y=x+1;y<pos.length;y++) if(Math.abs(pos[x][0]-pos[y][0])+Math.abs(pos[x][1]-pos[y][1])<1) return;
        const s={map:m.map(r=>r.join('')),h:st.h}; tested++; let hit=0, best=null; const hs=[];
        for(const a of As) for(const p of Ps) if(GATE.hioShot(s,a,p,'roll')){ hit++; hs.push([a,p]); }
        if(hit<MH) return; const d=GATE.direct(s); if(d.reduce((x,y)=>x+y.n,0)) return; const ge=GATE.geo(s); if(ge.col<1) return;
        const mid=hs[Math.floor(hs.length/2)]; const dn=Math.abs(((mid[0]-ge.near+540)%360)-180); if(dn<5) return;
        out.push([pos.map(x=>x.join(',')).join('|'), hit, mid, ge.col, +dn.toFixed(1)]); return; }
    for(let c=0;c<opts[k].length;c++){ cur[k]=c; rec(k+1); } };
  rec(0); return {ens, tested, out}; }"""
with sync_playwright() as pw:
    b, ctx, pg, errs = open_page(pw)
    r = pg.evaluate(JS, [st81.st(n), a0, p0, IDX, R, DA, DP, MH])
    print(n, 'ens', r['ens'], 'tested', r['tested'])
    for x in sorted(r['out'], key=lambda x: -x[1]): print('  ', x)
    b.close()
