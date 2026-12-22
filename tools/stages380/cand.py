# cand.py 番号[:打ち方] 置き方 ... : その置き方の HIO の窓（3°×0.05 → 1°×0.01）と bot 6回
import sys
from lab import *
import stagesB, auto
f = sys.argv[1].split(':'); n = int(f[0]); o = f[1] if len(f) > 1 else 'roll'
with sync_playwright() as pw:
    b, ctx, pg, errs = open_page(pw)
    for cs in sys.argv[2:]:
        st = auto.put(auto.strip(stagesB.ST[n], 'gjzpt'), cs.split('|')); st = dict(map=st['map'], **({'h': st['h']} if st.get('h') else {}))
        sm = auto.summ(pg, st, o)
        bots = [pg.evaluate("([st,lv,seed])=>LAB.botAb(st,lv,seed,3,0.03)", [st, 1, 1000 + s]) for s in range(6)]
        print(cs, auto.fmt(sm), 'bot', [x['strokes'] if x['clear'] else 'X%d' % x['strokes'] for x in bots], flush=True)
    b.close()
