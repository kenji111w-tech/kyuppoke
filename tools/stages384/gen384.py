"""res81/res_NN.json（fin81.py の結果。NN は面の番号）から kyuppoke-src/stages384.json を作る。python3 gen384.py 80,100,..."""
import json, pathlib, sys, re
sys.path.insert(0, '/home/claude/s80')
import finals81
IDS = [int(x) for x in sys.argv[1].split(',')]
SRC = pathlib.Path('/home/claude/kyuppoke-src/ichinyan-bowl.v383.html').read_text(encoding='utf-8')
ALL = json.load(open('/home/claude/audit380/all.json'))
TX = {"t": "いくつかの面が新しくなりました", "p": "「まっすぐ打つだけ」で入っていた面を作りなおしました。進み・コイン・きせかえは そのままです"}
EN = {TX['t']: "Some stages are new", TX['p']: "Stages that could be cleared with just a straight shot have been rebuilt. Your progress, coins and skins are unchanged."}
EN_NAMES = json.load(open('/home/claude/s84/en81.json', encoding='utf-8'))
CH_PREF = json.load(open('/home/claude/s84/chpref384.json'))
def ch_ok(ch, s):
    k = ch[0]
    return (k in ('bank', 'curve', 'spin', 'fly', 'abil') and (s.get(k) or 0) > 0) or (k == 'tile' and (s.get('killTiles') or {}).get(ch[1])) or k == 'under' or (k == 'chain' and (s.get('maxChain') or 0) >= ch[1]) or (k == 'dry' and not s.get('water') and not s.get('ob') and not s.get('hurt'))
out = []
for n in sorted(IDS):
    r = json.load(open('res81/res_%02d.json' % n)); assert r['hio'], n
    sid = finals81.POS2ID.get(n, 'n%03d' % n); i0 = SRC.index('  { id: "%s", name:' % sid); head = SRC[i0:SRC.index('map: [', i0)]
    old = ALL['stages'][n - 1]; assert old['id'] == sid, (n, sid, old['id'])
    old = dict(old, name=re.search(r'name: "([^"]*)"', head).group(1))
    ne = sum(c in 'rctkfgjzp' for row in r['map'] for c in row)
    ch = next(c for c in [list(x) for x in CH_PREF.get(str(n), [])] + [list(ALL['ch'][sid])] + [['bank'], ['chain', ne - 1], ['chain', 2], ['under', 2]] if ch_ok(c, r['chs']))
    d = dict(id=sid, pos=n, name=r['name'], par=2, rev=18, hio=[round(r['rate'] * 0.6, 2), round(r['rate'] * 1.6 + 0.05, 2)], minRegion=max(3, int(r['region'] * 0.6)), map=r['map'])
    for k in ('newGimmick', 'needAbil'):
        m = re.search(k + r': "(\w+)"', head)
        if m: d[k] = m.group(1)
    if r.get('h'): d['h'] = r['h']
    d['route'] = dict(a=r['a'], p=r['p'], c=r['c'], pts=r['pts'])
    if r.get('ab') is not None: d['route'].update(abk=d['needAbil'], abp=r['abp'])
    d['ch'] = ch
    if r['name'] != old['name']: assert r['name'] in EN_NAMES, r['name']; EN[r['name']] = EN_NAMES[r['name']]
    d['old_name'] = old['name']
    d['old_rev'] = int(re.search(r'rev: (\d+)', head).group(1)); assert d['old_rev'] < 18, sid
    d['stats'] = {k: r.get(k) for k in ('opt', 'ab', 'rate', 'hits', 'nclus', 'region', 'awin', 'pwin', 'twin', 'bot_clear', 'bot_n', 'bot_avg', 'bot_strokes', 'bot_nosnack', 'route_sigs', 'route_first', 'routes2', 'hio_routes', 'nosnack_hio', 'gate')}
    out.append(d)
import os
AIM0 = json.load(open('/home/claude/s84/aim0_384.json')) if os.path.exists('/home/claude/s84/aim0_384.json') else {}
data = dict(stages=out, en=EN, tx=TX, aim0=AIM0, needabil=os.environ.get('NEEDABIL', '25:stone,26:jump,27:dash,43:kasa,89:stone'))
for p in ('/home/claude/kyuppoke-src/stages384.json', '/home/claude/kyuppoke/tests/stages384.json', '/home/claude/s84/stages384.json'):
    pathlib.Path(p).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
for d in out: print(d['pos'], d['id'], d['name'], d['route']['a'], d['route']['p'], d['ch'], d['hio'], d['minRegion'], d['stats']['route_first'], 'bot', d['stats']['bot_strokes'], d['stats']['gate'])
