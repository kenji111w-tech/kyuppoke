# try.py 番号 [打ち方] [ab,ab,...] [a0 a1]   置いてある敵のまま確かめる
import sys, time
from lab import *
import ev, stagesB, auto
n = int(sys.argv[1]); o = sys.argv[2] if len(sys.argv) > 2 else 'roll'; abs_ = [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 and sys.argv[3] != '-' else [None]
a0 = float(sys.argv[4]) if len(sys.argv) > 4 else None; a1 = float(sys.argv[5]) if len(sys.argv) > 5 else None
with sync_playwright() as pw:
    b, ctx, pg, errs = open_page(pw); st = stagesB.ST[n]
    print('==', n, st['name'], ev.enemies(st))
    for ab in abs_:
        t = time.time(); s = auto.summ(pg, st, o, ab, a0=a0, a1=a1); print(' [%s ab=%s] %s (%.0fs)' % (o, ab, auto.fmt(s), time.time() - t), flush=True)
    if abs_ != [None] or o != 'roll':
        s = auto.summ(pg, st, 'roll', None, a0=a0, a1=a1); print(' [roll] ' + auto.fmt(s), flush=True)
    b.close()
