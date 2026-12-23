# 100面ぜんぶの「一直線」の数えなおし（合格の線 a〜c と 最初の照準）。audit382.py [ページ] → audit382.json
import sys, json
import lab81
from lab81 import *
PAGE = sys.argv[1] if len(sys.argv) > 1 else 'kyuppoke/index.html'
with sync_playwright() as pw:
    b, ctx, pg, errs = open_page(pw, PAGE); out = []
    N = pg.evaluate("__game.STAGES.length")
    for i in range(N):
        r = pg.evaluate("""i=>{ const g=__game, s=g.STAGES[i], st={map:s.map,h:s.h}; const geo=GATE.geo(st), dr=GATE.direct(st), da=GATE.defAim(i), rt=g.HIO_ROUTES[s.id];
          return { n:i+1, id:s.id, name:s.name, rev:g.STAGE_REV.get(s.id), near:geo.near, col:geo.col, en:geo.n, direct:dr.map(x=>x.n), aim:da.a, aimHio:da.n, ra:rt?rt.a:null, snack:s.needAbil||null }; }""", i)
        r['dnear'] = None if r['ra'] is None else round(abs((r['ra'] - r['near'] + 180) % 360 - 180), 1)
        out.append(r); print(r['n'], r['id'], 'direct', sum(r['direct']), 'aimHio', r['aimHio'], 'dnear', r['dnear'], 'col', r['col'], flush=True)
    json.dump(out, open('/home/claude/s83/audit382.json', 'w'), ensure_ascii=False)
    A = [r['n'] for r in out if sum(r['direct'])]; D = [r['n'] for r in out if r['aimHio']]; B = [r['n'] for r in out if r['dnear'] is not None and r['dnear'] < 5]; C = [r['n'] for r in out if r['col'] < 1.0]
    print('a 敵まん中ねらいで HIO:', len(A), A); print('照準そのまま HIO:', len(D), D); print('b 最寄り差 5°未満:', len(B), B); print('c 一列度 1.0 未満:', len(C), C)
    anyl = sorted(set(A) | set(D)); print('一直線（a または 照準そのまま）:', len(anyl), anyl, '／ 4面から先:', len([n for n in anyl if n > 3]))
    b.close()
