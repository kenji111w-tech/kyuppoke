# 打ちを先に決めて線の上に敵を置く → 置いた面をすぐ確かめる（HIO のかたまり・1打目の倒し方）
import sys, json, time
from lab import *
import ev, stagesB
def put(st, cells, ch='r'):
    mp = [list(r) for r in st['map']]
    for c in cells:
        i, j = map(int, c.split(',')); assert mp[j][i] == '.', (c, mp[j][i]); mp[j][i] = ch
    s = dict(st); s['map'] = [''.join(r) for r in mp]; return s
def strip(st, keep=''):
    s = dict(st); s['map'] = [''.join('.' if (c in 'rgjz' and c not in keep) else c for c in r) for r in st['map']]; return s
def summ(pg, st, o='roll', ab=None, da=3, dp=0.05, a0=None, a1=None):
    rows = pg.evaluate("([st,o,da,dp,ab,a0,a1])=>LAB.scan3(st,o,da,dp,ab,a0,a1)", [st, o, da, dp, ab, a0, a1])
    hio = [r for r in rows if r[3] & 1]; best = None; ncl = 0
    bysig = {}
    for r in hio: bysig.setdefault(r[2], []).append(r[:2])
    for sig, rs in bysig.items():
        for comp in ev.clusters(rs, da, dp):
            if len(comp) >= 2: ncl += 1
            ci = ev.cinfo(comp, da, dp); ci['sig'] = sig
            if not best or (ci['m'], ci['n']) > (best['m'], best['n']): best = ci
    first = {}
    for r in rows:
        if not (r[3] & 7): first[r[2]] = first.get(r[2], 0) + 1
    if best:   # 細かい窓（1°・0.01）
        f = lambda a2, p2: pg.evaluate("([st,a,p,o,ab])=>{ LAB.load(st); const oo=Object.assign({}, typeof o==='string'?LAB.OPTS[o]:o); if(ab!=null) oo.ab=ab; LAB.shot(a,p,oo); const G=__game.G; return G.phase==='sink'&&G.strokes===1; }", [st, a2, round(p2, 2), o, ab])
        a, p = best['a'], best['p']; lo = a
        while a - lo < 20 and f(lo - 1, p): lo -= 1
        hi = a
        while hi - a < 20 and f(hi + 1, p): hi += 1
        a = (lo + hi) // 2 if f((lo + hi) // 2, p) else a
        pl = p
        while pl > 0.11 and f(a, pl - 0.01): pl = round(pl - 0.01, 2)
        ph = p
        while ph < 0.995 and f(a, ph + 0.01): ph = round(ph + 0.01, 2)
        best.update(a=a, awin=(lo, hi), pwin=(pl, ph), win='%d°×%.2f' % (hi - lo + 1, ph - pl + 0.01))
    return dict(hio=len(hio), ncl=ncl, best=best, first=sorted(first.items(), key=lambda kv: -kv[1])[:6], rows=rows)
def fmt(s):
    b = s['best']
    return 'HIO %3d かたまり%d 最大[n=%s 窓 %s a=%s p=%s a%s p%s sig %s] 1打目 %s' % (s['hio'], s['ncl'], b and b['n'], b and b.get('win'), b and b['a'], b and b['p'], b and b.get('awin'), b and b.get('pwin'), b and b['sig'], ' '.join('%s:%d' % kv for kv in s['first']))
if __name__ == '__main__':
    # auto.py 番号[:打ち方[:k[:ab[:keep]]]] ...    --m=6 上位いくつ確かめるか
    M = 6; da = 3; dp = 0.05
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    for a in sys.argv[1:]:
        if a.startswith('--m='): M = int(a[4:])
    with sync_playwright() as pw:
        b, ctx, pg, errs = open_page(pw)
        for arg in args:
            f = arg.split(':'); n = int(f[0]); o = f[1] if len(f) > 1 and f[1] else 'roll'; k = int(f[2]) if len(f) > 2 and f[2] else 2; ab = float(f[3]) if len(f) > 3 and f[3] else None; keep = f[4] if len(f) > 4 else ''; cupmax = int(f[5]) if len(f) > 5 and f[5] else 99; av = [[int(v) for v in bx.replace('-', ',').split(',')] for bx in f[6].split('+')] if len(f) > 6 and f[6] else None; cb = [int(v) for v in f[7].replace('-', ',').split(',')] if len(f) > 7 and f[7] else None
            base = strip(stagesB.ST[n], keep); t = time.time()
            r = pg.evaluate("([st,o,da,dp,k,ab])=>LAB.placeN(st,o,da,dp,4000,k,ab)", [base, o, da, dp, k, ab])
            print('== %d %s [%s k=%d ab=%s] 候補 %d (%.0fs)' % (n, stagesB.ST[n]['name'], o, k, ab, len(r), time.time() - t), flush=True)
            # 似た置き方（2つ以上同じマス）は とばして 上位 M 個
            picked = []
            import re as _re
            def low(u): return sum(c for a, c in u.items() if not _re.search(r' k([2-9]|1[0-9])', a))
            r = [x for x in r if int(x[0].split('|')[-1].split(',')[1]) <= cupmax]
            if av: r = [x for x in r if not any(b[0] <= int(c.split(',')[0]) <= b[1] and b[2] <= int(c.split(',')[1]) <= b[3] for c in x[0].split('|') for b in av)]
            if cb: r = [x for x in r if cb[0] <= int(x[0].split('|')[-1].split(',')[0]) <= cb[1] and cb[2] <= int(x[0].split('|')[-1].split(',')[1]) <= cb[3]]
            def gim(u): return sum(c for a, c in u.items() if a[:1].isalpha())
            r.sort(key=lambda x: -(gim(x[2]) * 3 + low(x[2]) * 2 + x[1]))
            for key, cnt, u, s in r:
                cs = key.split('|')
                if any(len(set(cs) & set(p[0])) >= len(cs) - 1 and cs[-1] == p[0][-1] for p in picked): continue
                picked.append((cs, cnt, u, s))
                if len(picked) >= M: break
            K1 = k
            for cs, cnt, u, s in picked:
                st = put(base, cs); uu = ' '.join('%s:%d' % (a or '-', c) for a, c in sorted(u.items(), key=lambda kv: -kv[1])[:3])
                sm = summ(pg, st, o, ab)
                line = '  %-26s n=%-3d %-28s 例%s | %s' % ('|'.join(cs), cnt, uu, s, fmt(sm))
                if o != 'roll' or ab is not None: line += ' || roll: ' + fmt(summ(pg, st, 'roll'))
                print(line, flush=True)
        if errs: print('ERR', errs[:3])
        b.close()
