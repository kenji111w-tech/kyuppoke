# opts.py 番号 a0 a1 打ち方,打ち方.. : 置いてある敵のまま、打ち方ごとに HIO を数える（1°×0.02）
import sys
from lab import *
import ev, stagesB, auto
n = int(sys.argv[1]); a0 = float(sys.argv[2]); a1 = float(sys.argv[3]); os_ = sys.argv[4].split(',')
with sync_playwright() as pw:
    b, ctx, pg, errs = open_page(pw); st = stagesB.ST[n]
    for o in os_:
        s = auto.summ(pg, st, o, None, 1, 0.02, a0, a1); print(n, o, auto.fmt(s), flush=True)
    b.close()
