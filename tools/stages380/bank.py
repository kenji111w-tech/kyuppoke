# bank.py 番号 ... : 第3.77版の面で「かべではねてから敵をたおす」ホールインワンのかたまり
import sys, json
from lab import *
import ev, win as WIN
D = json.load(open('/home/claude/kyuppoke-src/stages377.json')); AL = {int(d['id'][1:]): d for d in D['stages'] + D['keep376']}
with sync_playwright() as pw:
    b, ctx, pg, errs = open_page(pw)
    for n in [int(x) for x in sys.argv[1:]]:
        d = AL[n]; st = dict(map=d['map'], **({'h': d['h']} if d.get('h') else {}))
        rows = pg.evaluate("([st])=>LAB.scan3(st,'roll',2,0.04)", [st]); hio = [r for r in rows if r[3] & 1]; bk = []
        for r in hio:
            c = pg.evaluate("([st,a,p])=>LAB.routeAb(st,a,p,'roll',null).chs", [st, r[0], r[1]])
            if (c.get('bank') or 0) > 0: bk.append(r[:2])
        print(n, d['name'], 'HIO', len(hio), 'bank', len(bk), 'now', d['route']['a'], d['route']['p'], d['ch'])
        for comp in ev.clusters(bk, 2, 0.04)[:4]:
            ci = ev.cinfo(comp, 2, 0.04); w = WIN.win(pg, st, ci['a'], ci['p'], 'roll'); print('   ', len(comp), ci['a'], ci['p'], w)
    b.close()
