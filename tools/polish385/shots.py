"""キュッポケ 磨き（第3.85版）の前後：/home/claude/polish_srv/{before,after} → /home/claude/kyuppoke/shots/polish/<name>_<ver>.png ＋ contact_sheet.png
使い方: python3 shots.py [before] [after]"""
import functools, http.server, socketserver, sys, threading, pathlib
sys.path.insert(0, '/home/claude/kyuppoke/tests')
import kyuppo_kit_pw as KIT
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont
ROOT = '/home/claude/polish_srv'
OUT = pathlib.Path('/home/claude/kyuppoke/shots/polish'); OUT.mkdir(parents=True, exist_ok=True)
VERS = sys.argv[1:] or ['before', 'after']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=ROOT)); srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
PORT = srv.server_address[1]
def pops(pg):
    pg.evaluate("()=>{ for (const id of ['lbPop','pbPop','gdGift','shibaTut']) { const e=document.getElementById(id); if (e) e.hidden=true; } try{ __game.closeShibaTut(); }catch(e){} }")
def ready(pg):
    pg.wait_for_function("()=>{ const g=__game,G=g.G; return G.screen==='play' && G.phase!=='intro' && !(g.TR&&g.TR.on) && g.canAim(); }", timeout=20000); pg.wait_for_timeout(600)
def snap(pg, name, ver): pg.screenshot(path=str(OUT / ('%s_%s.png' % (name, ver))))
def route_shot(pg):
    pg.evaluate("()=>{ const g=__game,G=g.G, rt=g.HIO_ROUTES[G.stage.id], a=rt.a*Math.PI/180; g.shoot({x:Math.cos(a),y:Math.sin(a)}, rt.p, g.routeOpts(rt.c)); }")
with sync_playwright() as p:
    b = p.chromium.launch()
    for ver in VERS:
        ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, has_touch=True, is_mobile=True, locale='ja-JP', timezone_id='Asia/Tokyo')
        ctx.route('https://fonts.googleapis.com/**', lambda r: r.fulfill(status=200, content_type='text/css', body=''))
        ctx.route('https://fonts.gstatic.com/**', lambda r: r.fulfill(status=404, body=''))
        ctx.route(KIT.PATTERN, KIT._sync_handler)
        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('http://127.0.0.1:%d/%s/' % (PORT, ver), wait_until='load')
        pg.wait_for_function('()=>window.__game&&window.__game.G', timeout=20000)
        pg.evaluate("()=>{ try{ __game.setSound(false); __game.setBgm(false); }catch(e){} try{ opStop(); }catch(e){} }")
        pg.wait_for_timeout(1500); snap(pg, '1_title', ver)
        pg.mouse.click(195, 300)
        pg.wait_for_function("()=>__game.G.screen==='home'", timeout=8000); pg.wait_for_timeout(500); pops(pg); pg.wait_for_timeout(300)
        snap(pg, '2_home', ver)
        pg.evaluate("()=>__game.loadCourse(0)"); ready(pg); pops(pg); pg.wait_for_timeout(300); snap(pg, '3_play', ver)
        # 引っぱっている間（キュッポの顔）
        bx = pg.evaluate("()=>{ const g=__game,G=g.G,p=g.proj(G.ball.x,G.ball.y,G.ball.z||0), r=document.getElementById('game').getBoundingClientRect(); return [r.left+p.x, r.top+p.y]; }")
        if bx:
            pg.mouse.move(bx[0], bx[1]); pg.mouse.down(); pg.mouse.move(bx[0], bx[1] + 60, steps=6); pg.wait_for_timeout(400); snap(pg, '4_pull', ver); pg.mouse.move(bx[0], bx[1], steps=4); pg.mouse.up(); pg.wait_for_timeout(300)
        if ver == 'after':
            url = pg.evaluate('''()=>{ const cv=document.createElement('canvas'); cv.width=1500; cv.height=430; const c=cv.getContext('2d'); c.fillStyle='#1b1838'; c.fillRect(0,0,1500,430);
              const F=[['normal',{}],['smile',{happy:true}],['excited',{}],['worried',{}],['sad',{}],['surprised',{}],['focused',{}],['proud',{}],['yawn',{yawnK:1}],['wink',{}]];
              c.font='bold 22px sans-serif'; c.textAlign='center'; c.fillStyle='#fff';
              F.forEach(([f,o],i)=>{ const x=75+i*150; c.save(); c.translate(x,150); __game.drawKyuppo(c,60,0,Object.assign({feet:true,face:f},o)); c.restore(); c.save(); c.translate(x,320); __game.drawKyuppo(c,16,0,Object.assign({feet:true,face:f},o)); c.restore(); c.fillText(f,x,395); });
              c.fillText('↑ 大きさ 60（ニッコリ・クリア）／ 下：遊ぶ画面の大きさ 16',750,425); return cv.toDataURL('image/png'); }''')
            import base64; (OUT / '7_faces_after.png').write_bytes(base64.b64decode(url.split(',')[1]))
        pg.evaluate("()=>__game.playBoss(0)"); ready(pg); pops(pg); pg.wait_for_timeout(300); snap(pg, '5_boss', ver)
        pg.evaluate("()=>__game.loadCourse(0)"); ready(pg); route_shot(pg)
        pg.wait_for_function("()=>__game.G.screen==='clear'", timeout=30000); pg.wait_for_timeout(1800); snap(pg, '6_result', ver)
        print(ver, 'errors', errs); ctx.close()
    b.close()
names = sorted({f.name.rsplit('_', 1)[0] for f in OUT.glob('*_*.png') if not f.name.startswith('contact')})
TW = 300
font = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', 20)
COLS = 3; cellw = TW * 2 + 30; rowsH = []
rows = []
for n in names:
    ims = []
    for v in ('before', 'after'):
        f = OUT / ('%s_%s.png' % (n, v))
        if f.exists():
            im = Image.open(f).convert('RGB'); im = im.resize((TW, int(im.height * TW / im.width))); ims.append((v, im))
    rows.append((n, ims))
lay = []; H = 0
for k in range(0, len(rows), COLS):
    chunk = rows[k:k + COLS]; hh = max(max(im.height for _, im in ims) for _, ims in chunk) + 44
    lay.append((chunk, H, hh)); H += hh
sheet = Image.new('RGB', (cellw * COLS, H), (24, 24, 32)); d = ImageDraw.Draw(sheet)
for chunk, y, hh in lay:
    for c, (n, ims) in enumerate(chunk):
        x = c * cellw + 10
        d.text((x, y + 8), n, fill=(255, 220, 90), font=font)
        for j, (v, im) in enumerate(ims):
            xx = x + j * TW + j * 6
            sheet.paste(im, (xx, y + 38)); d.text((xx + 6, y + 40), v, fill=(255, 255, 255), font=font, stroke_width=2, stroke_fill=(0, 0, 0))
sheet.save(OUT / 'contact_sheet.png'); print('sheet', sheet.size)
