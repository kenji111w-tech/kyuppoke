# 41〜60面の一覧と、前・後の見くらべ（3面）
import sys, pathlib, subprocess
from lab import *
from PIL import Image, ImageDraw, ImageFont
OUT = pathlib.Path('/home/claude/kyuppoke/shots/stages60'); OUT.mkdir(parents=True, exist_ok=True)
NEW = list(range(41, 61)); BA = (41, 53, 59)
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
    for n in range(41, 61): grab(pg, n - 1, OUT / ('new_%02d.png' % n))
    names = pg.evaluate("__game.STAGES.slice(40,60).map(s=>s.name)")
    b.close()
    old = pathlib.Path('/home/claude/s60/old_index.html'); old.write_bytes(subprocess.run(['git', '-C', '/home/claude/kyuppoke', 'show', 'HEAD:index.html'], check=True, capture_output=True).stdout)
    b, ctx, pg, errs = open_page(pw, path='s60/old_index.html', base=base, init=INIT)
    oldn = pg.evaluate("__game.STAGES.slice(40,60).map(s=>s.name)")
    for n in BA: grab(pg, n - 1, OUT / ('old_%02d.png' % n))
    b.close()
W, H = 390, 844; f = font(20)
sheet = Image.new('RGB', (W * 5, (H + 44) * 4), '#222'); d = ImageDraw.Draw(sheet)
for k, n in enumerate(range(41, 61)):
    im = Image.open(OUT / ('new_%02d.png' % n)).convert('RGB'); x, y = (k % 5) * W, (k // 5) * (H + 44)
    sheet.paste(im, (x, y + 44)); d.text((x + 8, y + 8), '%d %s%s' % (n, names[k], ''), fill='#ffe066' if n in NEW else '#bbb', font=f)
sheet.save(OUT / 'contact_sheet_41-60.png')
for n in BA:
    ba = Image.new('RGB', (W * 2 + 20, H + 50), '#222'); d = ImageDraw.Draw(ba)
    ba.paste(Image.open(OUT / ('old_%02d.png' % n)).convert('RGB'), (0, 50)); ba.paste(Image.open(OUT / ('new_%02d.png' % n)).convert('RGB'), (W + 20, 50))
    d.text((8, 8), '前 %d面 %s' % (n, oldn[n - 41]), fill='#fff', font=f); d.text((W + 28, 8), '後 %d面 %s' % (n, names[n - 41]), fill='#ffe066', font=f)
    ba.save(OUT / ('before_after_%02d.png' % n)); (OUT / ('old_%02d.png' % n)).unlink()
for n in range(41, 61): (OUT / ('new_%02d.png' % n)).unlink()
print('ok', sorted(p.name for p in OUT.iterdir()))
