# おやつの面：おやつを使わない／使う 2打の道を数える（1打目の倒し方ごと）。two89.py 面 [ab,ab,...] → res_XX.json の routes2 に足す
import sys, json
from lab81 import *
import finals81 as finals, ev
n = int(sys.argv[1]); ABS = [float(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else [0.4, 0.7, 1.0]
with sync_playwright() as pw:
    b, ctx, pg, errs = open_page(pw)
    st = finals.get(n)['st']; out = []
    for o, ab in [('roll', None)] + [('roll', t) for t in ABS] + [('fly', None)]:
        rows = pg.evaluate("([st,o,da,dp,ab])=>LAB.scan3(st,o,da,dp,ab)", [st, o, 3, 0.05, ab]); first = {}
        for r in rows:
            if not (r[3] & 7): first.setdefault(r[2], []).append(r[:2])
        for sig, rs in sorted(first.items(), key=lambda kv: -len(kv[1]))[:6]:
            c1 = ev.clusters(rs, 3, 0.05)[0]
            if len(c1) < 4: continue
            ci = ev.cinfo(c1, 3, 0.05)
            oo = dict(pg.evaluate("(o)=>LAB.OPTS[o]", o))
            if ab is not None: oo['ab'] = ab
            s2 = pg.evaluate("""([st,f,ABS])=>{ const g=__game,G=g.G; const re=()=>{ LAB.load(st); LAB.shot(f[0],f[1],f[2]); return G.phase==='aim'&&G.stock>0; };
              if(!re()) return {ok:0,n:0}; const b=G.ball, ts=G.enemies.filter(e=>e.alive).map(e=>[e.x,e.y]); if(G.cup) ts.push([G.cup.x,G.cup.y]); const cands=[];
              for(const [x,y] of ts){ const a0=Math.atan2(y-b.y,x-b.x)*180/Math.PI; for(const da of [0,-4,4,-10,10]) for(const p of [0.18,0.26,0.36,0.5,0.64,0.8]) for(const o of ['roll','fly']) for(const ab of (G.ability?[null].concat(ABS):[null])) cands.push([a0+da,p,Object.assign({},LAB.OPTS[o],ab!=null?{ab}:{})]); }
              let ok=0; for(const c of cands){ if(!re()) break; LAB.shot(c[0],c[1],c[2]); if(G.phase==='sink'||G.screen==='clear') ok++; } return {ok,n:cands.length}; }""", [st, [ci['a'], ci['p'], oo], ABS])
            if s2['ok'] >= 2: out.append(dict(o=o if ab is None else '%s+%s' % (o, ab), sig=sig, n=len(c1), a=ci['a'], p=ci['p'], ok2=s2['ok'], n2=s2['n']))
    b.close()
print(n, json.dumps(out, ensure_ascii=False))
r = json.load(open('res81/res_%02d.json' % n)); r['routes2'] = out; r['route_sigs'] = sorted(set(x['sig'] for x in out)); r['route_first'] = sorted(set(x['sig'][0] for x in out))
json.dump(r, open('res81/res_%02d.json' % n, 'w'), ensure_ascii=False)
