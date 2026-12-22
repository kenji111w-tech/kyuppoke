"""res_XX.json（finB.py の結果）から kyuppoke-src/stages378.json を作る。python3 gen378.py 41,42,...,60[,22,...]"""
import json, pathlib, sys, re
IDS = [int(x) for x in sys.argv[1].split(',')]
SRC = pathlib.Path('/home/claude/kyuppoke-src/ichinyan-bowl.v377.html').read_text(encoding='utf-8')
INTRO = {41: "キックパネルは矢印の向きへ送り出す。ななめに入れて まっすぐに", 51: "回転台は転がる向きを回す。通りぬけて くるりと曲げよう"}
TX = {"t": "41〜60面が新しくなりました", "t2": "21〜60面が新しくなりました", "t3": "1〜60面が新しくなりました",
  "p": "ステージ 41〜60 を作りなおしました%s。進み・コイン・きせかえは そのままです", "p2": "ステージ 21〜60 を作りなおしました。進み・コイン・きせかえは そのままです", "p3": "ステージ 1〜60 を作りなおしました。進み・コイン・きせかえは そのままです"}
EN = {"キックパネルでまっすぐに": "Straighten Out with the Kick Panel", "池の二つの橋": "Two Bridges over the Pond", "わたあめで谷をふわり": "Float over the Valley on Cotton Candy", "行きと帰りのコンベア": "Conveyors There and Back",
  "崖の上から すり鉢へ": "From the Cliff into the Bowl", "キックの番人": "The Kick Guards", "段々とキックの返し": "Terraces and the Kick Back", "みぞをとびこえろ": "Leap the Gap", "ワープの先はキック": "Beyond the Warp, a Kick",
  "5体の大舞台": "The Big Stage of Five", "回転台でくるり": "Spin Around on the Turntable", "加速床から回転台へ": "From Boost to Turntable", "トランポリンで上の段へ": "Trampoline to the Upper Ledge",
  "矢印の帯で池のむこうへ": "Arrow Band past the Pond", "加速床の坂のぼり": "Boost Up the Slope", "砂の輪の まん中へ": "Into the Middle of the Sand Ring", "バンパーの林とハチダマ": "Bumper Grove and Hachidama",
  "トゲキューの広間": "Hall of Togekyu", "二つの門のむこう": "Beyond the Two Gates", "6体の大広間": "The Great Hall of Six",
  "キックパネルは矢印の向きへ送り出す。ななめに入れて まっすぐに": "A kick panel sends you along its arrow. Enter at an angle and it straightens you out", "回転台は転がる向きを回す。通りぬけて くるりと曲げよう": "A turntable turns your roll. Pass through it to curve around",
  "41〜60面が新しくなりました": "Stages 41–60 are all new", "21〜60面が新しくなりました": "Stages 21–60 are all new", "1〜60面が新しくなりました": "Stages 1–60 are all new",
  "ステージ 21〜60 を作りなおしました。進み・コイン・きせかえは そのままです": "Stages 21–60 have been rebuilt. Your progress, coins and skins are unchanged.",
  "ステージ 1〜60 を作りなおしました。進み・コイン・きせかえは そのままです": "Stages 1–60 have been rebuilt. Your progress, coins and skins are unchanged."}
CH_PREF = {41: [['tile', 'kick']], 42: [['dry']], 43: [['abil']], 44: [['tile', 'conv']], 45: [], 46: [['tile', 'kick']], 47: [['tile', 'kick']], 48: [['tile', 'dash'], ['dry']], 49: [['bank']], 50: [['chain', 4]],
  51: [['tile', 'turn']], 52: [['tile', 'dash']], 53: [['tile', 'tramp'], ['bank']], 54: [['tile', 'lawn'], ['chain', 3]], 55: [['tile', 'dash']], 56: [['bank']], 57: [['bank'], ['dry']], 58: [['tile', 'warp']], 59: [['bank']], 60: [['chain', 5]],
  22: [['dry']], 26: [['abil']], 33: [['bank']], 39: [['bank']]}
def ch_ok(ch, s):
    k = ch[0]
    return (k in ('bank', 'curve', 'spin', 'fly', 'abil') and (s.get(k) or 0) > 0) or (k == 'tile' and (s.get('killTiles') or {}).get(ch[1])) or k == 'under' or (k == 'chain' and (s.get('maxChain') or 0) >= ch[1]) or (k == 'dry' and not s.get('water') and not s.get('ob') and not s.get('hurt'))
ROUTE_ONLY = {33, 39}   # 地図は同じ・ルートと★3 の課題だけ入れかえる（rev はそのまま）
out = []; extra = []
for n in sorted(IDS):
    r = json.load(open('res_%02d.json' % n)); assert r['hio'], n
    sid = 'n%03d' % n; i0 = SRC.index('  { id: "%s", name:' % sid); head = SRC[i0:SRC.index('map: [', i0)]
    ch = next(c for c in CH_PREF[n] + [['chain', 2], ['under', 2]] if ch_ok(c, r['chs']))
    d = dict(id=sid, name=r['name'], par=2, rev=11 if n in ROUTE_ONLY else 12, hio=[round(r['rate'] * 0.6, 2), round(r['rate'] * 1.6 + 0.05, 2)], minRegion=max(3, int(r['region'] * 0.6)), map=r['map'])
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
    if n in ROUTE_ONLY: d['routeOnly'] = True
    out.append(d)
    if n < 41 and n not in ROUTE_ONLY: extra.append(n)
tx = dict(TX); tx['p'] = TX['p'] % (('（' + '・'.join(str(n) for n in extra) + '面も少し直しました）') if extra else '')
en = dict(EN); en[tx['p']] = 'Stages 41–60 have been rebuilt%s. Your progress, coins and skins are unchanged.' % ((' (' + ', '.join(str(n) for n in extra) + ' were also adjusted)') if extra else '')
data = dict(stages=out, en=en, tx=tx)
for p in ('/home/claude/kyuppoke-src/stages378.json', '/home/claude/kyuppoke/tests/stages378.json', '/home/claude/s60/stages378.json'):
    pathlib.Path(p).parent.mkdir(parents=True, exist_ok=True); pathlib.Path(p).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
for d in out: print(d['id'], d['name'], d['route']['a'], d['route']['p'], d['route']['c'], d['ch'], d['hio'], d['minRegion'], d.get('newGimmick'), d.get('needAbil'), d['stats']['route_sigs'], 'bot', d['stats']['bot_clear'], d['stats']['bot_avg'])
