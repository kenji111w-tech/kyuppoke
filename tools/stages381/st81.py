import sys
sys.path.insert(0, '/home/claude/kyuppoke/tools/stages375')
from stages20 import S
ST = {}
def D(n, name, rows, **kw):
    rows = [l for l in rows.strip('\n').split('\n')]
    rows = [(l.split(' ~ ')[0], l.split(' ~ ')[1] if ' ~ ' in l else '0') for l in rows]
    ST[n] = S(name, rows, **kw)
exec(open('/home/claude/s81/maps81.py', encoding='utf-8').read())
def st(n):
    s = ST[n]; return dict(map=s['map'], **({'h': s['h']} if s.get('h') else {}))
