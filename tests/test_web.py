#!/usr/bin/env python3
"""キュッポケ Web 版（GitHub Pages）の確かめ。サーバーは自分で立てる（1つ上のフォルダを配って /kyuppoke/ で開く＝本番と同じ形）。
キュッポ工房キットは手元の kenji111w-tech.github.io/kit を使う（kyuppo_kit_pw.py）。グーグルのフォントは空で返す（ネットなしで同じ結果）。
使い方: python3 tests/test_web.py
写真: /home/claude/brand/shots/kit_kyuppoke*.png（そのフォルダがあるときだけ）

確かめること
  S  起動（タイトル）→ ホーム・ページエラー 0（幅 320/360/375/390/430）
  K  キットあり：帯はホームの下の空き場所に1つ・上に固定の帯なし・「ほかのゲーム」→ 一覧?from=kyuppoke・押しやすい大きさ
     帯がホームのボタン・タブ・カードに重ならない・横にはみ出さない・タブが画面に入る（幅360以上）・右下の刻印は出さない
     帯を入れても 360 以上の画面ではホームがスクロールしない
  P  1面プレイ（ホームの「1面 プレイ」→ 指で引っぱって打つ）→ クリア。遊んでいる間・オープニング・面づくりは 帯が見えない（html.kyb-playing）
  R  記録が端末（localStorage）に保存され、再読みこみで残る
  X  引き継ぎコード：設定（きせかえ）の「引き継ぎ」に出す・入れると説明 → 出したコード（KQ2）を 別のブラウザ環境で入れる → 記録が移る
     カレンダーの予定はコードに入らない・入れた側のカレンダーはそのまま・同じコードは2回使えない
  T  ?tutorial=1：オープニングをとばして 1面の お手本（ころがし）が出る（見たことがあっても）・キュッポの一言・キットなしでも出る
  O  キットが読めないとき：帯なし・空き場所は高さ0・ゲームは動く・エラー 0
  H  引き継ぎの一言：記録なしの初めてのホームでは出ない（お手本に重ねない）・1面をクリアしたあとのホームで1回だけ（第3.73版）
"""
import functools, http.server, json, os, pathlib, re, socketserver, sys, threading, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kyuppo_kit_pw as KIT
from playwright.sync_api import sync_playwright

REPO = pathlib.Path(__file__).resolve().parent.parent
SERVE = REPO.parent
URLPATH = REPO.name + '/'
SHOTS = pathlib.Path('/home/claude/brand/shots')
if not SHOTS.is_dir():
    SHOTS = None
PORTAL = 'https://kenji111w-tech.github.io/'
SAVE_KEY = 'ichinyan-bowl-save-v3'
CAL_KEY = 'ichinyan-bowl-cal'

fails = []
def ok(cond, msg, info=''):
    print(('  OK  ' if cond else '  NG  ') + msg + (('  … ' + str(info)[:300]) if info and not cond else ''), flush=True)
    if not cond: fails.append(msg)

class Q(http.server.SimpleHTTPRequestHandler):
    extensions_map = dict(http.server.SimpleHTTPRequestHandler.extensions_map, **{'.webmanifest': 'application/manifest+json', '.html': 'text/html; charset=utf-8'})
    def log_message(self, *a): pass
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store'); super().end_headers()
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(SERVE)))
srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/%s' % (srv.server_address[1], URLPATH)

OVERLAP_JS = '''() => {
  const bar = document.querySelector('.kyb-bar'); if (!bar) return ['帯なし'];
  const r = bar.getBoundingClientRect(), bad = [];
  if (r.left < -0.5 || r.right > innerWidth + 0.5) bad.push('帯が画面からはみ出す');
  const scr = document.getElementById('homeScreen');
  scr.querySelectorAll('button,a,canvas,[role=button],.hm-pill,.hm-prog,.hm-tabs').forEach(e => {
    if (bar.contains(e) || e.contains(bar)) return;
    const q = e.getBoundingClientRect(); if (!q.width || !q.height) return;
    const s = getComputedStyle(e); if (s.visibility === 'hidden' || s.display === 'none') return;
    if (q.left < r.right - 1 && q.right > r.left + 1 && q.top < r.bottom - 1 && q.bottom > r.top + 1) bad.push(e.id || e.className || e.tagName);
  });
  const sw = document.documentElement.scrollWidth; if (sw > innerWidth + 0.5) bad.push('横スクロール ' + sw);
  return bad;
}'''
HOME_JS = '''() => { const h = document.getElementById('homeScreen'), t = document.querySelector('.hm-tabs').getBoundingClientRect(), b = document.querySelector('.kyb-bar');
  const c = document.getElementById('homeCal').getBoundingClientRect();
  return { H: innerHeight, sh: h.scrollHeight, ch: h.clientHeight, tabsTop: Math.round(t.top), tabsBottom: Math.round(t.bottom), calBottom: Math.round(c.bottom),
    bar: b ? [Math.round(b.getBoundingClientRect().top), Math.round(b.getBoundingClientRect().bottom)] : null,
    mid: Math.round(document.querySelector('.hm-mid').getBoundingClientRect().height) }; }'''
BAR_SEEN = "(()=>{const b=document.querySelector('.kyb-bar');return !!b&&b.getClientRects().length>0&&getComputedStyle(b).visibility!=='hidden'})()"


def fonts(route):
    route.fulfill(status=200, content_type='text/css', body='')


def open_page(b, mode='local', query='', w=390, h=844, ctx=None, keep=False):
    """mode: 'local'（手元のキット）/ 'off'（キットが読めない）"""
    if ctx is None:
        ctx = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2 if SHOTS else 1,
                            has_touch=True, is_mobile=True, locale='ja-JP', timezone_id='Asia/Tokyo')
        ctx.route('https://fonts.googleapis.com/**', fonts)
        ctx.route('https://fonts.gstatic.com/**', lambda r: r.fulfill(status=404, body=''))
        if mode == 'off':
            ctx.route(KIT.PATTERN, lambda r: r.abort())
        else:
            ctx.route(KIT.PATTERN, KIT._sync_handler)
    pg = ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    def con(m):
        if m.type != 'error': return
        url = (m.location or {}).get('url', '')
        if mode == 'off' and url.startswith(KIT.PREFIX): return   # キットを読めなかったこと自体は数えない
        if 'fonts.gstatic.com' in url: return
        errs.append('console: ' + m.text)
    pg.on('console', con)
    pg.goto(BASE + query, wait_until='load')
    pg.wait_for_function('()=>window.__game&&window.__game.G', timeout=20000)
    pg.wait_for_timeout(600)
    pg.evaluate("()=>{ try{ __game.setSound(false); __game.setBgm(false); }catch(e){} }")
    return ctx, pg, errs


def to_home(pg):
    if pg.evaluate('__game.G.screen') == 'title':
        pg.mouse.click(pg.viewport_size['width'] / 2, pg.viewport_size['height'] * 0.35)   # タイトル：ボタンのない所のタップでホーム
    pg.wait_for_function("()=>__game.G.screen==='home'", timeout=8000)
    pg.wait_for_timeout(500)


def close_pops(pg):
    pg.evaluate("()=>{ for (const id of ['lbPop','pbPop','gdGift']) { const e=document.getElementById(id); if (e) e.hidden=true; } try{ __game.closeShibaTut(); }catch(e){} }")


def wait_ready(pg, t=15000):
    pg.wait_for_function("()=>{ const g=__game,G=g.G; return G.screen==='play' && G.phase!=='intro' && !(g.TR&&g.TR.on) && g.canAim(); }", timeout=t)


def open_settings(pg):
    to_home(pg); close_pops(pg)
    pg.click('#setBtn'); pg.wait_for_timeout(250)
    pg.evaluate("()=>{ const b=document.getElementById('skinBtn'); if(b&&!b.closest('[hidden]')) b.click(); const t=document.getElementById('shibaTut'); if(t) t.hidden=true; }")
    pg.wait_for_timeout(250)


def shot(pg, name):
    if SHOTS:
        pg.screenshot(path=str(SHOTS / name))


with sync_playwright() as p:
    b = p.chromium.launch()

    # ---------------- S・K：起動・ホーム・帯（幅ごと） ----------------
    for (w, h) in ([(390, 844)] if os.environ.get('QUICK') else [(390, 844), (320, 568), (360, 640), (375, 667), (430, 932)]):
        tag = '%dx%d' % (w, h)
        print('[%s] 起動・ホーム・帯' % tag)
        ctx, pg, errs = open_page(b, 'local', w=w, h=h)
        ok(pg.evaluate("__game.G.screen") == 'title' and pg.is_visible('#startBtn'), tag + ' 起動するとタイトル（オープニング）')
        ok(not pg.evaluate(BAR_SEEN), tag + ' タイトル（オープニング）では帯が見えない')
        ok(pg.evaluate("document.documentElement.classList.contains('kyb-playing')"), tag + ' タイトル（オープニング）は「遊び中」扱い（kyb-playing）')
        to_home(pg); close_pops(pg); pg.wait_for_timeout(500)
        ok(pg.locator('#other-games-slot .kyb-bar').count() == 1, tag + ' ホームの空き場所に帯が1つ')
        ok(pg.locator('.kyb-top').count() == 0, tag + ' 上に固定の帯は出さない')
        ok(pg.locator('.kyb-stamp').count() == 0, tag + ' 右下の刻印は出さない（右下はタブ）')
        href = pg.get_attribute('a.kyb-other', 'href') if pg.locator('a.kyb-other').count() else None
        ok(href == PORTAL + '?from=kyuppoke', tag + ' 「ほかのゲーム」→ 一覧?from=kyuppoke', href)
        bb = pg.locator('a.kyb-other').bounding_box()
        ok(bb and bb['height'] >= 30 and bb['width'] >= 80, tag + ' 「ほかのゲーム」が押しやすい大きさ', bb)
        bad = pg.evaluate(OVERLAP_JS)
        ok(not bad, tag + ' 帯がホームのボタン・タブ・カードに重ならない／はみ出さない', bad)
        m = pg.evaluate(HOME_JS)
        ok(m['bar'] and m['bar'][0] >= m['calBottom'] and m['bar'][1] <= m['tabsTop'], tag + ' 帯はカレンダーのカードとタブの間', m)
        if w >= 360:
            ok(m['tabsBottom'] <= m['H'] + 0.5 and m['sh'] <= m['ch'] + 1, tag + ' タブが画面に入る（スクロールなし）', m)
        else:
            ok(pg.evaluate("getComputedStyle(document.getElementById('homeScreen')).overflowY") == 'auto', tag + ' 幅320はもとからホームがスクロール（帯も下にスクロールで見える）', m)
        print('      ', m)
        if (w, h) == (390, 844): shot(pg, 'kit_kyuppoke.png')
        if w in (320, 430): shot(pg, 'kit_kyuppoke_%d.png' % w)
        ok(not errs, tag + ' ページエラー 0', errs)
        ctx.close()

    # ---------------- P・R：1面プレイ → クリア → 記録 → 再読みこみ ----------------
    print('[1面プレイ・記録]')
    ctx, pg, errs = open_page(b, 'local')
    to_home(pg); close_pops(pg)
    ok('1' in pg.inner_text('#playBtn'), 'ホームのボタンは「1面 プレイ」', pg.inner_text('#playBtn'))
    pg.click('#playBtn')
    pg.wait_for_function("()=>{ const g=__game,G=g.G; return (G.screen==='play' && g.canAim()) || (G.screen==='replay' && !document.getElementById('tutCard').hidden); }", timeout=15000)
    pg.wait_for_timeout(400)
    # 初めての1面は お手本（ころがし）が出る → タップでとじる
    had_tut = pg.evaluate("!document.getElementById('tutCard').hidden")
    ok(had_tut, '初めての1面は お手本（ころがし）が出る')
    if had_tut:
        pg.locator('#replayLayer').dispatch_event('pointerdown')
        pg.wait_for_timeout(300)
    close_pops(pg)
    try: pg.evaluate("()=>__game.closeZoomTut&&__game.closeZoomTut()")
    except Exception: pass
    wait_ready(pg)
    ok(not pg.evaluate(BAR_SEEN) and pg.evaluate("document.documentElement.classList.contains('kyb-playing')"), '遊んでいる間は帯が見えない（kyb-playing）')
    shot(pg, 'kit_kyuppoke_play.png')
    # 指で引っぱって打つ：キュッポの画面上の位置から HIO ルートの向きの反対へ引っぱって はなす（1面は強さが決まっている）
    pos = pg.evaluate("""()=>{ const g=__game,G=g.G, c=document.getElementById('game').getBoundingClientRect(), q=g.proj(G.ball.x,G.ball.y,0), rt=g.HIO_ROUTES[G.stage.id];
      return { x:c.left+q.x, y:c.top+q.y, a:rt.a, strokes:G.strokes }; }""")
    import math
    a = math.radians(pos['a'])
    pg.mouse.move(pos['x'], pos['y'])
    pg.mouse.down()
    for i in range(1, 13):
        pg.mouse.move(pos['x'] - math.cos(a) * 9 * i * 0 , pos['y'] + 9 * i)   # 下へ引っぱる（ルートはほぼ真上 a≈269°）
        pg.wait_for_timeout(16)
    pg.mouse.up()
    pg.wait_for_timeout(300)
    shot_ok = pg.evaluate("__game.G.strokes") >= 1
    ok(shot_ok, '指で引っぱって はなすと 打てる（打数が増える）', pg.evaluate("__game.G.strokes"))
    try:
        pg.wait_for_function("()=>__game.G.screen==='clear'", timeout=25000)
    except Exception:
        pass
    if pg.evaluate("__game.G.screen") != 'clear':
        # 指の打ちでクリアできなかったときは、同じ面を HIO ルートで（ゲームの打つ入口 shoot）
        print('      （指の1打ではクリアしなかったので、ルートどおりに打つ）', pg.evaluate("[__game.G.screen, __game.G.strokes, __game.G.phase]"))
        pg.evaluate("""()=>{ const g=__game,G=g.G; g.loadCourse(0); let n=0; while(G.phase==='intro'&&n<10000){ g.update(1/60); n++; }
          const rt=g.HIO_ROUTES[G.stage.id], a=rt.a*Math.PI/180; g.shoot({x:Math.cos(a),y:Math.sin(a)}, rt.p, g.routeOpts(rt.c)); }""")
        pg.wait_for_function("()=>__game.G.screen==='clear'", timeout=25000)
    pg.wait_for_timeout(1200)
    ok(pg.evaluate("__game.G.screen") == 'clear' and pg.is_visible('#clearScreen'), '1面クリア（クリアの画面）')
    shot(pg, 'kit_kyuppoke_clear.png')
    rec = pg.evaluate("()=>JSON.parse(localStorage.getItem('%s')||'null')" % SAVE_KEY)
    best = rec and rec.get('stages', {}).get('n001', {}).get('best')
    ok(bool(best), '記録が端末（localStorage）に保存される', rec)
    ok(not errs, 'プレイ・クリアまで エラー 0', errs)
    pg.reload(wait_until='load'); pg.wait_for_function('()=>window.__game&&window.__game.G'); pg.wait_for_timeout(600)
    best2 = pg.evaluate("(__game.save().stages.n001||{}).best")
    ok(best2 == best, '再読みこみしても記録が残る（1面のベスト %s 打）' % best2)
    to_home(pg); close_pops(pg)
    ok('2' in pg.inner_text('#playBtn'), '再読みこみ後のホームは「2面 プレイ」', pg.inner_text('#playBtn'))
    # 面づくり（エディター）でも帯は見えない
    pg.evaluate("()=>{ window.__kyuDevOpen=false; try{ __game.editor.open(); }catch(e){} }")
    pg.wait_for_timeout(900)
    if pg.evaluate("__game.G.screen") == 'edit':
        ok(not pg.evaluate(BAR_SEEN) and pg.evaluate("document.documentElement.classList.contains('kyb-playing')"), '面づくりの間は帯が見えない（kyb-playing）')
    else:
        print('      （面づくりは まだ開いていない：', pg.evaluate("__game.G.screen"), '）')
    ok(not errs, '再読みこみ・面づくりまで エラー 0', errs)
    state_a = ctx.storage_state()
    ctx.close()

    # ---------------- X：引き継ぎコード（出す → 別のブラウザ環境で入れる） ----------------
    print('[引き継ぎコード]')
    ctxA = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True, locale='ja-JP', timezone_id='Asia/Tokyo', storage_state=state_a)
    ctxA.route('https://fonts.googleapis.com/**', fonts); ctxA.route(KIT.PATTERN, KIT._sync_handler)
    ctxA, pa, errA = open_page(b, 'local', ctx=ctxA)
    cal_a = {'v': 1, 'events': [{'id': 'a1', 'date': '2026-12-24', 'title': 'Aのよてい', 'color': 'red'}]}
    pa.evaluate("v=>{ localStorage.setItem('%s', JSON.stringify(v)); }" % CAL_KEY, cal_a)
    pa.reload(wait_until='load'); pa.wait_for_function('()=>window.__game&&window.__game.G'); pa.wait_for_timeout(600)
    open_settings(pa)
    ok(pa.locator('#skSecXfer').count() == 1 and pa.is_visible('#xferOutBtn') and pa.is_visible('#xferInBtn'), '設定（きせかえ）に「引き継ぎ」（出す・入れる）がある')
    note = pa.inner_text('#xferWebNote') if pa.locator('#xferWebNote').count() else ''
    ok('引き継ぎコード' in note and 'カレンダー' in note, '引き継ぎの短い説明がある', note)
    print('      説明：「%s」' % note)
    pa.locator('#skSecXfer').scroll_into_view_if_needed()
    shot(pa, 'kit_kyuppoke_xfer.png')
    pa.click('#xferOutBtn')
    pa.wait_for_function("()=>/^KQ2-/.test(document.getElementById('xferText').value)", timeout=15000)
    code = pa.input_value('#xferText')
    ok(code.startswith('KQ2-'), '引き継ぎコード（KQ2）が出る（%d 文字）' % len(code))
    warn = pa.inner_text('#xferWarn')
    ok('広告' not in warn, 'Web 版の注意書きにアプリだけの話（広告を消す）が出ない', warn)
    keys = pa.evaluate("async c=>{ const r=await __game.xfDecode(c); return r.ok?Object.keys(r.kv).sort():('ng:'+r.why); }", code) if pa.evaluate("typeof __game.xfDecode") == 'function' else None
    if keys is not None:
        ok(isinstance(keys, list) and SAVE_KEY in keys and CAL_KEY not in keys, 'コードに記録が入り、カレンダーの予定は入らない', keys)
    shot(pa, 'kit_kyuppoke_xfer_out.png')
    ok(not errA, '出す側 エラー 0', errA)
    ctxA.close()

    ctxB, pb, errB = open_page(b, 'local')   # 別のブラウザ環境（記録なし・カレンダーあり）
    cal_b = {'v': 1, 'events': [{'id': 'b1', 'date': '2026-12-20', 'title': 'Bのよてい', 'color': 'green'}]}
    pb.evaluate("v=>{ localStorage.setItem('%s', JSON.stringify(v)); }" % CAL_KEY, cal_b)
    pb.reload(wait_until='load'); pb.wait_for_function('()=>window.__game&&window.__game.G'); pb.wait_for_timeout(600)
    ok(not pb.evaluate("(__game.save().stages.n001||{}).best"), '入れる前の別の環境には記録がない')
    open_settings(pb)
    pb.click('#xferInBtn'); pb.wait_for_timeout(200)
    pb.fill('#xferText', code)
    pb.click('#xferRead')
    pb.wait_for_function("()=>!document.getElementById('edDialog').hidden", timeout=10000)
    body = pb.inner_text('#edDialog')
    ok('上書き' in body and '1面まで' in body, '読みこむと「この記録で上書きしますか？」（1面まで）', body)
    with pb.expect_navigation(wait_until='load', timeout=15000):
        pb.locator('#edDlgBtns button', has_text='上書きする').click()
    pb.wait_for_function('()=>window.__game&&window.__game.G'); pb.wait_for_timeout(700)
    ok(pb.evaluate("(__game.save().stages.n001||{}).best") == best, '別の環境に記録が移る（1面のベスト %s 打）' % best)
    calb = pb.evaluate("()=>localStorage.getItem('%s')" % CAL_KEY)
    ok(calb and 'Bのよてい' in calb and 'Aのよてい' not in calb, '入れた側のカレンダーの予定はそのまま（Aの予定は来ない）', calb)
    pb.reload(wait_until='load'); pb.wait_for_function('()=>window.__game&&window.__game.G'); pb.wait_for_timeout(600)
    ok(pb.evaluate("(__game.save().stages.n001||{}).best") == best, '移した記録は再読みこみでも残る')
    open_settings(pb)
    pb.click('#xferInBtn'); pb.wait_for_timeout(200); pb.fill('#xferText', code); pb.click('#xferRead'); pb.wait_for_timeout(1500)
    ok('もう使いました' in pb.inner_text('#xferErr'), '同じコードは2回使えない', pb.inner_text('#xferErr'))
    pb.fill('#xferText', code[:-6] + ('AAAAAA' if not code.endswith('AAAAAA') else 'BBBBBB')); pb.click('#xferRead'); pb.wait_for_timeout(1500)
    ok('ちがいます' in pb.inner_text('#xferErr'), 'こわれたコードは読めない', pb.inner_text('#xferErr'))
    ok(not errB, '入れる側 エラー 0', errB)
    ctxB.close()

    # ---------------- A：claude.ai のページ用（--artifact）で出したコードを Web 版で入れる ----------------
    print('[前のページ（--artifact で作った1ファイル）→ Web 版]')
    import subprocess, tempfile
    art = pathlib.Path(tempfile.gettempdir()) / 'kyuppoke_artifact_xfer.html'
    old_src = pathlib.Path('/home/claude/ichinyan-bowl.html')   # 第3.70版（claude.ai のページ）のもと
    if not old_src.is_file():   # 第3.72版：もとが無い環境（team が無くなった）では、第3.70版の index.html（コミット ca9a632）から tools/unwrap_web.py で取りだす
        i370 = pathlib.Path(tempfile.gettempdir()) / 'kyuppoke_i370.html'
        i370.write_bytes(subprocess.run(['git', '-C', str(REPO), 'show', 'ca9a632:index.html'], check=True, capture_output=True).stdout)
        old_src = pathlib.Path(tempfile.gettempdir()) / 'kyuppoke_u370.html'
        subprocess.run([sys.executable, str(REPO / 'tools' / 'unwrap_web.py'), str(i370), str(old_src)], check=True, stdout=subprocess.DEVNULL)
    subprocess.run([sys.executable, str(REPO / 'tools' / 'build_web.py'), '--artifact', str(old_src), str(art)], check=True, stdout=subprocess.DEVNULL)
    wrapped = '<!doctype html><html><head><meta charset="utf-8"></head><body>' + art.read_text(encoding='utf-8') + '</body></html>'
    ctxO = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True, locale='ja-JP', timezone_id='Asia/Tokyo')
    ctxO.route('https://fonts.googleapis.com/**', fonts)
    ctxO.route('https://art.local/**', lambda r: r.fulfill(status=200, content_type='text/html; charset=utf-8', body=wrapped))
    po = ctxO.new_page(); errO = []
    po.on('pageerror', lambda e: errO.append(str(e)))
    po.add_init_script("""try{ if(!sessionStorage.getItem('__o')){ localStorage.setItem('%s', JSON.stringify({stages:{n001:{best:1,hio:true,bestScore:500,rev:1},n002:{best:2,hio:false,bestScore:300,rev:1},n022:{best:2,hio:false,bestScore:400,rev:3},b09:{best:2,hio:false,bestScore:410,rev:2}},sc:2})); localStorage.setItem('%s', JSON.stringify({v:1,events:[{id:'o1',date:'2026-12-25',title:'前のページの予定',color:'red'}]})); sessionStorage.setItem('__o','1'); } }catch(e){}""" % (SAVE_KEY, CAL_KEY))
    po.goto('https://art.local/'); po.wait_for_function('()=>window.__game&&window.__game.G'); po.wait_for_timeout(600)
    ok(not po.evaluate("document.querySelector('.kyb-bar')") and not po.evaluate("document.getElementById('other-games-slot')"), '前のページ用は 帯・空き場所なし（引き継ぎだけ）')
    open_settings(po)
    ok(po.locator('#xferOutBtn').count() == 1, '前のページ用：設定に「引き継ぎコードを出す」がある')
    po.click('#xferOutBtn'); po.wait_for_function("()=>/^KQ2-/.test(document.getElementById('xferText').value)", timeout=15000)
    code_o = po.input_value('#xferText')
    ok(code_o.startswith('KQ2-'), '前のページ用：コード（KQ2）が出る')
    ok(not errO, '前のページ用 エラー 0', errO)
    ctxO.close()
    ctxP, pp, errP = open_page(b, 'local')
    open_settings(pp); pp.click('#xferInBtn'); pp.wait_for_timeout(200); pp.fill('#xferText', code_o); pp.click('#xferRead')
    pp.wait_for_function("()=>!document.getElementById('edDialog').hidden", timeout=10000)
    with pp.expect_navigation(wait_until='load', timeout=15000):
        pp.locator('#edDlgBtns button', has_text='上書きする').click()
    pp.wait_for_function('()=>window.__game&&window.__game.G'); pp.wait_for_timeout(600)
    # 第3.75版：1〜20面は作りなおした（rev 10）。前のページ（第3.70版）の 1面・2面の記録は「クリア済み」として移り、ベストは新しく始まる。
    #   前のベストは ichinyan-bowl-arch-s20-v375 に残る。作りなおしていない面（ボス b09。第3.80版で 81〜100面も作りなおしたので、例は 81面からボスに変えた）のベストはそのまま移る（くわしくは test_web_stages20.py）。第3.77版：22面は作りなおした（rev 11・控えは ichinyan-bowl-arch-s40-v377）。第3.84版：22面をまた作りなおした（rev 18。前のベストは v377 の控えにも残る）
    st = pp.evaluate("(()=>{const s=__game.save().stages, a=JSON.parse(localStorage.getItem('ichinyan-bowl-arch-s20-v375')||'{}').stages||{}; const a7=JSON.parse(localStorage.getItem('ichinyan-bowl-arch-s40-v377')||'{}').stages||{}; return [ s.n001, s.n002, (s.b09||{}).best, (a.n001||{}).best, (a.n002||{}).best, (s.n022||{}).best, (s.n022||{}).rev, (a7.n022||{}).best ];})()")
    ok(st[0] == {'best': None, 'hio': False, 'bestScore': None, 'rev': 10} and st[1] == {'best': None, 'hio': False, 'bestScore': None, 'rev': 10} and st[2] == 2 and st[3:] == [1, 2, None, 18, 2],
       '前のページの記録が Web 版に移る（1面・2面はクリア済み＝ベストは新しく・前のベストは控えに残る／ボス b09 のベストはそのまま／第3.77版で作りなおした22面は新しく・前のベストは控えに）', st)
    ok('前のページの予定' not in (pp.evaluate("()=>localStorage.getItem('%s')" % CAL_KEY) or ''), '前のページのカレンダーの予定は移らない')
    ok(not errP, 'Web 版（入れる側）エラー 0', errP)
    ctxP.close()

    # ---------------- T：?tutorial=1 ----------------
    print('[?tutorial=1]')
    for mode in ('local', 'off'):
        for seen in (False, True):
            ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2 if SHOTS else 1, has_touch=True, is_mobile=True, locale='ja-JP', timezone_id='Asia/Tokyo')
            ctx.route('https://fonts.googleapis.com/**', fonts)
            ctx.route(KIT.PATTERN, (lambda r: r.abort()) if mode == 'off' else KIT._sync_handler)
            if seen:
                ctx.add_init_script("try{ if(!sessionStorage.getItem('__s')){ localStorage.setItem('ichinyan-bowl-tut', JSON.stringify({roll:1,fly:1,spin:1,curve:1,gauge:1})); sessionStorage.setItem('__s','1'); } }catch(e){}")
            ctx, pg, errs = open_page(b, mode, query='?tutorial=1', ctx=ctx)
            tag = '?tutorial=1（キット%s・お手本を%s）' % ('あり' if mode == 'local' else 'なし', '見たことあり' if seen else 'はじめて')
            try:
                pg.wait_for_function("()=>!document.getElementById('tutCard').hidden", timeout=15000)
            except Exception:
                pass
            st = pg.evaluate("({s:__game.G.screen==='replay'?'play':__game.G.screen, id:__game.G.stage&&__game.G.stage.id, tut:!document.getElementById('tutCard').hidden, title:document.getElementById('tutTitle').textContent})")
            ok(st['s'] == 'play' and st['id'] == 'n001' and st['tut'], tag + ' → オープニングをとばして 1面の お手本が出る', st)
            if mode == 'local':
                try: pg.wait_for_selector('.kyb-say.kyb-show', timeout=4000)
                except Exception: pass
                said = pg.locator('.kyb-say.kyb-show').count() == 1
                ok(said, tag + ' キュッポの一言', '')
                if said and not seen: print('      キュッポ：「%s」' % pg.locator('.kyb-say').inner_text())
                if not seen: shot(pg, 'kit_kyuppoke_tutorial.png')
            ok(not errs, tag + ' エラー 0', errs)
            ctx.close()
    ctx, pg, errs = open_page(b, 'local')
    pg.wait_for_timeout(800)
    ok(pg.evaluate("__game.G.screen") == 'title', '?tutorial=1 が無いときは ふだんどおりタイトル（オープニング）から')
    ctx.close()

    # ---------------- O：キットが読めないとき ----------------
    print('[キットが読めないとき]')
    for (w, h) in [(390, 844), (320, 568)]:
        ctx, pg, errs = open_page(b, 'off', w=w, h=h)
        to_home(pg); close_pops(pg)
        ok(pg.locator('.kyb-bar,.kyb-stamp').count() == 0, '%d 帯・刻印は出ない（何も壊れない）' % w)
        ok(pg.evaluate("document.getElementById('other-games-slot').getBoundingClientRect().height") < 1, '%d 空き場所は高さ0（すき間が空かない）' % w)
        if w == 390:
            pg.click('#playBtn')
            pg.wait_for_function("()=>{ const g=__game,G=g.G; return (G.screen==='play' && g.canAim()) || G.screen==='replay'; }", timeout=15000)
            ok(pg.evaluate("__game.G.screen") in ('play', 'replay'), 'キットなしでも 1面を始められる')
        ok(not errs, '%d キットなし エラー 0' % w, errs)
        ctx.close()

    # ---------------- H：引き継ぎの一言（1回だけ）。第3.73版：1面のお手本に重ねないよう、1面をクリアしてホームにもどったときに出す ----------------
    print('[引き継ぎの一言]')
    ctx, pg, errs = open_page(b, 'local')
    to_home(pg); close_pops(pg); pg.wait_for_timeout(2500)
    ok(pg.locator('.kyb-say.kyb-show').count() == 0, '記録なしの初めてのホームでは出さない（お手本に重ねない）')
    pg.evaluate("()=>{ const s=JSON.parse(localStorage.getItem('%s')||'{}'); s.stages=s.stages||{}; s.stages.n001={best:2,hio:false,bestScore:100,rev:10}; localStorage.setItem('%s', JSON.stringify(s)); }" % (SAVE_KEY, SAVE_KEY))
    pg.reload(wait_until='load'); pg.wait_for_function('()=>window.__game&&window.__game.G'); pg.wait_for_timeout(500)
    to_home(pg); close_pops(pg)
    try: pg.wait_for_selector('.kyb-say.kyb-show', timeout=5000)
    except Exception: pass
    said = pg.locator('.kyb-say.kyb-show').count() == 1
    ok(said, '1面をクリアしたあとのホームでキュッポの一言')
    if said:
        print('      キュッポ：「%s」' % pg.locator('.kyb-say').inner_text())
        bad = pg.evaluate("""()=>{ const s=document.querySelector('.kyb-say').getBoundingClientRect(); const r=[]; for (const id of ['setBtn','playBtn']) { const q=document.getElementById(id).getBoundingClientRect(); if (q.left<s.right&&q.right>s.left&&q.top<s.bottom&&q.bottom>s.top) r.push(id); } return r; }""")
        ok(not bad, '一言がホームの大きなボタン（きせかえ・プレイ）に重ならない', bad)
        shot(pg, 'kit_kyuppoke_hello.png')
    pg.wait_for_timeout(6500)
    pg.reload(wait_until='load'); pg.wait_for_function('()=>window.__game&&window.__game.G'); pg.wait_for_timeout(500)
    to_home(pg); close_pops(pg); pg.wait_for_timeout(2500)
    ok(pg.locator('.kyb-say.kyb-show').count() == 0, '2回目のホームでは出ない')
    ok(not errs, '一言 エラー 0', errs)
    ctx.close()

    # ---------------- manifest・アイコン ----------------
    print('[ホーム画面用]')
    ctx, pg, errs = open_page(b, 'local')
    man = pg.evaluate("async()=>{ const l=document.querySelector('link[rel=manifest]'); const r=await fetch(l.href); return await r.json(); }")
    ok(man.get('name') == 'キュッポのころりんポケット' and man.get('short_name') == 'キュッポケ', 'manifest の名前・短い名前', man)
    ok(man.get('display') in ('standalone', 'fullscreen') and man.get('start_url') == './', 'manifest：全画面（standalone）・start_url ./')
    sizes = pg.evaluate("""async()=>{ const out={}; for (const n of [180,192,512]) { const r=await fetch('icons/icon-'+n+'.png'); const b=await createImageBitmap(await r.blob()); out[n]=[b.width,b.height]; } return out; }""")
    ok(all(sizes[str(n)] == [n, n] for n in (180, 192, 512)), 'アイコン 180・192・512', sizes)
    metas = pg.evaluate("""()=>({ apple: document.querySelector('link[rel=apple-touch-icon]').getAttribute('href'), cap: (document.querySelector('meta[name=apple-mobile-web-app-capable]')||{}).content,
      vp: document.querySelector('meta[name=viewport]').content, kg: (document.querySelector('meta[name=kyuppo-game]')||{}).content, mode: document.compatMode })""")
    ok(metas['apple'] == 'icons/icon-180.png' and metas['cap'] == 'yes' and 'viewport-fit=cover' in metas['vp'] and metas['kg'] == 'kyuppoke', '全画面の meta・apple-touch-icon・viewport-fit=cover・kyuppo-game', metas)
    ok(metas['mode'] == 'CSS1Compat', '標準モード（<!doctype html>）', metas['mode'])
    ok(not errs, 'エラー 0', errs)
    ctx.close()
    b.close()

print('\n%s（NG %d）' % ('ぜんぶ OK' if not fails else 'NG あり', len(fails)))
for f in fails: print('  NG:', f)
sys.exit(1 if fails else 0)
