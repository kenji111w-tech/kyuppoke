# grid.py 番号[@敵のマス|…] a0 a1 [打ち方] [ab] : 角度×強さの表（# HIO・数字＝1打目でたおした数・w 池/OB・x トゲ）
import sys
from lab import *
import stagesB, auto
f = sys.argv[1].split('@'); n = int(f[0]); st = stagesB.ST[n]
if len(f) > 1: st = auto.put(auto.strip(st, 'gjzpt'), f[1].split('|'))
a0 = float(sys.argv[2]); a1 = float(sys.argv[3]); o = sys.argv[4] if len(sys.argv) > 4 else 'roll'; ab = float(sys.argv[5]) if len(sys.argv) > 5 else None
da = float(sys.argv[6]) if len(sys.argv) > 6 else 1
with sync_playwright() as pw:
    b, ctx, pg, errs = open_page(pw)
    rows = pg.evaluate("([st,o,da,dp,ab,a0,a1])=>LAB.scan3(st,o,da,dp,ab,a0,a1)", [st, o, da, 0.02, ab, a0, a1])
    M = {(round(r[0] / da), round(r[1] * 100)): r for r in rows}
    print('     ' + ''.join(str(p // 10 % 10) if p % 10 == 0 else ' ' for p in range(10, 101, 2)))
    a = a0
    while a <= a1 + 1e-9:
        line = ''
        for p in range(10, 101, 2):
            r = M.get((round(a / da), p))
            line += '.' if not r else '#' if r[3] & 1 else 'w' if r[3] & 2 else 'x' if r[3] & 4 else str(len(r[2]))
        print('%5.1f %s' % (a, line)); a += da
    print('HIO', sum(1 for r in rows if r[3] & 1), 'of', len(rows))
    b.close()
