import sys, json, time
from lab import *
import stages40
def strip(st):
    s = dict(st); s['map'] = [''.join('.' if c in 'rgjz' else c for c in r) for r in st['map']]; return s
if __name__ == '__main__':
    da = 3; dp = 0.05
    with sync_playwright() as pw:
        b, ctx, pg, errs = open_page(pw)
        for arg in sys.argv[1:]:
            n, *os_ = arg.split(':'); n = int(n); st = strip(stages40.ST[n])
            for o in (os_ or ['roll']):
                t = time.time(); r = pg.evaluate("([st,o,da,dp])=>LAB.place(st,o,da,dp,400)", [st, o, da, dp])
                print('== %d [%s] (%.0fs) 候補 %d' % (n, o, time.time() - t, len(r)), flush=True)
                seen = 0
                for k, cnt, u, s in r:
                    uu = ' '.join('%s:%d' % (a or '-', c) for a, c in sorted(u.items(), key=lambda kv: -kv[1])[:3])
                    if seen < 14 or any(x in uu for x in ('lawn', 'conv', 'air', 'warp', 'dash', 'tramp', ' b')) and seen < 40: print('   %-22s n=%-3d %s  例 %s' % (k, cnt, uu, s)); seen += 1
        if errs: print('ERR', errs[:3])
        b.close()
