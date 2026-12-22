"""res_XX.json（finB.py の結果）から kyuppoke-src/stages377.json を作る。python3 gen377.py 22,23,..."""
import json, pathlib, sys, re
IDS = [int(x) for x in sys.argv[1].split(',')]
SRC = pathlib.Path('/home/claude/kyuppoke-src/ichinyan-bowl.v376.html').read_text(encoding='utf-8')
OLD376 = json.loads(pathlib.Path('/home/claude/kyuppoke-src/stages376.json').read_text(encoding='utf-8'))
INTRO = {19: "ワープは入った向きのまま出る。ななめに入れて加速床へ", 23: "コンベアは流れの向きへ押す。川をななめにわたろう"}   # ほかの「仕掛けが初めて出る面」の一言は前のまま
EN = {"トゲ床のすきま": "Gaps in the Spikes", "コンベアの川をわたれ": "Cross the Conveyor River", "風で池をひとっとび": "One Leap over the Pond on the Wind", "高台へポップコーン": "Popcorn to the High Ground", "砂と坂をラムネで": "Ramune over Sand and Slope",
  "かべで返して くぼみへ": "Bank It into the Hollow", "加速床の近道はがけっぷち": "The Boost Shortcut Runs along the Cliff", "池をまわるか こえるか": "Around the Pond or Over It", "矢印の帯とトゲ床": "Arrow Band and Spikes",
  "さかさコンベアをつっきれ": "Break Through the Backward Conveyor", "バンパーのピンボール台": "Bumper Pinball Table",
  "ワープは入った向きのまま出る。ななめに入れて加速床へ": "A warp keeps your direction. Enter at an angle and ride the boost", "コンベアは流れの向きへ押す。川をななめにわたろう": "Conveyors push along their flow. Cross the river at an angle",
  "21〜40面が新しくなりました": "Stages 21–40 are all new", "1〜40面が新しくなりました": "Stages 1–40 are all new",
  "ステージ 21〜40 を作りなおしました（7・11・17・19・20面も少し直しました）。進み・コイン・きせかえは そのままです": "Stages 21–40 have been rebuilt (7, 11, 17, 19 and 20 were also adjusted). Your progress, coins and skins are unchanged.",
  "ステージ 1〜40 を作りなおしました。進み・コイン・きせかえは そのままです": "Stages 1–40 have been rebuilt. Your progress, coins and skins are unchanged."}
CH_PREF = {11: [['tile', 'dash']], 17: [['tile', 'warp']], 7: [['spin']], 19: [['tile', 'dash']], 20: [['tile', 'tramp']], 22: [['dry']], 23: [['tile', 'conv']], 24: [['tile', 'air']], 25: [['abil']], 26: [['abil']], 27: [['abil']], 33: [['bank']], 35: [['tile', 'dash']], 36: [['bank'], ['dry']],
  37: [['tile', 'lawn']], 38: [['tile', 'conv']], 39: [['bank']], 40: [['chain', 3]]}
def ch_ok(ch, s):
    k = ch[0]
    return (k in ('bank', 'curve', 'spin', 'fly', 'abil') and (s.get(k) or 0) > 0) or (k == 'tile' and (s.get('killTiles') or {}).get(ch[1])) or k == 'under' or (k == 'chain' and (s.get('maxChain') or 0) >= ch[1]) or (k == 'dry' and not s.get('water') and not s.get('ob') and not s.get('hurt'))
out = []
for n in sorted(IDS):
    r = json.load(open('res_%02d.json' % n)); assert r['hio'], n
    sid = 'n%03d' % n; i0 = SRC.index('  { id: "%s", name:' % sid); head = SRC[i0:SRC.index('map: [', i0)]
    ch = next(c for c in CH_PREF[n] + [['under', 2]] if ch_ok(c, r['chs']))
    d = dict(id=sid, name=r['name'], par=2, rev=11, hio=[round(r['rate'] * 0.6, 2), round(r['rate'] * 1.6 + 0.05, 2)], minRegion=max(3, int(r['region'] * 0.6)), map=r['map'])
    for k in ('newGimmick', 'needAbil'):
        m = re.search(k + r': "(\w+)"', head)
        if m: d[k] = m.group(1)
    if r.get('h'): d['h'] = r['h']
    d['route'] = dict(a=r['a'], p=r['p'], c=r['c'], pts=r['pts'])
    if r.get('ab') is not None: d['route'].update(abk=d['needAbil'], abp=r['abp'])
    d['ch'] = ch
    mi = re.search(r'\n  %s: "([^"]*)",' % sid, SRC)
    if n in INTRO: d['intro'] = INTRO[n]
    elif mi: d['intro'] = mi.group(1)
    d['stats'] = {k: r.get(k) for k in ('opt', 'ab', 'rate', 'hits', 'nclus', 'region', 'awin', 'pwin', 'twin', 'bot_clear', 'bot_n', 'bot_avg', 'bot_strokes', 'route_sigs', 'routes2', 'hio_routes')}
    out.append(d)
keep = [d for d in OLD376['stages'] if d['id'] not in set(x['id'] for x in out)]
data = dict(stages=out, keep376=keep, en=EN)
for p in ('/home/claude/kyuppoke-src/stages377.json', '/home/claude/kyuppoke/tests/stages377.json', '/home/claude/kyuppoke/tools/stages377/stages377.json'):
    pathlib.Path(p).parent.mkdir(parents=True, exist_ok=True); pathlib.Path(p).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
for d in out: print(d['id'], d['name'], d['route']['a'], d['route']['p'], d['route']['c'], d['ch'], d['hio'], d['minRegion'], d.get('newGimmick'), d.get('needAbil'), d['stats']['route_sigs'], 'bot', d['stats']['bot_clear'], d['stats']['bot_avg'])
