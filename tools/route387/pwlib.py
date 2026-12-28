"""route387 の道具：アプリのまね（製品モード＝ECO あり）でページを開く。tests/test_web_route.py と同じやり方"""
import functools, http.server, os, pathlib, socketserver, sys, threading
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'tests'))
import kyuppo_kit_pw as KIT
REPO = pathlib.Path(__file__).resolve().parents[2]
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store'); super().end_headers()
def serve(root=None):
    root = pathlib.Path(root or REPO)
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(root.parent)))
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return 'http://127.0.0.1:%d/%s/' % (srv.server_address[1], root.name)
APP_STUB = """(()=>{ const ls=localStorage; window.__kyuDevOpen=true;
  window.__kyuApp={ native:true, store:{ keys(){ const a=[]; for(let i=0;i<ls.length;i++) a.push(ls.key(i)); return a; }, getItem:k=>ls.getItem(k), setItem:(k,v)=>ls.setItem(k,v), removeItem:k=>ls.removeItem(k), flush:()=>Promise.resolve() } }; })();"""
# 広告のまね：window.__adMode = 'ok' | 'skip' | 'load' | 'slow'
ADS_STUB = """(()=>{ const A=window.__kyuApp; if(!A) return; window.__adMode='ok'; window.__adCalls=0;
  A.ads={ ok:()=>true, start:()=>Promise.resolve({inited:true}), inter:()=>Promise.resolve({shown:false}),
    reward:()=>{ window.__adCalls++; const m=window.__adMode; return new Promise(r=>setTimeout(()=>r(m==='ok'||m==='slow'?{shown:true,rewarded:true}:m==='skip'?{shown:true,rewarded:false}:{shown:false}), m==='slow'?1500:50)); } }; })();"""
def seed(n_clear=10, extra=''):
    ids = ["n%03d" % (i + 1) for i in range(n_clear)]
    return """(()=>{ try{ if(sessionStorage.getItem('__seed')) return; sessionStorage.setItem('__seed','1'); if(localStorage.getItem('ichinyan-bowl-save-v3')) return;
  const st={}; %r.forEach(id=>st[id]={best:2,hio:false,bestScore:500,rev:10});
  localStorage.setItem('ichinyan-bowl-save-v3', JSON.stringify({stages:st,sc:2,pm:1700000000000}));
  localStorage.setItem('ichinyan-bowl-tut', JSON.stringify({roll:1,fly:1,spin:1,curve:1,gauge:1})); %s
}catch(e){} })();""" % (ids, extra)
def new_page(b, base, app=True, ads=True, seed_js=None, w=390, h=844, init=None):
    ctx = b.new_context(viewport={'width': w, 'height': h}, has_touch=True, is_mobile=True, locale='ja-JP', timezone_id='Asia/Tokyo', device_scale_factor=2)
    ctx.route('https://fonts.googleapis.com/**', lambda r: r.fulfill(status=200, content_type='text/css', body=''))
    ctx.route('https://fonts.gstatic.com/**', lambda r: r.fulfill(status=404, body=''))
    ctx.route(KIT.PATTERN, KIT._sync_handler)
    if seed_js is not False: ctx.add_init_script(seed_js or seed())
    if init: ctx.add_init_script(init)
    if app: ctx.add_init_script(APP_STUB)
    if app and ads: ctx.add_init_script(ADS_STUB)
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.goto(base, wait_until='load')
    pg.wait_for_function('()=>window.__game&&window.__game.G', timeout=30000); pg.wait_for_timeout(500)
    pg.evaluate("()=>{ try{ __game.setSound(false); __game.setBgm(false); }catch(e){} }")
    return ctx, pg, errs
def close_pops(pg):
    pg.evaluate("""()=>{ for (const id of ['lbPop','pbPop','gdGift','tutCard','shibaTut']) { const e=document.getElementById(id); if (e) e.hidden=true; }
      try{ __game.closeShibaTut(); }catch(e){} try{ __game.closeZoomTut&&__game.closeZoomTut(); }catch(e){} try{ if(__game.SPOT.on) __game.spotEnd('later'); }catch(e){} }""")
def start(pg, i, keep_tut=False):
    pg.evaluate("(i)=>{ __game.goHome(); __game.playCourse(i); }", i)
    for k in range(100):
        if not keep_tut: close_pops(pg)
        st = pg.evaluate("()=>{ const g=__game,G=g.G; if (G.screen==='replay') { g.stopReplay(); return 0; } return G.screen==='play' && G.phase!=='intro' && !(g.TR&&g.TR.on) && g.canAim(); }")
        if st: break
        pg.wait_for_timeout(200)
    if not keep_tut: close_pops(pg)
    pg.wait_for_timeout(200)
