#!/usr/bin/env python3
"""B（安いヒント「最初の一手」）の下しらべ：100面のホールインワンのルートを本物の物理で打って、
さいしょに「何かに当たる」（かべではね返る・敵に当たる・加速床やワープなどで向きや速さが急に変わる）までの長さを測る。
出力: tools/route387/survey_hint.json と 表（標準出力）
使い方: python3 tools/route387/survey_hint.py
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from pwlib import serve, new_page, seed
from playwright.sync_api import sync_playwright
OUT = pathlib.Path(__file__).resolve().parent / 'survey_hint.json'
JS = r"""(i)=>{ const g=__game, G=g.G, st=g.STAGES[i], rt=g.HIO_ROUTES[st.id]; if(!rt) return {i, none:true};
  g.startStage(st, i); G.phase='aim'; G.timer=0; const b=G.ball; const a=rt.a*Math.PI/180;
  const sx=b.x, sy=b.y; g.shoot({x:Math.cos(a),y:Math.sin(a)}, rt.p, g.routeOpts(rt.c));
  let n=0, dist=0, px=b.x, py=b.y, pvx=b.vx, pvy=b.vy, pair=b.air, alive=G.enemies.filter(e=>e.alive).length; const ev=[];
  while(n<6000 && G.phase==='roll'){ g.update(1/120); n++;
    const dx=b.x-px, dy=b.y-py, step=Math.hypot(dx,dy); const al=G.enemies.filter(e=>e.alive).length;
    let kind=null;
    if (step>0.9) kind='ワープ'; else dist+=step;
    if (!kind && al<alive) kind='敵';
    const s0=Math.hypot(pvx,pvy), s1=Math.hypot(b.vx,b.vy);
    if (!kind && pair===b.air && s0>0.5 && s1>0.5){ let d=Math.abs(Math.atan2(b.vy,b.vx)-Math.atan2(pvy,pvx))*180/Math.PI; if(d>180) d=360-d; if(d>25 && dist>0.6) kind='かべ・はね返り'; else if (s1>s0*1.2 && dist>0.6) kind='加速'; }
    if (kind && (!ev.length || dist-ev[ev.length-1].d>0.3 || kind==='敵')) ev.push({kind, d:+dist.toFixed(2), x:+b.x.toFixed(2), y:+b.y.toFixed(2)});
    px=b.x; py=b.y; pvx=b.vx; pvy=b.vy; pair=b.air; alive=al; }
  const hio = G.phase==='sink' && G.strokes===1;
  return { i, id:st.id, rev:st.rev||1, name:st.name, par:st.par, hio, L:+dist.toFixed(2), ev:ev.slice(0,8), nev:ev.length, fly:!!rt.c[0], curve:!!rt.c[1], spin:!!rt.c[2], ab:rt.c[5]!=null };
}"""
CAP_T, CAP_R, MIN_T = 5.0, 0.6, 1.5   # 案：見せる長さは「さいしょに当たる所まで」。ただし 5マスまで・全体の 6割まで・少なくとも 1.5マス
if __name__ == '__main__':
    base = serve(); rows = []
    with sync_playwright() as p:
        b = p.chromium.launch(); ctx, pg, errs = new_page(b, base, app=False, seed_js=seed(0))
        pg.evaluate("()=>{ __game.goHome(); }")
        for i in range(100):
            rows.append(pg.evaluate(JS, i))
        ctx.close(); b.close()
    for r in rows:
        if r.get('none'): continue
        d1 = r['ev'][0]['d'] if r['ev'] else r['L']
        show = min(max(d1, MIN_T), CAP_T, CAP_R * r['L']) if r['L'] > 0 else 0
        r['d1'] = d1; r['show'] = round(show, 2); r['frac'] = round(show / r['L'], 2) if r['L'] else 1
        why = []
        if not r['ev']: why.append('当たる物なし（まっすぐ）')
        elif r['nev'] == 1: why.append('当たるのが1回だけ（はね返りの先が読める）')
        if r['frac'] >= 0.5: why.append('全体の半分以上が見える')
        if r['L'] <= 3: why.append('とても短い')
        r['warn'] = why
    OUT.write_text(json.dumps(rows, ensure_ascii=False, indent=0), encoding='utf-8')
    warn = [r for r in rows if r.get('warn')]
    print('面 | 名前 | 全体の長さ | 最初に当たる所 | 見える長さ(割合) | 当たる回数 | 気になる点')
    for r in rows:
        if r.get('none'): print(r['i'] + 1, '| ルートなし'); continue
        print('%d | %s | %.1f | %s %.1f | %.1f (%d%%) | %d | %s%s' % (r['i'] + 1, r['name'], r['L'], r['ev'][0]['kind'] if r['ev'] else '-', r['d1'], r['show'], r['frac'] * 100, r['nev'], '・'.join(r['warn']), '' if r['hio'] else '  ※この打ちでHIOにならない'))
    print('\n気になる面: %d / %d' % (len(warn), len(rows)))
