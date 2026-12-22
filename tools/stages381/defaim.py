# 最初の照準（startStage のあとの defaultAimDir）のまま 強さだけ合わせて HIO になる面を数える（100面）
from lab81 import *
with sync_playwright() as pw:
    b, ctx, pg, errs = open_page(pw); out = []
    for i in range(100):
        r = pg.evaluate("i=>GATE.defAim(i)", i); r['n_stage'] = i + 1; out.append(r)
    json.dump(out, open('defaim.json', 'w'))
    print('HIO with default aim:', [(r['n_stage'], r['a'], r['n'], r['ps']) for r in out if r['n']])
    print('aims:', sorted(set(r['a'] for r in out)), errs[:2])
    b.close()
