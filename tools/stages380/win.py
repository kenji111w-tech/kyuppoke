# win.py 番号 a p 打ち方 [ab] : その打ちのまわりの窓（角度・強さ・おやつの時刻）
import sys
from lab import *
import stagesB
def win(pg, st, a, p, o, ab=None):
    f = lambda a2, p2, t2=ab: pg.evaluate("([st,a,p,o,ab])=>{ LAB.load(st); const oo=Object.assign({}, typeof o==='string'?LAB.OPTS[o]:o); if(ab!=null) oo.ab=ab; LAB.shot(a,p,oo); const G=__game.G; return G.phase==='sink'&&G.strokes===1&&(ab==null||!!G.abilityUsed); }", [st, a2, round(p2, 2), o, t2])
    if not f(a, p): return None
    lo = a
    while a - lo < 25 and f(lo - 1, p): lo -= 1
    hi = a
    while hi - a < 25 and f(hi + 1, p): hi += 1
    pl = p
    while pl > 0.11 and f(a, pl - 0.01): pl = round(pl - 0.01, 2)
    ph = p
    while ph < 0.995 and f(a, ph + 0.01): ph = round(ph + 0.01, 2)
    r = dict(awin=[lo, hi], pwin=[pl, ph])
    if ab is not None:
        tl = ab
        while tl > 0.03 and f(a, p, round(tl - 0.02, 2)): tl = round(tl - 0.02, 2)
        th = ab
        while th < 3 and f(a, p, round(th + 0.02, 2)): th = round(th + 0.02, 2)
        r['twin'] = [tl, th]
    return r
if __name__ == '__main__':
    with sync_playwright() as pw:
        b, ctx, pg, errs = open_page(pw)
        for arg in sys.argv[1:]:
            f = arg.split(':'); n = int(f[0]); a = float(f[1]); p = float(f[2]); o = f[3] if len(f) > 3 else 'roll'; ab = float(f[4]) if len(f) > 4 else None
            print(arg, win(pg, stagesB.ST[n], a, p, o, ab))
        b.close()
