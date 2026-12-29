#!/usr/bin/env python3
"""キュッポケ 第3.88版：オーナー決定 A-2（コイン）・B-1（安いルート＝最初の一手）。アプリのまね（window.__kyuApp）で確かめる。
使い方: python3 tests/test_web_route388.py   写真: shots/route388/
  E1 「最初の一手」（5）：線は さいしょに当たる所まで（RT_CUT）・ゴーストなし。ルートで HIO → 初クリア 5・HIO のごほうびなし・「ルートなしで決めるともらえる」の一言
  E2 同じ面をあとでルートなしで HIO → +5・線だけのアイテム +1（あとから もらえる）。記録の印（rh）は消える
  E3 ルートなしの初クリア＋HIO：10＋5＋アイテム
  E4 1〜9面：全部表示のアイテムは 3・6・9面の初 HIO だけ（無料の面はルートが見えていても「ルートなし」）
  E5 前の版の財布：コイン・アイテム・買ったルートはそのまま。前に買った「線とゴースト」は今までの見え方（線の全部・ゴースト）。rc の書きかえは直す
  E6 最初の一手 → お手本ぜんぶ は 10コイン
  E7 新しく財布を作るときの払いもどし：ルートで取った HIO（rh）にはホールインワンの分を払わない
  E8 ブラウザ版：変わらない（ECO なし・routeLv 2・最初の一手にならない）
  E9 写真：15・38・66面（最初の一手／お手本ぜんぶ）。ページエラー 0
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'tools' / 'route387'))
from pwlib import serve, new_page, seed, start, close_pops, REPO
from playwright.sync_api import sync_playwright

SH = REPO / 'shots' / 'route388'
SH.mkdir(parents=True, exist_ok=True)
fails = []
def ok(c, m, info=''):
    print(('  OK  ' if c else '  NG  ') + m + (('  … ' + str(info)[:300]) if info and not c else ''), flush=True)
    if not c: fails.append(m)
BASE = serve()
W = "__game.ECO().w"
def coin(pg): return pg.evaluate(W + ".coin")
def set_coin(pg, n): pg.evaluate("(n)=>{ const w=__game.ECO().w; w.earn=Math.max(w.earn, w.spent+n); w.coin=n; __game.ecoUI(); }", n)
def buy(pg, label):
    close_pops(pg); pg.click('#routeBtn'); pg.wait_for_function("()=>!document.getElementById('edDialog').hidden", timeout=5000)
    pg.locator('#edDlgBtns button', has_text=label).first.click(); pg.wait_for_timeout(300)
def shoot(pg):
    pg.evaluate("""()=>{ const g=__game,G=g.G, rt=g.HIO_ROUTES[G.stage.id], a=rt.a*Math.PI/180; g.shoot({x:Math.cos(a),y:Math.sin(a)}, rt.p, g.routeOpts(rt.c)); }""")
    pg.wait_for_function("()=>__game.G.screen==='clear'", timeout=30000); pg.wait_for_timeout(700)
def last(pg): return pg.evaluate("__game.ECO().last.map(x=>x[1])")
def plen(pts): return sum(((pts[k][0] - pts[k-1][0]) ** 2 + (pts[k][1] - pts[k-1][1]) ** 2) ** 0.5 for k in range(1, len(pts)))

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx, pg, errs = new_page(b, BASE, seed_js=seed(40))
    print('[E1 最初の一手]')
    start(pg, 14); set_coin(pg, 60)
    buy(pg, '最初の一手')
    ok(coin(pg) == 55 and pg.evaluate("__game.routeLv()") == 1, '5コインで買える', coin(pg))
    ok(pg.evaluate(W + ".rc.includes('n015')") and pg.evaluate("__game.rtCheapOn()"), '「最初の一手」の印（rc）')
    full = pg.evaluate("__game.HIO_ROUTES.n015.pts"); cut = pg.evaluate("__game.rtCheapPts(__game.HIO_ROUTES.n015)")
    want = pg.evaluate("__game.RT_CUT.n015[1]")
    ok(abs(plen(cut) - want) < 0.05 and plen(cut) < plen(full) * 0.7, '線は さいしょに当たる所まで（%.1f / 全体 %.1f マス）' % (plen(cut), plen(full)))
    ok(not pg.evaluate("__game.rgVisible()"), 'お手本ゴーストは出ない')
    pg.wait_for_timeout(300); close_pops(pg); pg.screenshot(path=str(SH / 's15_cheap.png'))
    c0 = coin(pg); it0 = pg.evaluate(W + ".il.e"); shoot(pg)
    L = last(pg)
    ok('初クリア（ルートあり）' in L and coin(pg) - c0 == 5 + (1 if 'クルッとイン' in L else 0), 'ルートで HIO：初クリアは 5', [L, coin(pg) - c0])
    ok('初ホールインワン' not in L and pg.evaluate(W + ".il.e") == it0 and not pg.evaluate(W + ".hio.includes('n015')"), 'HIO のごほうび（コイン・アイテム）はない')
    ok(pg.is_visible('#ecoHioLater'), '「ルートなしで決めるともらえるよ」が出る')
    pg.screenshot(path=str(SH / 'clear_route_hio.png'))
    print('[E2 あとから自分の力で]')
    start(pg, 14); pg.evaluate("()=>__game.setShowRoute(false)"); c0 = coin(pg); shoot(pg); L = last(pg)
    ok('初ホールインワン' in L and 'クリア' in L and pg.evaluate(W + ".il.e") == it0 + 1 and pg.evaluate(W + ".hio.includes('n015')"), 'ルートなしの HIO：+5 とアイテム（あとからもらえる）', L)
    ok(coin(pg) - c0 == 6 + (1 if 'クルッとイン' in L else 0), '+1（クリア）+5（初 HIO）', coin(pg) - c0)
    ok(not pg.evaluate("__game.save().stages.n015.rh"), '記録のルートの印は消える')
    start(pg, 14); pg.evaluate("()=>__game.setShowRoute(false)"); shoot(pg)
    ok('初ホールインワン' not in last(pg), '2回目はもらえない（1面に1回）')
    print('[E3 ルートなしの初クリア]')
    start(pg, 15); c0 = coin(pg); i0 = pg.evaluate(W + ".il.e"); shoot(pg); L = last(pg)
    ok(L[:2] == ['初クリア', '初ホールインワン'] and pg.evaluate(W + ".il.e") == i0 + 1, '10＋5＋アイテム', L)
    print('[E6 お手本ぜんぶへ]')
    start(pg, 16); set_coin(pg, 40); buy(pg, '最初の一手'); buy(pg, 'お手本ぜんぶにする')
    ok(coin(pg) == 25 and pg.evaluate("__game.routeLv()") == 2 and not pg.evaluate("__game.rtCheapOn()") and pg.evaluate("__game.rgVisible()"), '差の 10コイン・全部見える（ゴーストも）', coin(pg))
    for i in (37, 65):
        for lbl, nm in (('最初の一手', 'cheap'), ('お手本ぜんぶにする', 'full')):
            start(pg, i); pg.evaluate("__game.hpUI()"); set_coin(pg, 40); buy(pg, lbl if nm == 'cheap' else lbl)
            pg.wait_for_timeout(500); close_pops(pg); pg.screenshot(path=str(SH / ('s%d_%s.png' % (i + 1, nm))))
    start(pg, 14); pg.wait_for_timeout(300); close_pops(pg)   # 15面は全部にしていない（最初の一手のまま）
    start(pg, 70); set_coin(pg, 20); close_pops(pg); pg.click('#routeBtn'); pg.wait_for_timeout(300)
    ok(pg.evaluate("document.getElementById('rtSamples').hidden===false"), '買う画面に見本の絵')
    pg.screenshot(path=str(SH / 'buy_dialog.png'))
    ok(not errs, 'エラー 0', errs); ctx.close()

    print('[E4 1〜9面のアイテム]')
    ctx, pg, errs = new_page(b, BASE, seed_js=seed(0))
    got = []
    for i in range(9):
        start(pg, i); shoot(pg); got.append(pg.evaluate(W + ".it.e"))
    ok(got == [0, 0, 1, 1, 1, 2, 2, 2, 3], '全部表示のアイテムは 3・6・9面だけ', got)
    ok(pg.evaluate(W + ".hio.length") == 9, '無料の面はルートが見えていても「ルートなし」（HIO のごほうびあり）')
    ok(not errs, 'エラー 0', errs); ctx.close()

    print('[E5 前の版の財布]')
    WAL = json.dumps({"v": 1, "coin": 77, "earn": 120, "spent": 43, "day": "2026-12-29", "d": {}, "first": ["n001"], "hio": ["n001", "n002", "n003", "n004", "n005", "n012"],
                      "route": {"n020": 1, "n021": 2}, "rc": ["n021", "n099", "n030"], "it": {"e": 5, "u": 0, "s": []}, "il": {"e": 1, "u": 0, "s": []}})
    ctx, pg, errs = new_page(b, BASE, seed_js=seed(40, "localStorage.setItem('ichinyan-bowl-wallet', %r);" % WAL))
    w = pg.evaluate(W)
    ok(w['coin'] == 77 and w['it']['e'] == 5 and w['il']['e'] == 1 and w['route'] == {'n020': 1, 'n021': 2}, 'コイン・アイテム・買ったルートはそのまま', w)
    ok(w['rc'] == [], '書きかえた rc（全部の面・買っていない面）は直す', w['rc'])
    start(pg, 19)
    ok(pg.evaluate("__game.routeLv()") == 1 and not pg.evaluate("__game.rtCheapOn()") and pg.evaluate("__game.rgVisible()"), '前に買った「線とゴースト」は今までの見え方（線の全部・ゴースト）')
    full = pg.evaluate("__game.HIO_ROUTES.n020.pts"); ok(pg.evaluate("__game.rtCheapPts(__game.HIO_ROUTES.n020)") == full, '線は切らない')
    d0 = pg.evaluate("()=>{ document.getElementById('routeBtn').click(); return [...document.querySelectorAll('#edDlgBtns button')].map(b=>b.textContent); }")
    ok(any('打ち方も見る' in t for t in d0), '前の「線」の面の上げる画面は今までの名前（打ち方も見る）', d0)
    pg.screenshot(path=str(SH / 's20_old_line.png'))
    ok(not errs, 'エラー 0', errs); ctx.close()

    print('[E7 払いもどし]')
    ctx, pg, errs = new_page(b, BASE, seed_js=False)
    pg.evaluate("""()=>{ const R=id=>__game.STAGES.find(s=>s.id===id).rev||1; localStorage.clear(); sessionStorage.setItem('__seed','1');
      localStorage.setItem('ichinyan-bowl-save-v3', JSON.stringify({sc:2,pm:1700000000000,stages:{ n011:{best:1,hio:true,bestScore:1,rev:R('n011'),rb:1,rh:1}, n012:{best:1,hio:true,bestScore:1,rev:R('n012')} }})); }""")
    pg.reload(wait_until='load'); pg.wait_for_function('()=>window.__game&&window.__game.ECO&&window.__game.ECO()', timeout=30000)
    w = pg.evaluate(W)
    ok(w['coin'] == 10 + 10 + 5 and w['hio'] == ['n012'], 'ルートで取った HIO には払わない（10＋10＋5）', [w['coin'], w['hio']])
    ok(not errs, 'エラー 0', errs); ctx.close()

    print('[E8 ブラウザ版]')
    ctx, pg, errs = new_page(b, BASE, app=False, seed_js=seed(40))
    start(pg, 14)
    ok(not pg.evaluate("!!__game.ECO()") and pg.evaluate("__game.routeLv()") == 2 and not pg.evaluate("__game.rtCheapOn()") and pg.evaluate("__game.rgVisible()"), 'ルートは今までどおり全部（ゴーストも）')
    ok(not errs, 'エラー 0', errs); ctx.close()
    b.close()
print('\n結果: ' + ('すべて OK' if not fails else 'NG %d: %s' % (len(fails), fails)))
sys.exit(1 if fails else 0)
