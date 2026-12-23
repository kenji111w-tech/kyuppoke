# 第3.81版：打ちを先に決めて線の上に敵を置く（auto.py と同じ）＋ 一直線の合格の線（a 直打ち HIO 0・b 最寄り敵との角度差 5°以上・c 一列度 1.0 以上）
# auto81.py 番号[:打ち方[:k[:ab[:keep[:cupmax[:av[:cb]]]]]]] ...   --m=4
import sys, json, time, math, re
from lab81 import *
import auto, ev, st81
ENC = 'rctkfgjzp'
def geo(st, cells, ang):
    P = None; ens = []
    for j, r in enumerate(st['map']):
        for i, c in enumerate(r):
            if c == 'P': P = (i + .5, j + .5)
            elif c in ENC: ens.append((i + .5, j + .5))
    for c in cells: i, j = map(int, c.split(',')); ens.append((i + .5, j + .5))
    near = min(ens, key=lambda e: math.hypot(e[0] - P[0], e[1] - P[1])); na = math.degrees(math.atan2(near[1] - P[1], near[0] - P[0])) % 360
    col = 9
    for x, y in ens:
        d = math.hypot(x - P[0], y - P[1]); dx, dy = (x - P[0]) / d, (y - P[1]) / d
        col = min(col, max(abs((u - P[0]) * dy - (v - P[1]) * dx) for u, v in ens))
    dn = abs((ang - na + 180) % 360 - 180)
    return round(dn, 1), round(col, 2)
def entr(pg, st, rows, top=6):
    # 2打の道の「1打目で最初にたおす敵」の種類（ころがしだけ・3°×0.05 の表から）
    first = {}
    for r in rows:
        if r[2] and not (r[3] & 7): first.setdefault(r[2], []).append(r[:2])
    out = []
    for sig, rs in sorted(first.items(), key=lambda kv: -len(kv[1]))[:top]:
        c1 = ev.clusters(rs, 3, 0.05)[0]
        if len(c1) < 4: continue
        ci = ev.cinfo(c1, 3, 0.05); s2 = pg.evaluate("([st,f])=>LAB.second(st,f,0)", [st, [ci['a'], ci['p'], 'roll']])
        if s2['ok'] >= 2: out.append(sig)
    return out
def gates(pg, st, a):
    g = pg.evaluate("st=>GATE.geo(st)", st); d = pg.evaluate("st=>GATE.direct(st)", st)
    dn = abs((a - g['near'] + 180) % 360 - 180)
    return dict(direct=[x['n'] for x in d], dnear=round(dn, 1), col=g['col'], ok=(sum(x['n'] for x in d) == 0 and dn >= 5 and g['col'] >= 1.0))
if __name__ == '__main__':
    M = 4; da = 3; dp = 0.05; PLAIN = '--plain' in sys.argv; NEED = None; MAXK = 99; MINC = 3; REQ = None; TRIES = 40; REQN = 1
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    for a in sys.argv[1:]:
        if a.startswith('--m='): M = int(a[4:])
        if a.startswith('--need='): NEED = a[7:]
        if a == '--bent': NEED = r'\S'
        if a.startswith('--maxk='): MAXK = int(a[7:])
        if a.startswith('--min='): MINC = int(a[6:])
        if a.startswith('--req='): REQ = [int(v) for v in a[6:].replace('-', ',').split(',')]
        if a.startswith('--tries='): TRIES = int(a[8:])
        if a.startswith('--reqn='): REQN = int(a[7:])
    with sync_playwright() as pw:
        b, ctx, pg, errs = open_page(pw)
        for arg in args:
            f = arg.split(':'); n = int(f[0]); o = f[1] if len(f) > 1 and f[1] else 'roll'; k = int(f[2]) if len(f) > 2 and f[2] else 2; ab = float(f[3]) if len(f) > 3 and f[3] else None; keep = f[4] if len(f) > 4 else ''; cupmax = int(f[5]) if len(f) > 5 and f[5] else 99
            av = [[int(v) for v in bx.replace('-', ',').split(',')] for bx in f[6].split('+')] if len(f) > 6 and f[6] else None; cb = [int(v) for v in f[7].replace('-', ',').split(',')] if len(f) > 7 and f[7] else None
            base = auto.strip(st81.ST[n], keep); base = dict(map=base['map'], **({'h': base['h']} if base.get('h') else {})); t = time.time()
            r = pg.evaluate("([st,o,da,dp,k,ab])=>LAB.placeN(st,o,da,dp,6000,k,ab)", [base, o, da, dp, k, ab]); n0 = len(r)
            r = [x for x in r if int(x[0].split('|')[-1].split(',')[1]) <= cupmax]
            if av: r = [x for x in r if not any(bx[0] <= int(c.split(',')[0]) <= bx[1] and bx[2] <= int(c.split(',')[1]) <= bx[3] for c in (x[0].split('|')[:-1] if '--avpre' in sys.argv else x[0].split('|')) for bx in av)]
            if cb: r = [x for x in r if cb[0] <= int(x[0].split('|')[-1].split(',')[0]) <= cb[1] and cb[2] <= int(x[0].split('|')[-1].split(',')[1]) <= cb[3]]
            if REQ: r = [x for x in r if sum(REQ[0] <= int(c.split(',')[0]) <= REQ[1] and REQ[2] <= int(c.split(',')[1]) <= REQ[3] for c in x[0].split('|')[:-1]) >= REQN]
            r2 = []
            for x in r:
                dn, col = geo(base, x[0].split('|'), x[3][0])
                if NEED and sum(c for tg, c in x[2].items() if re.search(NEED, tg)) < 0.7 * sum(x[2].values()): continue
                if MAXK < 99 and sum(c for tg, c in x[2].items() if max([int(v) for v in re.findall(r' k(\d+)', tg)] or [0]) <= MAXK) < 0.7 * sum(x[2].values()): continue
                if dn >= 6 and col >= 1.0: r2.append(x)
            def low(u): return sum(c for a, c in u.items() if not re.search(r' k([2-9]|1[0-9])', a))
            def gim(u): return sum(c for a, c in u.items() if a[:1].isalpha())
            r2.sort(key=lambda x: -(x[1] if PLAIN else gim(x[2]) * 3 + low(x[2]) * 2 + x[1]))
            print('== %d %s [%s k=%d ab=%s] 候補 %d → 形の線を通る %d (%.0fs)' % (n, st81.ST[n]['name'], o, k, ab, n0, len(r2), time.time() - t), flush=True)
            picked = []; tried = 0
            for key, cnt, u, s in r2:
                cs = key.split('|')
                if any(len(set(cs) & set(p[0])) >= len(cs) - 1 and cs[-1] == p[0][-1] for p in picked): continue
                if cnt < MINC: continue
                if tried >= TRIES: break
                st = auto.put(base, cs); tried += 1
                d = pg.evaluate("st=>GATE.direct(st)", st)
                if sum(x['n'] for x in d): continue
                picked.append((cs, cnt, u, s))
                uu = ' '.join('%s:%d' % (a or '-', c) for a, c in sorted(u.items(), key=lambda kv: -kv[1])[:3])
                sm = auto.summ(pg, st, o, ab); bb = sm['best']
                g = gates(pg, st, bb['a']) if bb else None
                en = entr(pg, st, sm['rows']) if ab is None and o == 'roll' else []
                line = '  %-22s n=%-3d %-24s 例%s | %s | 門 %s | 2打の道 %s 入口 %d' % ('|'.join(cs), cnt, uu, s, auto.fmt(sm), g and ('OK' if g['ok'] else 'NG') + ' dnear %s col %s' % (g['dnear'], g['col']), en, len(set(x[0] for x in en)))
                if o != 'roll' or ab is not None: line += ' || roll: ' + auto.fmt(auto.summ(pg, st, 'roll'))
                print(line, flush=True)
                if len(picked) >= M: break
            print('   (直打ちを試した %d)' % tried, flush=True)
        if errs: print('ERR', errs[:3])
        b.close()
