import functools, http.server, socketserver, threading, sys, json, pathlib, time
sys.path.insert(0, '/home/claude/kyuppoke/tests')
import kyuppo_kit_pw as KIT
from playwright.sync_api import sync_playwright
SERVE = pathlib.Path('/home/claude')
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(socketserver.ThreadingTCPServer):
    allow_reuse_address = True; daemon_threads = True
def serve():
    srv = TS(('127.0.0.1', 0), functools.partial(Q, directory=str(SERVE)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return 'http://127.0.0.1:%d/' % srv.server_address[1]
def open_page(pw, path='kyuppoke/index.html', w=390, h=844, dsf=1, init=None, base=None):
    base = base or serve()
    b = pw.chromium.launch()
    ctx = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=dsf, has_touch=True, is_mobile=True, locale='ja-JP', timezone_id='Asia/Tokyo')
    ctx.route('https://fonts.googleapis.com/**', lambda r: r.fulfill(status=200, content_type='text/css', body=''))
    ctx.route('https://fonts.gstatic.com/**', lambda r: r.fulfill(status=404, body=''))
    ctx.route(KIT.PATTERN, KIT._sync_handler)
    if init: ctx.add_init_script(init)
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(base + path, wait_until='load')
    pg.wait_for_function('()=>window.__game&&window.__game.G', timeout=30000)
    pg.wait_for_timeout(500)
    pg.evaluate("()=>{ try{ __game.setSound(false); __game.setBgm(false); }catch(e){} }")
    pg.add_script_tag(content=pathlib.Path('/home/claude/s40b/lab.js').read_text())
    return b, ctx, pg, errs
