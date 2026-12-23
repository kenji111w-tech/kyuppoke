# nsx.py 地図番号 置き方 ... : おやつの面の案の d（おやつなしの HIO。カーブ左右から先に）
import sys
from lab81 import *
import st81, auto
n = int(sys.argv[1])
with sync_playwright() as pw:
    b, ctx, pg, errs = open_page(pw)
    for cs in sys.argv[2:]:
        st = auto.put(auto.strip(st81.ST[n], 'gjzp'), cs.split('|')); st = dict(map=st['map'], **({'h': st['h']} if st.get('h') else {}))
        ns = pg.evaluate("st=>GATE.noSnack(st,[['cl',3,0.05],['cr',3,0.05],['roll',2,0.04],['fly',2,0.04],['top',3,0.05],['back',3,0.05]])", st)
        print(n, cs, {k: v['n'] for k, v in ns.items()}, {k: v['ex'] for k, v in ns.items() if v['n']}, flush=True)
    b.close()
