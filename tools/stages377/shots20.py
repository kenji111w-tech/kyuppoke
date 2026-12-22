# 21〜40面の一覧と、前・後の見くらべ（3面）
import sys, pathlib, subprocess
from lab import *
from PIL import Image, ImageDraw, ImageFont
OUT = pathlib.Path('/home/claude/kyuppoke/shots/stages40b'); OUT.mkdir(parents=True, exist_ok=True)
BA = (7, 11, 17, 19, 20)
def grab(pg, i, path):
    pg.evaluate("(i)=>{ const g=__game,G=g.G; G.screen='home'; g.loadCourse(i); let n=0; while(G.phase==='intro'&&n<1000){ g.update(1/60); n++; } for(let k=0;k<90;k++) g.update(1/60); try{ g.setShowRoute(true); }catch(e){} }", i)
    pg.wait_for_timeout(350); pg.screenshot(path=str(path))
def font(sz):
    for f in ['/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', '/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc', '/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf']:
        if pathlib.Path(f).exists(): return ImageFont.truetype(f, sz)
    return ImageFont.load_default()
INIT = "try{ window.__kyuDevOpen = true; }catch(e){}"
with sync_playwright() as pw:
    base = serve()
    b, ctx, pg, errs = open_page(pw, base=base, init=INIT)
    for n in BA: grab(pg, n - 1, OUT / ('new_%02d.png' % n))
    names = pg.evaluate("__game.STAGES.slice(0,20).map(s=>s.name)")
    b.close()
    old = pathlib.Path('/home/claude/s40b/old_index.html'); old.write_bytes(subprocess.run(['git', '-C', '/home/claude/kyuppoke', 'show', '8170039:index.html'], check=True, capture_output=True).stdout)
    b, ctx, pg, errs = open_page(pw, path='s40b/old_index.html', base=base, init=INIT)
    for n in BA: grab(pg, n - 1, OUT / ('old_%02d.png' % n))
    b.close()
W, H = 390, 844; f = font(20)
sheet = Image.new('RGB', (W * 5, (H + 44) * 2), '#222'); d = ImageDraw.Draw(sheet)
for k, n in enumerate(BA):
    for r, kind in enumerate(('old', 'new')):
        im = Image.open(OUT / ('%s_%02d.png' % (kind, n))).convert('RGB'); x, y = k * W, r * (H + 44)
        sheet.paste(im, (x, y + 44)); d.text((x + 8, y + 8), '%s %d %s' % ('前' if r == 0 else '後', n, names[n - 1]), fill='#bbb' if r == 0 else '#ffe066', font=f)
        (OUT / ('%s_%02d.png' % (kind, n))).unlink()
sheet.save(OUT / 'before_after_1-20_fixes.png'); print('ok')
