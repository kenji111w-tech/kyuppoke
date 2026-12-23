# ns.py 面 ... : おやつの面の d（おやつなしの HIO。ころがし・フライ 2°×0.04、カーブ左右・トップ・バック 3°×0.05）
import sys, json
from lab81 import *
import st81
with sync_playwright() as pw:
    for n in [int(x) for x in sys.argv[1:]]:
        b, ctx, pg, errs = open_page(pw); st = st81.st(n)
        ns = pg.evaluate("st=>GATE.noSnack(st,[['roll',2,0.04],['fly',2,0.04],['cl',3,0.05],['cr',3,0.05],['top',3,0.05],['back',3,0.05]])", st)
        print(n, st81._CUR[str(n)]['name'], {k: v['n'] for k, v in ns.items()}, {k: v['ex'] for k, v in ns.items() if v['n']}, flush=True)
        b.close()
