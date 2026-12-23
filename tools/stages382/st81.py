import sys
sys.path.insert(0, '/home/claude/kyuppoke/tools/stages375')
from stages20 import S
ST = {}
def D(n, name, rows, **kw):
    rows = [l for l in rows.strip('\n').split('\n')]
    rows = [(l.split(' ~ ')[0], l.split(' ~ ')[1] if ' ~ ' in l else '0') for l in rows]
    ST[n] = S(name, rows, **kw)
exec(open('/home/claude/s82/maps81.py', encoding='utf-8').read())
def st(n):
    pass
def st(n):
    s = ST[n]; return dict(map=s['map'], **({'h': s['h']} if s.get('h') else {}))
import json as _json
_CUR = _json.load(open('/home/claude/s82/cur.json', encoding='utf-8'))
for _k, _d in _CUR.items():
    if int(_k) not in ST: ST[int(_k)] = dict(name=_d['name'], map=_d['map'], **({'h': _d['h']} if _d.get('h') else {}))
