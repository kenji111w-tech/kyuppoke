# pc.py 番号 a:p ... : 敵をぬいた地図（すみに仮の敵2体）で打って、球が通るマス（まん中からの近さ・時刻・速さ）を出す
import sys
from lab81 import *
import st81, auto
n=int(sys.argv[1])
with sync_playwright() as pw:
    b, ctx, pg, errs = open_page(pw); st=auto.strip(st81.ST[n]); mp=[list(r) for r in st['map']]
    k=0
    for (i,j) in [(1,1),(len(mp[0])-2,1),(1,len(mp)-2),(len(mp[0])-2,len(mp)-2)]:
        if mp[j][i]=='.' and k<2: mp[j][i]='r'; k+=1
    st=dict(map=[''.join(r) for r in mp], **({'h':st['h']} if st.get('h') else {}))
    for arg in sys.argv[2:]:
        f=arg.split(':'); a=float(f[0]); p=float(f[1]); o=f[2] if len(f)>2 else 'roll'
        r=pg.evaluate("""([st,a,p,o])=>{ const g=__game,G=g.G; LAB.load(st); const rr=a*Math.PI/180; g.shoot({x:Math.cos(rr),y:Math.sin(rr)},p,Object.assign({},LAB.OPTS[o])); const b=G.ball; let n=0; const seen=new Map(), ord=[];
          while(G.phase==='roll'&&n<2400){ g.update(1/120); n++; const i=Math.floor(b.x), j=Math.floor(b.y), key=i+','+j, d=Math.hypot(b.x-i-.5,b.y-j-.5), sp=Math.hypot(b.vx,b.vy);
            if(!seen.has(key)){ seen.set(key,{d,t:n/120,sp,air:b.air?1:0}); ord.push(key); } else { const s=seen.get(key); if(d<s.d){ s.d=d; s.sp=sp; } } }
          return [ord.map(k=>[k,+seen.get(k).d.toFixed(2),+seen.get(k).t.toFixed(2),+seen.get(k).sp.toFixed(1),seen.get(k).air]), G.phase, +b.x.toFixed(2), +b.y.toFixed(2)]; }""",[st,a,p,o])
        print(arg, r[1], r[2], r[3]); print('   '+' '.join('%s(%s,v%s%s)'%(c[0],c[1],c[3],'A' if c[4] else '') for c in r[0] if c[1]<0.45))
    b.close()
