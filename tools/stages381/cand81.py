# cand81.py 番号 置き方 ... : その置き方の HIO の窓・合格の線・2打の入口・bot 6回（置き方が '-' なら地図のまま）
import sys
from lab81 import *
import st81, auto, auto81
n = int(sys.argv[1])
with sync_playwright() as pw:
    b, ctx, pg, errs = open_page(pw)
    for cs in sys.argv[2:]:
        st = st81.ST[n] if cs == '-' else auto.put(auto.strip(st81.ST[n], 'gjzp'), cs.split('|')); st = dict(map=st['map'], **({'h': st['h']} if st.get('h') else {}))
        sm = auto.summ(pg, st, 'roll'); bb = sm['best']; g = auto81.gates(pg, st, bb['a']) if bb else None; en = auto81.entr(pg, st, sm['rows'])
        print(cs, auto.fmt(sm), '| 門', g, '| 2打の道', en, '入口', len(set(x[0] for x in en)), flush=True)
        if bb and g and g['ok'] and len(set(x[0] for x in en)) >= 2:
            bots = [pg.evaluate("([st,lv,seed])=>LAB.botAb(st,lv,seed,3,0.03)", [st, 1, 1000 + s]) for s in range(6)]
            print('   bot', [x['strokes'] if x['clear'] else 'X%d' % x['strokes'] for x in bots], flush=True)
    b.close()
