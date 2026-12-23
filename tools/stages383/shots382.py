# 第3.81版：作りなおした面の 前と後（ルート表示つき）→ kyuppoke/shots/fix382/。shots381.py [前の版の git ref]
import sys, pathlib, subprocess, json
sys.path.insert(0, '/home/claude/s80')
import lab as L0
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont
OUT = pathlib.Path('/home/claude/kyuppoke/shots/fix382'); OUT.mkdir(parents=True, exist_ok=True)
NEW = json.load(open('/home/claude/kyuppoke/tests/stages382.json'))['stages']
OLDREF = sys.argv[1] if len(sys.argv) > 1 else 'f8bef7c'   # 第3.80版
def grab(pg, i, path):
    pg.evaluate("(i)=>{ const g=__game,G=g.G; G.screen='home'; g.loadCourse(i); let n=0; while(G.phase==='intro'&&n<1000){ g.update(1/60); n++; } for(let k=0;k<90;k++) g.update(1/60); try{ g.setShowRoute(true); }catch(e){} }", i)
    pg.wait_for_timeout(350); pg.screenshot(path=str(path))
def font(sz):
    for f in ['/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', '/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc', '/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf']:
        if pathlib.Path(f).exists(): return ImageFont.truetype(f, sz)
    return ImageFont.load_default()
INIT = "try{ window.__kyuDevOpen = true; }catch(e){}"
with sync_playwright() as pw:
    base = L0.serve()
    b, ctx, pg, errs = L0.open_page(pw, 'kyuppoke/index.html', base=base, init=INIT)
    for d in NEW: grab(pg, d['pos'] - 1, OUT / ('new_%03d.png' % d['pos']))
    b.close()
    old = pathlib.Path('/home/claude/s83/old_index.html'); old.write_bytes(subprocess.run(['git', '-C', '/home/claude/kyuppoke', 'show', OLDREF + ':index.html'], check=True, capture_output=True).stdout)
    b, ctx, pg, errs = L0.open_page(pw, 's82/old_index.html', base=base, init=INIT)
    for d in NEW: grab(pg, d['pos'] - 1, OUT / ('old_%03d.png' % d['pos']))
    b.close()
W, H = 390, 844; f = font(18)
for d in NEW:
    n = d['pos']; ba = Image.new('RGB', (W * 2 + 20, H + 50), '#222'); dr = ImageDraw.Draw(ba)
    ba.paste(Image.open(OUT / ('old_%03d.png' % n)).convert('RGB'), (0, 50)); ba.paste(Image.open(OUT / ('new_%03d.png' % n)).convert('RGB'), (W + 20, 50))
    dr.text((8, 8), '前 %d面 %s' % (n, d.get('old_name', d['name'])), fill='#fff', font=f); dr.text((W + 28, 8), '後 %d面 %s' % (n, d['name']), fill='#ffe066', font=f)
    ba.save(OUT / ('before_after_%d.png' % n)); (OUT / ('old_%03d.png' % n)).unlink()
k = len(NEW); cols = min(5, k); rows = (k + cols - 1) // cols
sheet = Image.new('RGB', (W * cols, (H + 44) * rows), '#222'); dr = ImageDraw.Draw(sheet)
for q, d in enumerate(NEW):
    im = Image.open(OUT / ('new_%03d.png' % d['pos'])).convert('RGB'); x, y = (q % cols) * W, (q // cols) * (H + 44)
    sheet.paste(im, (x, y + 44)); dr.text((x + 8, y + 8), '%d %s' % (d['pos'], d['name']), fill='#ffe066', font=f)
sheet.save(OUT / 'contact_sheet_fix382.png')
for d in NEW: (OUT / ('new_%03d.png' % d['pos'])).unlink()
print('ok', sorted(p.name for p in OUT.iterdir()))
