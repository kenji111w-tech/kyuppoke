import sys, json, time, importlib
from lab import *
import scan as SC
import stages40
def clusters(rows, da, dp):
    # rows: [a,p] → つながった領域のリスト（大きい順）
    S = set((round(a / da), round((p - 0.1) / dp)) for a, p in rows); NA = round(360 / da); seen = set(); out = []
    for s in S:
        if s in seen: continue
        st = [s]; seen.add(s); comp = []
        while st:
            a, p = st.pop(); comp.append((a, p))
            for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = ((a + d[0]) % NA, p + d[1])
                if n in S and n not in seen: seen.add(n); st.append(n)
        out.append(comp)
    return sorted(out, key=len, reverse=True)
def cinfo(comp, da, dp):
    c = SC.center(comp, da, dp); return dict(n=len(comp), a=c[0], p=c[1], m=c[2], ar=c[3], pr=c[4])
def path_cells(pg, st, a, p, o, ab=None):
    r = pg.evaluate("([st,a,p,o,ab])=>LAB.routeAb(st,a,p,o,ab)", [st, a, p, o, ab]); cells = []
    for x, y, z in r['pts']:
        c = (int(x), int(y))
        if not cells or cells[-1] != c: cells.append(c)
    return r, ' '.join('%d,%d' % c for c in cells)
def quick(pg, n, da=2, dp=0.04, opts=None, show=3):
    st = stages40.ST[n]; res = {}
    print('== %d %s  (%dx%d) 敵:%s' % (n, st['name'], len(st['map'][0]), len(st['map']), enemies(st)), flush=True)
    for o in (opts or st.get('opts', ['roll', 'fly'])):
        t = time.time(); rows = pg.evaluate("([st,o,da,dp,w])=>LAB.scan2(st,o,0,359.99,da,0.1,1.0,dp,w)", [st, o, da, dp, st.get('wait', 0)])
        tot = round(360 / da) * (round(0.9 / dp) + 1)
        hio = [r for r in rows if r[3] & 1]; bysig = {}
        for r in hio: bysig.setdefault(r[2], []).append(r[:2])
        print('  [%s] HIO %d/%d = %.2f%%  (%.0fs)' % (o, len(hio), tot, 100 * len(hio) / tot, time.time() - t))
        for sig, rs in sorted(bysig.items(), key=lambda kv: -len(kv[1])):
            for comp in clusters(rs, da, dp)[:show]:
                if len(comp) < 2: continue
                ci = cinfo(comp, da, dp); r, cells = path_cells(pg, st, ci['a'], ci['p'], o)
                print('     HIO sig %-4s n=%-3d a=%s p=%s m=%d a%s p%s  %s' % (sig, ci['n'], ci['a'], ci['p'], ci['m'], ci['ar'], ci['pr'], cells if show else ''))
        first = {}
        for r in rows:
            if not (r[3] & 1): first.setdefault((r[2], bool(r[3] & 6)), []).append(r[:2])
        line = []
        for (sig, bad), rs in sorted(first.items(), key=lambda kv: -len(kv[1]))[:8]:
            cl = clusters(rs, da, dp); ci = cinfo(cl[0], da, dp)
            line.append('%s%s:%d(max%d a%s p%s)' % (sig, '!' if bad else '', len(rs), ci['n'], ci['a'], ci['p']))
        print('     1打目 ' + '  '.join(line))
        res[o] = rows
    return res
def enemies(st):
    out = []
    for j, r in enumerate(st['map']):
        for i, ch in enumerate(r):
            if ch in 'rctkfgjzp': out.append('%d:%s(%d,%d)' % (len(out), ch, i, j))
            if ch == 'P': out.append('P(%d,%d)' % (i, j))
    return ' '.join(out)
if __name__ == '__main__':
    ids = [int(x) for x in sys.argv[1].split(',')]
    da = float(sys.argv[2]) if len(sys.argv) > 2 else 2; dp = float(sys.argv[3]) if len(sys.argv) > 3 else 0.04
    with sync_playwright() as pw:
        b, ctx, pg, errs = open_page(pw)
        for n in ids: quick(pg, n, da, dp)
        if errs: print('ERR', errs[:3])
        b.close()
