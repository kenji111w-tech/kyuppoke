# pairs.py 地図の番号 'cells' 'cells' ... : 手で置いた敵で確かめる
import sys
from lab import *
import stagesB, auto, ev
with sync_playwright() as pw:
    b, ctx, pg, errs = open_page(pw); base = auto.strip(stagesB.ST[int(sys.argv[1])])
    for cs in sys.argv[2:]:
        st = auto.put(base, cs.split('|')); print(cs, auto.fmt(auto.summ(pg, st)), flush=True)
    b.close()
