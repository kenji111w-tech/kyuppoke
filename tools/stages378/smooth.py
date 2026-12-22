# 1〜40面：入っているルートのまわりの窓（角度・強さ）
import json
from lab import *
import win as WIN
with sync_playwright() as pw:
    b, ctx, pg, errs = open_page(pw)
    sts = pg.evaluate("()=>__game.STAGES.slice(0,40).map(s=>({id:s.id,name:s.name,map:s.map,h:s.h,rt:__game.HIO_ROUTES[s.id],hio:s.hio}))")
    out = []
    for i, s in enumerate(sts):
        rt = s['rt']; c = rt['c']; o = dict(fly=bool(c[0]), curve=c[1], spin=c[2]); 
        if c[0] and c[2]: o['spinPow'] = c[3]
        if c[1]: o['curvePow'] = c[4]
        ab = c[5] if len(c) > 5 else None
        st = dict(map=s['map']); 
        if s.get('h'): st['h'] = s['h']
        w = WIN.win(pg, st, rt['a'], rt['p'], o, ab)
        r = dict(n=i + 1, name=s['name'], a=rt['a'], p=rt['p'], c=c, hio=s['hio'], win=w); out.append(r)
        print('%2d %-14s a=%s p=%s c=%s rate(lo,hi)=%s 窓 %s' % (i + 1, s['name'], rt['a'], rt['p'], c[:3] + c[5:], s['hio'], w and ('%d°×%.2f' % (w['awin'][1] - w['awin'][0] + 1, w['pwin'][1] - w['pwin'][0] + 0.01)) + (' t%s' % w['twin'] if w.get('twin') else '')), flush=True)
    json.dump(out, open('smooth.json', 'w'), ensure_ascii=False)
    b.close()
