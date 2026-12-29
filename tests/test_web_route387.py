#!/usr/bin/env python3
"""キュッポケ 第3.87版（route-2612。第3.88版でボタンの名前・見本の絵を合わせた）：ルートを買う画面・広告の案内・ヒントのさそい・上の札・2面の説明・クリア画面の並び。
アプリのまね（window.__kyuApp・広告のまね）で確かめる。コインの数・値段・もらえる数は第3.86版と同じ（変えていない）。
使い方: python3 tests/test_web_route387.py   写真: shots/route387/
  P1 買う前の「ルート」：暗くない（不透明）・電球の印。買ったあとは印なし
  P2 広告のボタン：線が買えない（3コイン）→「あと2コイン。広告を見て +10（きょう あと3回）」／全部だけ買えない（8）→「「全部」まで あと7コイン…」／両方買える（20）→ 出ない／きょうの残り 0 → 出ない／広告が使えない（offline）→ 出ない
  P3 広告を見おわる → 買う画面にもどる・+10・「もらったよ」・勝手に買わない。とちゅうでやめた・読みこめない → コインそのまま・画面にもどる。2回つづけて押しても +10 は1回
  P4 2回つづけて押しても（買うボタン）コインは1回分だけ減る（線 5・全部 15）
  P5 アイテムを持っていれば、アイテムが先で「おすすめ」・コインの「全部」は控えめ（sub）
  P6 日付が進むと広告の回数がもどる。日付を前に戻しても、もどらない
  P7 前の版の財布（第3.86版の形）はそのまま読める（コイン・アイテムが変わらない）
  P8 打数切れ 2回目に1回だけ「ヒントを見る？」・「いまはいい」ならその面では二度と出ない・「見てみる」で買う画面（広告は流れない・コインそのまま）。無料の面では出ない
  P9 2面：ゲージのお手本のあとに「ゲージで強さを決めよう」は出ない。閉じたタップで引っぱりは始まらない
  P10 クリア画面：打数・★・もらったコイン →「次の面へ」が点数の表より上。「記録・共有」の中にリプレイ・動画の保存。390・320 で「次の面へ」が画面の中
  P11 上の札：100面の名前すべて（日本語・英語、390・320、ハートあり、文字 大きく）で、名前・ハート・パーが重ならない・パーが折り返さない・はみ出さない
  P12 写真：15・38・66面（買う前・線・全部）。ページエラー 0
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'tools' / 'route387'))
from pwlib import serve, new_page, seed, start, close_pops, REPO
from playwright.sync_api import sync_playwright

SH = REPO / 'shots' / 'route387'
SH.mkdir(parents=True, exist_ok=True)
fails = []
def ok(c, m, info=''):
    print(('  OK  ' if c else '  NG  ') + m + (('  … ' + str(info)[:300]) if info and not c else ''), flush=True)
    if not c: fails.append(m)

BASE = serve()
W = "__game.ECO().w"
def coin(pg): return pg.evaluate(W + ".coin")
def set_coin(pg, n):   # テスト用：財布のコインを n に（もらった合計もそろえる）
    pg.evaluate("(n)=>{ const w=__game.ECO().w; w.earn=Math.max(w.earn, w.spent+n); w.coin=n; __game.ecoUI(); }", n)
def dlg(pg):
    return pg.evaluate("""()=>{ const d=document.getElementById('edDialog'); if(d.hidden) return null;
      return { title: document.getElementById('edDlgTitle').textContent, body: document.getElementById('edDlgBody').textContent,
        btns: [...document.querySelectorAll('#edDlgBtns button')].map(b=>({t:b.textContent, cls:b.className, dis:b.disabled})) }; }""")
def open_buy(pg):
    pg.evaluate("()=>document.getElementById('edDialog').hidden=true")
    close_pops(pg); pg.click('#routeBtn'); pg.wait_for_timeout(250); return dlg(pg)
def click_btn(pg, text):
    pg.locator('#edDlgBtns button', has_text=text).first.click(); pg.wait_for_timeout(200)
def miss(pg):
    pg.evaluate("()=>{ const G=__game.G; G.stock=0; __game.showMiss ? __game.showMiss() : null; }")
def force_miss(pg):
    # 打数切れの画面（ゲームの入口 showMiss は書き出していないので、打数を 0 にして弱く打つ）
    pg.evaluate("()=>{ const g=__game,G=g.G; G.stock=1; g.shoot({x:1,y:0}, 0.05, {fly:false,curve:0,spin:0}); }")
    pg.wait_for_function("()=>__game.G.screen==='miss'", timeout=30000); pg.wait_for_timeout(300)

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx, pg, errs = new_page(b, BASE, seed_js=seed(40))
    # ---------- P1 ----------
    print('[P1 ルートのボタン]')
    start(pg, 14)
    st = pg.evaluate("()=>{ const b=document.getElementById('routeBtn'), s=getComputedStyle(b); return { op:+s.opacity, lock:b.classList.contains('eco-lock'), ic:!!b.querySelector('.rt-ic svg'), aria:b.getAttribute('aria-label') }; }")
    ok(st['lock'] and st['op'] == 1 and st['ic'], '買う前：ふつうの明るさ（不透明度 1）＋電球', st)
    ok(st['aria'] == 'ルート（ヒントを見る）', '読み上げ「ルート（ヒントを見る）」', st)
    pg.screenshot(path=str(SH / 'prod_s15_none.png'))
    # ---------- P2 ----------
    print('[P2 広告のボタン]')
    set_coin(pg, 3); d = open_buy(pg)
    ad = [x for x in d['btns'] if '広告' in x['t']]
    ok(len(ad) == 1 and ad[0]['t'] == 'あと2コイン。広告を見て +10（きょう あと3回）', '3コイン：「あと2コイン。広告を見て +10（きょう あと3回）」', d['btns'])
    ok(all(x['dis'] for x in d['btns'] if 'コイン：' in x['t']), '3コイン：線・全部は押せない')
    pg.screenshot(path=str(SH / 'prod_buy_short.png'))
    set_coin(pg, 8); d = open_buy(pg)
    ad = [x for x in d['btns'] if '広告' in x['t']]
    ok(len(ad) == 1 and ad[0]['t'] == '「お手本ぜんぶ」まで あと7コイン。広告を見て +10（きょう あと3回）', '8コイン：「「お手本ぜんぶ」まで あと7コイン…」', d['btns'])
    set_coin(pg, 20); d = open_buy(pg)
    ok(not [x for x in d['btns'] if '広告' in x['t']], '20コイン（両方買える）：広告のボタンは出ない', d['btns'])
    pg.evaluate("()=>{ __game.ECO().w.d.ad=3; }"); set_coin(pg, 3); d = open_buy(pg)
    ok(not [x for x in d['btns'] if '広告' in x['t']], 'きょうの残り 0：広告のボタンは出ない', d['btns'])
    pg.evaluate("()=>{ __game.ECO().w.d.ad=0; window.__kyuApp.ads.ok=()=>false; }"); d = open_buy(pg)
    ok(not [x for x in d['btns'] if '広告' in x['t']], '広告が使えない（オフラインなど）：広告のボタンは出ない', d['btns'])
    pg.evaluate("()=>{ window.__kyuApp.ads.ok=()=>true; }")
    # ---------- P3 ----------
    print('[P3 広告を見たあと]')
    set_coin(pg, 3); open_buy(pg); r0 = pg.evaluate(W + ".route.n015 || 0")
    click_btn(pg, '広告を見て')
    pg.wait_for_function("()=>!document.getElementById('edDialog').hidden && !!document.getElementById('ecoAdNote')", timeout=5000)
    d = dlg(pg)
    ok(coin(pg) == 13 and '+10コイン もらったよ（いま 13コイン）' in d['body'], '見おわる → 買う画面にもどる・+10・「もらったよ（いま 13コイン）」', [coin(pg), d['body']])
    ok(pg.evaluate(W + ".route.n015 || 0") == r0 and pg.evaluate("__game.routeLv()") == 0, '勝手に買わない（ルートは見えないまま）')
    ok('（いま 13コイン）' in d['body'] and not [x for x in d['btns'] if x['t'].startswith('5コイン') and x['dis']], 'ふえたコインで線が押せる')
    pg.screenshot(path=str(SH / 'prod_buy_after_ad.png'))
    for mode, word in (('skip', '最後まで見なかった'), ('load', 'いまは広告を見られません')):
        pg.evaluate("(m)=>window.__adMode=m", mode); set_coin(pg, 3); open_buy(pg); click_btn(pg, '広告を見て')
        pg.wait_for_function("()=>!document.getElementById('edDialog').hidden && !!document.getElementById('ecoAdNote')", timeout=5000)
        d = dlg(pg); ok(coin(pg) == 3 and word in d['body'], '広告 %s：コインそのまま・買う画面にもどる' % mode, [coin(pg), d['body']])
    pg.evaluate("()=>window.__adMode='slow'"); set_coin(pg, 3); open_buy(pg); a0 = pg.evaluate(W + ".d.ad")
    pg.evaluate("()=>{ const b=[...document.querySelectorAll('#edDlgBtns button')].find(x=>x.textContent.includes('広告を見て')); b.click(); b.click(); __game.ecoReward(); }")
    pg.wait_for_timeout(2200)
    ok(coin(pg) == 13 and pg.evaluate(W + ".d.ad") == a0 + 1, '広告を2回つづけて押しても +10 は1回', [coin(pg), pg.evaluate(W + ".d.ad")])
    pg.evaluate("()=>{ window.__adMode='ok'; document.getElementById('edDialog').hidden=true; }")
    # ---------- P4 ----------
    print('[P4 2回つづけて押す]')
    set_coin(pg, 30); open_buy(pg)
    pg.evaluate("()=>{ const b=[...document.querySelectorAll('#edDlgBtns button')].find(x=>x.textContent.startsWith('5コイン')); b.click(); b.click(); }")
    ok(coin(pg) == 25 and pg.evaluate(W + ".route.n015") == 1, '線：2回押しても 5コインだけ', coin(pg))
    pg.screenshot(path=str(SH / 'prod_s15_line.png'))
    d = open_buy(pg)
    pg.evaluate("()=>{ const b=[...document.querySelectorAll('#edDlgBtns button')].find(x=>x.textContent.includes('お手本ぜんぶにする')); b.click(); b.click(); }")
    ok(coin(pg) == 15 and pg.evaluate(W + ".route.n015") == 2, '線 → 全部（差の 10）：2回押しても 10コインだけ', coin(pg))
    pg.screenshot(path=str(SH / 'prod_s15_full.png'))
    ok(not pg.evaluate("!!document.querySelector('#routeBtn .rt-ic')"), '買ったあとは電球の印なし')
    start(pg, 37); set_coin(pg, 40); pg.screenshot(path=str(SH / 'prod_s38_none.png'))
    open_buy(pg)
    pg.evaluate("()=>{ const b=[...document.querySelectorAll('#edDlgBtns button')].find(x=>x.textContent.startsWith('15コイン')); b.click(); b.click(); }")
    ok(coin(pg) == 25 and pg.evaluate(W + ".route.n038") == 2, '全部：2回押しても 15コインだけ', coin(pg))
    pg.screenshot(path=str(SH / 'prod_s38_full.png'))
    print('[線の写真 38面]')
    ctx2, pg2, e2 = new_page(b, BASE, seed_js=seed(40))
    start(pg2, 37); set_coin(pg2, 40); open_buy(pg2); click_btn(pg2, '最初の一手'); pg2.wait_for_timeout(400); pg2.screenshot(path=str(SH / 'prod_s38_line.png'))
    ok(not e2, '38面（線）：エラー 0', e2); ctx2.close()
    # ---------- P5 ----------
    print('[P5 アイテムをおすすめ]')
    ctx.close()
    WAL = json.dumps({"v": 1, "coin": 50, "earn": 80, "spent": 30, "day": "2026-12-28", "d": {"ad": 2}, "first": ["n001", "n002"], "hio": ["n001", "n012"], "route": {}, "it": {"e": 1, "u": 0, "s": []}, "il": {"e": 1, "u": 0, "s": []}})
    ctx, pg, errs2 = new_page(b, BASE, seed_js=seed(70, "localStorage.setItem('ichinyan-bowl-wallet', %r);" % WAL))
    errs += errs2
    w = pg.evaluate(W)
    ok(w['coin'] == 50 and w['it']['e'] == 1 and w['il']['e'] == 1, 'P7 前の版の財布：コイン・アイテムはそのまま読める', w)
    ok(w['d']['ad'] == 0 and w['day'] == '2026-12-29', 'P6 日付が進むと広告の回数がもどる（2 → 0）', [w['day'], w['d']])
    start(pg, 65); pg.evaluate("__game.hpUI()")
    d = open_buy(pg)
    ok(d['btns'][0]['t'].startswith('おすすめ全部表示のアイテムを使う') and 'eco-rec' in d['btns'][0]['cls'], 'アイテムが先頭で「おすすめ」', d['btns'][:2])
    full = [x for x in d['btns'] if x['t'].startswith('15コイン')][0]
    ok('sub' in full['cls'].split(), 'アイテムがあるとき、コインの「全部」は控えめ', full)
    ok(pg.evaluate("document.getElementById('rtSamples').hidden===false"), '見本の絵が出る（第3.88版：RT_SAMPLE_ON=true）')
    pg.screenshot(path=str(SH / 'prod_buy_item.png'))
    pg.evaluate("()=>{ window.__kyuRtSample=true; }"); open_buy(pg); pg.screenshot(path=str(SH / 'mock_buy_samples.png'))
    pg.evaluate("()=>{ window.__kyuRtSample=false; document.getElementById('edDialog').hidden=true; }")
    pg.screenshot(path=str(SH / 'prod_s66_none.png'))
    pg.evaluate("()=>{ const w=__game.ECO().w; w.day='2027-01-05'; w.d.ad=3; __game.ecoAdLeft(); }")
    ok(pg.evaluate(W + ".d.ad") == 3 and pg.evaluate("__game.ecoAdLeft()") == 0, 'P6 日付を前に戻しても回数はもどらない')
    # ---------- P8 ----------
    print('[P8 ヒントを見る？]')
    pg.evaluate("()=>localStorage.removeItem('ichinyan-bowl-hintask')")
    start(pg, 70); force_miss(pg)
    ok(pg.evaluate("document.getElementById('hintAsk').hidden"), '1回目の打数切れ：まだ出さない')
    pg.click('#retryBtn'); start(pg, 70); force_miss(pg)
    ok(not pg.evaluate("document.getElementById('hintAsk').hidden"), '2回目の打数切れ：「ヒントを見る？」')
    pg.screenshot(path=str(SH / 'prod_miss_hint.png'))
    pg.click('#hintNoBtn')
    ok(pg.evaluate("document.getElementById('hintAsk').hidden"), '「いまはいい」でとじる')
    pg.click('#retryBtn'); start(pg, 70); force_miss(pg)
    ok(pg.evaluate("document.getElementById('hintAsk').hidden"), 'その面では二度と出ない（3回目）')
    c0 = coin(pg); calls0 = pg.evaluate("window.__adCalls")
    start(pg, 71); force_miss(pg); pg.click('#retryBtn'); start(pg, 71, keep_tut=True); force_miss(pg)
    ok(not pg.evaluate("document.getElementById('hintAsk').hidden"), '別の面（72面）：2回目に出る')
    pg.click('#hintYesBtn')
    pg.wait_for_function("()=>!document.getElementById('edDialog').hidden", timeout=15000)
    d = dlg(pg)
    ok(d and d['title'] == 'この面のルート' and pg.evaluate("__game.G.stage.id") == 'n072', '「見てみる」→ やり直して買う画面', d and d['title'])
    ok(coin(pg) == c0 and pg.evaluate("window.__adCalls") == calls0, '広告は流れない・コインそのまま')
    pg.evaluate("()=>document.getElementById('edDialog').hidden=true")
    start(pg, 4); force_miss(pg); pg.click('#retryBtn'); start(pg, 4); force_miss(pg)
    ok(pg.evaluate("document.getElementById('hintAsk').hidden"), '無料の面（5面）では出ない')
    ok(not errs, 'アプリのまね：エラー 0', errs)
    ctx.close()
    # ---------- P9 ----------
    print('[P9 2面の説明]')
    SEED2 = """(()=>{ if(sessionStorage.getItem('__seed')) return; sessionStorage.setItem('__seed','1');
      localStorage.setItem('ichinyan-bowl-save-v3', JSON.stringify({stages:{n001:{best:1,hio:true,bestScore:500,rev:10}},sc:2,pm:1700000000000}));
      localStorage.setItem('ichinyan-bowl-tut', JSON.stringify({roll:1})); })();"""
    ctx, pg, errs = new_page(b, BASE, seed_js=SEED2)
    pg.evaluate("()=>{ __game.goHome(); __game.playCourse(1); }")
    pg.wait_for_function("()=>!document.getElementById('tutCard').hidden", timeout=20000)
    ok(pg.evaluate("document.getElementById('tutTitle').textContent").startswith('あたらしい技'), '「あたらしい技 ゲージ」のお手本が出る')
    ok(not pg.evaluate("__game.canAim()"), 'お手本のあいだは引っぱれない')
    box = pg.locator('#game').bounding_box()
    x, y = box['x'] + box['width'] / 2, box['y'] + box['height'] / 2
    pg.mouse.move(x, y); pg.mouse.down()
    pg.wait_for_timeout(100)
    pg.mouse.move(x, y + 80); pg.wait_for_timeout(100)
    drag = pg.evaluate("!!__game.G.drag"); pg.mouse.up()
    ok(not drag, '閉じたタップのまま引っぱっても、引っぱりは始まらない')
    pg.wait_for_timeout(3500)
    ok(pg.evaluate("!__game.SPOT.on") and pg.evaluate("__game.canAim()"), 'お手本のあと「ゲージで強さを決めよう」は出ない（1つにまとめた）', pg.evaluate("__game.SPOT.on"))
    pg.screenshot(path=str(SH / 'after_s2.png'))
    ok(not errs, '2面：エラー 0', errs); ctx.close()
    # ---------- P10 ----------
    print('[P10 クリア画面]')
    for wd in (390, 320):
        ctx, pg, errs = new_page(b, BASE, w=wd, seed_js=seed(14))
        start(pg, 14)
        pg.evaluate("""()=>{ const g=__game,G=g.G, rt=g.HIO_ROUTES[G.stage.id], a=rt.a*Math.PI/180; g.shoot({x:Math.cos(a),y:Math.sin(a)}, rt.p, g.routeOpts(rt.c)); }""")
        pg.wait_for_function("()=>__game.G.screen==='clear'", timeout=30000); pg.wait_for_timeout(2500)
        L = pg.evaluate("""()=>{ const r=id=>document.getElementById(id).getBoundingClientRect(); const sh=document.getElementById('clrShare');
          return { next:r('nextBtn'), score:r('clearScore'), stars:r('clearStars'), eco:document.getElementById('ecoClearLine')?r('ecoClearLine'):null, vh:innerHeight,
            share: sh.contains(document.getElementById('clrReplayRow')) && sh.contains(document.getElementById('hioAsk')), shareVis: !sh.hidden, ecoIn: document.getElementById('clrSum').contains(document.getElementById('ecoClearLine')) }; }""")
        ok(L['next']['bottom'] <= L['vh'] and L['next']['top'] < L['score']['top'], '%d：「次の面へ」は画面の中・点数の表より上' % wd, L)
        ok(L['stars']['bottom'] <= L['next']['top'] and L['ecoIn'] and L['eco']['bottom'] <= L['next']['top'] + 1, '%d：★・もらったコインは「次の面へ」の上' % wd, L)
        ok(L['share'] and L['shareVis'], '%d：「記録・共有」にリプレイ・動画の保存' % wd)
        pg.screenshot(path=str(SH / ('after_clear_%d.png' % wd)))
        ok(not errs, '%d：エラー 0' % wd, errs); ctx.close()
    # ---------- P11 ----------
    print('[P11 上の札：100面の名前]')
    for lang in ('ja', 'en'):
        for wd in (390, 320):
            for big in (False, True):
                ctx, pg, errs = new_page(b, BASE, w=wd, seed_js=seed(14), init='window.__kyuGiftShow=true')
                if lang == 'en': pg.evaluate("()=>__game.setLang('en')"); pg.wait_for_timeout(300)
                if big: pg.evaluate("()=>__game.setBigText(true)")
                start(pg, 20); pg.evaluate("__game.hpUI()")
                bad = pg.evaluate("""async ()=>{ const g=__game, out=[], el=document.getElementById('hudCourse'), par=document.getElementById('hudPar'), hp=document.getElementById('hpHud'), hud=document.getElementById('hud');
                  hp.hidden=false; hp.textContent='♥ 5/5'; const raf=()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
                  const lh=parseFloat(getComputedStyle(par).lineHeight)||par.getBoundingClientRect().height;
                  for (let i=0;i<g.STAGES.length;i++){ const st=g.STAGES[i]; el.textContent='ステージ '+(i+1)+'　'+st.name; par.textContent='パー '+st.par; await raf();
                    const a=el.getBoundingClientRect(), h=hp.getBoundingClientRect(), p=par.getBoundingClientRect(), H=hud.getBoundingClientRect();
                    const pr=document.createRange(); pr.selectNodeContents(par); const lines=pr.getClientRects().length;
                    const over = el.scrollWidth>el.clientWidth+1 || a.right>h.left+0.5 || h.right>p.left+0.5 || p.right>H.right+0.5 || lines>1 || h.height>p.height*1.6;
                    if (over) out.push([i+1, el.textContent, el.scrollWidth, el.clientWidth, lines]); }
                  return out; }""")
                ok(not bad, '%s・幅 %d%s：100面の名前が重ならない・パーが折り返さない' % (lang, wd, '・文字大きく' if big else ''), bad[:5])
                if lang == 'ja' and wd == 390 and not big:
                    start(pg, 65); pg.evaluate("__game.hpUI()"); pg.wait_for_timeout(200); pg.screenshot(path=str(SH / 'after_hud_s66_390.png'))
                ok(not errs, 'エラー 0', errs); ctx.close()
    b.close()
print('\n結果: ' + ('すべて OK' if not fails else 'NG %d: %s' % (len(fails), fails)))
sys.exit(1 if fails else 0)
