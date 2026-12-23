# near.py 面[:地図番号] a p [置き方|-] [da=8] : ルートの近くの HIO の表（1°×0.02）と 直打ちの向き・数。置き方があれば r をぜんぶ置きなおす
import sys, math
from lab81 import *
import st81, auto
f = sys.argv[1].split(':'); n = int(f[-1]); a0 = int(sys.argv[2]); p0 = float(sys.argv[3]); cs = sys.argv[4] if len(sys.argv) > 4 else '-'; DA = int(sys.argv[5]) if len(sys.argv) > 5 else 8
st = st81.ST[n] if cs == '-' else auto.put(auto.strip(st81.ST[n], 'gjzp'), cs.split('|')); st = dict(map=st['map'], **({'h': st['h']} if st.get('h') else {}))
with sync_playwright() as pw:
    b, ctx, pg, errs = open_page(pw)
    r = pg.evaluate("""([st,a0,p0,DA])=>{ const out=[]; for(let a=a0-DA;a<=a0+DA;a++){ let s=''; for(let p=p0-0.2;p<=Math.min(1,p0+0.2)+1e-9;p+=0.02){ LAB.load(st); const q=LAB.sshot(a,Math.round(p*100)/100,'roll'); s+= (q.hio&&__game.G.strokes===1)?'#':String(Math.min(9,q.sig.length)); } out.push(a+' '+s); } return [out, GATE.direct(st), GATE.geo(st)]; }""", [st, a0, p0, DA])
    print('\n'.join(r[0])); print('direct', [(x['a'], x['n']) for x in r[1]], r[2]); b.close()
