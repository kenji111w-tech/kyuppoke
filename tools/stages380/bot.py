# bot.py 番号@敵 ... : bot 6回の打数
import sys
from lab import *
import stagesB, auto
with sync_playwright() as pw:
    b, ctx, pg, errs = open_page(pw)
    for arg in sys.argv[1:]:
        f = arg.split('@'); n = int(f[0]); st = stagesB.ST[n]
        if len(f) > 1: st = auto.put(auto.strip(st, 'gjzpt'), f[1].split('|'))
        st = dict(map=st['map'], **({'h': st['h']} if st.get('h') else {}))
        bots = [pg.evaluate("([st,lv,seed])=>LAB.botAb(st,lv,seed,3,0.03)", [st, 1, 1000 + s]) for s in range(6)]
        print(arg, [x['strokes'] if x['clear'] else 'X%d' % x['strokes'] for x in bots], flush=True)
    b.close()
