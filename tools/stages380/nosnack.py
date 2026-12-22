# おやつを使わない bot（LAB.bot）で 6回
import sys
from lab import *
import stagesB, auto
with sync_playwright() as pw:
    b, ctx, pg, errs = open_page(pw)
    for n in [int(x) for x in sys.argv[1:]]:
        st = stagesB.ST[n]; st = dict(map=st['map'], **({'h': st['h']} if st.get('h') else {}))
        bots = [pg.evaluate("([st,lv,seed])=>LAB.bot(st,lv,seed,3,0.03)", [st, 1, 1000 + s]) for s in range(6)]
        print(n, [x['strokes'] if x['clear'] else 'X%d' % x['strokes'] for x in bots], flush=True)
    b.close()
