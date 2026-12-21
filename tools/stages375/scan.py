import sys, json, time
from lab import *
import importlib, stages20
def region(hits, da, dp):
    # 最大のつながった領域（角度は360で回る）
    S = set((round(a / da), round((p - 0.1) / dp)) for a, p in hits); NA = round(360 / da)
    best = []; seen = set()
    for s in S:
        if s in seen: continue
        st = [s]; seen.add(s); comp = []
        while st:
            a, p = st.pop(); comp.append((a, p))
            for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = ((a + d[0]) % NA, p + d[1])
                if n in S and n not in seen: seen.add(n); st.append(n)
        if len(comp) > len(best): best = comp
    return best
def center(comp, da, dp):
    # 領域のまん中にいちばん近い（まわりに余裕のある）点
    C = set(comp)
    def margin(c):
        m = 0
        while all(((c[0] + x), c[1] + y) in C for x in range(-m - 1, m + 2) for y in range(-m - 1, m + 2)): m += 1
        return m
    best = max(comp, key=lambda c: (margin(c), -abs(c[1] * dp + 0.1 - 0.5)))
    As = [a for a, p in comp if p == best[1]]; Ps = [p for a, p in comp if a == best[0]]
    return round(best[0] * da, 2), round(best[1] * dp + 0.1, 2), margin(best), (min(As) * da, max(As) * da), (round(min(Ps) * dp + 0.1, 2), round(max(Ps) * dp + 0.1, 2))
def run(pg, st, o, da=2, dp=0.04, a0=0, a1=359.99, p0=0.1, p1=1.0, w=0):
    hits = pg.evaluate("([st,o,a0,a1,da,p0,p1,dp,w])=>LAB.scan(st,o,a0,a1,da,p0,p1,dp,w)", [st, o, a0, a1, da, p0, p1, dp, w])
    tot = (int((a1 - a0) / da) + 1) * (int(round((p1 - p0) / dp)) + 1)
    comp = region(hits, da, dp)
    return hits, tot, comp
if __name__ == '__main__':
    ids = [int(x) for x in sys.argv[1].split(',')]
    da = float(sys.argv[2]) if len(sys.argv) > 2 else 2; dp = float(sys.argv[3]) if len(sys.argv) > 3 else 0.04
    with sync_playwright() as pw:
        b, ctx, pg, errs = open_page(pw)
        for n in ids:
            st = stages20.STAGES[n - 1]
            for o in st.get('opts', ['roll']):
                t = time.time()
                hits, tot, comp = run(pg, st, o, da, dp, w=st.get('wait', 0))
                c = center(comp, da, dp) if comp else None
                json.dump(hits, open('hits_%02d_%s.json' % (n, o), 'w'))
                print('S%02d %-5s hio %4d/%d = %.2f%%  region %d  center %s  (%.0fs)' % (n, o, len(hits), tot, 100 * len(hits) / tot, len(comp), c, time.time() - t), flush=True)
        if errs: print('ERR', errs[:3])
        b.close()
