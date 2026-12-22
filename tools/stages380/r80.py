# 細かい表（1°×0.02）で 1打目のかたまり → 2打目の候補を数える。r80.py 面 a0 a1 [最小のマス数]
import sys, json
from lab import *
import finals, ev
n = int(sys.argv[1]); a0 = float(sys.argv[2]); a1 = float(sys.argv[3]); MINC = int(sys.argv[4]) if len(sys.argv) > 4 else 6
with sync_playwright() as pw:
    b, ctx, pg, errs = open_page(pw)
    st = finals.get(n)['st']; out = []
    for o in ('roll', 'fly'):
        rows = pg.evaluate("([st,o,a0,a1])=>LAB.scan2(st,o,a0,a1,1,0.1,1.0,0.02,0)", [st, o, a0, a1]); first = {}
        for r in rows:
            if not (r[3] & 7): first.setdefault(r[2], []).append(r[:2])
        for sig, rs in sorted(first.items(), key=lambda kv: -len(kv[1]))[:16]:
            c1 = ev.clusters(rs, 1, 0.02)[0]
            if len(c1) < MINC: continue
            ci = ev.cinfo(c1, 1, 0.02); s2 = pg.evaluate("([st,f])=>LAB.second(st,f,0)", [st, [ci['a'], ci['p'], o]])
            print(o, sig, len(rs), len(c1), ci['a'], ci['p'], s2['ok'], s2['n'], flush=True)
            if s2['ok'] >= 2: out.append(dict(o=o, sig=sig, n=len(c1), a=ci['a'], p=ci['p'], ok2=s2['ok'], n2=s2['n'], grid='1x0.02'))
    b.close()
print(json.dumps(out, ensure_ascii=False))
