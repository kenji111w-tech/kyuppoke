import sys
from lab81 import *
import st81
with sync_playwright() as pw:
    b, ctx, pg, errs = open_page(pw)
    for n in [int(x) for x in sys.argv[1:]]:
        st = st81.st(n)
        a = [pg.evaluate("([st,lv,seed])=>LAB.botAb(st,lv,seed,3,0.03)", [st, 1, 1000 + s]) for s in range(6)]
        c = [pg.evaluate("([st,lv,seed])=>LAB.bot(st,lv,seed,3,0.03)", [st, 1, 1000 + s]) for s in range(6)]
        print(n, 'bot', [x['strokes'] if x['clear'] else 'X' for x in a], 'おやつなし', [x['strokes'] if x['clear'] else 'X' for x in c], flush=True)
    b.close()
