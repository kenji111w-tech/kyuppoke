import sys
from lab81 import *
import auto, st81, auto81
n=int(sys.argv[1]); ab=float(sys.argv[2]) if len(sys.argv)>2 and sys.argv[2]!='-' else None; keep=sys.argv[3] if len(sys.argv)>3 else ''; k=int(sys.argv[4]) if len(sys.argv)>4 else 2
with sync_playwright() as pw:
    b, ctx, pg, errs = open_page(pw)
    base = auto.strip(st81.ST[n], keep); base = dict(map=base['map'], **({'h': base['h']} if base.get('h') else {}))
    r = pg.evaluate("([st,o,da,dp,k,ab])=>LAB.placeN(st,o,da,dp,6000,k,ab)", [base, 'roll', 3, 0.05, k, ab])
    for x in r[:25]: print(x[0], x[1], x[2], x[3], auto81.geo(base, x[0].split('|'), x[3][0]))
    b.close()
