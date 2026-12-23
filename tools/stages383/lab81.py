import sys, json, time, pathlib, os
sys.path.insert(0, '/home/claude/s80')
import lab as L0
from playwright.sync_api import sync_playwright
PAGE = os.environ.get('PAGE', 's83/index382.html')
def open_page(pw, path=None, **kw):
    b, ctx, pg, errs = L0.open_page(pw, path or PAGE, **kw)
    pg.add_script_tag(content=open('/home/claude/audit380/aud.js').read())
    pg.add_script_tag(content=open('/home/claude/s83/gates.js').read())
    return b, ctx, pg, errs
