"""res_XX.json（finB.py の結果。XX は面の番号）から kyuppoke-src/stages379.json を作る。python3 gen379.py 61,62,...,80"""
import json, pathlib, sys, re
import finals
IDS = [int(x) for x in sys.argv[1].split(',')]
SRC = pathlib.Path('/home/claude/kyuppoke-src/ichinyan-bowl.v378.html').read_text(encoding='utf-8')
RANGES = ["61〜80", "41〜80", "21〜80", "1〜80"]
TX = {"t": [r + "面が新しくなりました" for r in RANGES], "p": ["ステージ " + r + " を作りなおしました。進み・コイン・きせかえは そのままです" for r in RANGES]}
EN = json.load(open('en.json', encoding='utf-8'))
for r in RANGES:
    EN[r + "面が新しくなりました"] = "Stages %s are all new" % r.replace('〜', '–')
    EN["ステージ " + r + " を作りなおしました。進み・コイン・きせかえは そのままです"] = "Stages %s have been rebuilt. Your progress, coins and skins are unchanged." % r.replace('〜', '–')
CH_PREF = json.load(open('chpref.json'))
def ch_ok(ch, s):
    k = ch[0]
    return (k in ('bank', 'curve', 'spin', 'fly', 'abil') and (s.get(k) or 0) > 0) or (k == 'tile' and (s.get('killTiles') or {}).get(ch[1])) or k == 'under' or (k == 'chain' and (s.get('maxChain') or 0) >= ch[1]) or (k == 'dry' and not s.get('water') and not s.get('ob') and not s.get('hurt'))
out = []
for n in sorted(IDS):
    r = json.load(open('res_%02d.json' % n)); assert r['hio'], n
    sid = finals.POS2ID.get(n, 'n%03d' % n); i0 = SRC.index('  { id: "%s", name:' % sid); head = SRC[i0:SRC.index('map: [', i0)]
    ne = sum(c in 'rctkfgjzp' for row in r['map'] for c in row)
    ch = next(c for c in [list(x) for x in CH_PREF.get(str(n), [])] + [['chain', ne - 1], ['chain', 2], ['under', 2]] if ch_ok(c, r['chs']))
    d = dict(id=sid, pos=n, name=r['name'], par=2, rev=13, hio=[round(r['rate'] * 0.6, 2), round(r['rate'] * 1.6 + 0.05, 2)], minRegion=max(3, int(r['region'] * 0.6)), map=r['map'])
    for k in ('newGimmick', 'needAbil'):
        m = re.search(k + r': "(\w+)"', head)
        if m: d[k] = m.group(1)
    if r.get('h'): d['h'] = r['h']
    d['route'] = dict(a=r['a'], p=r['p'], c=r['c'], pts=r['pts'])
    if r.get('ab') is not None: d['route'].update(abk=d['needAbil'], abp=r['abp'])
    d['ch'] = ch
    assert r['name'] in EN, r['name']
    d['stats'] = {k: r.get(k) for k in ('opt', 'ab', 'rate', 'hits', 'nclus', 'region', 'awin', 'pwin', 'twin', 'bot_clear', 'bot_n', 'bot_avg', 'bot_strokes', 'route_sigs', 'route_first', 'routes2', 'hio_routes')}
    out.append(d)
names = set(d['name'] for d in out)
data = dict(stages=out, en={k: v for k, v in EN.items() if k in names or '新しく' in k or '作りなおしました' in k}, tx=TX)
for p in ('/home/claude/kyuppoke-src/stages379.json', '/home/claude/kyuppoke/tests/stages379.json', '/home/claude/s80/stages379.json'):
    pathlib.Path(p).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
for d in out: print(d['pos'], d['id'], d['name'], d['route']['a'], d['route']['p'], d['ch'], d['hio'], d['minRegion'], d['stats']['route_sigs'], d['stats']['route_first'], 'bot', d['stats']['bot_strokes'])
