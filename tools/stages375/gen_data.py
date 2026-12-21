"""res_XX.json（final.py の結果）と stages20.py から kyuppoke-src/stages375.json を作る"""
import json, pathlib
import stages20
C = {'roll': [0, 0, 0, 1, 1], 'fly': [1, 0, 0, 1, 1], 'back': [1, 0, -1, 1, 1], 'top': [1, 0, 1, 1, 1], 'cr': [0, 1, 0, 1, 1], 'cl': [0, -1, 0, 1, 1]}
GIM = [None, 'ob', 'slope', 'step', 'fly', 'curve', 'water', 'sand', 'bumper', None, 'dash', 'chokun', 'tramp', 'toge', 'rack', 'fuwa', 'warp', 'mix', 'mix', 'mix']
INTRO = {3: "坂は球を低いほうへ引っぱる", 4: "段を落ちると もどれない。順にたおそう", 6: "かべではね返して ななめの2体をつなごう",
  7: "池に落ちると −1。フライでとびこえよう", 8: "すなの上はよく止まる。強めに打とう", 9: "バンパーは強くはね返す。向きに気をつけて",
  11: "加速床は矢印の向きにビュンと速くなる", 12: "チョークンは左右に動く。来るところをねらおう", 13: "トランポリンは上から落ちると高くはねる",
  14: "トゲキューは強くはね返す。はね返りを使おう", 15: "カタラックは2回当てるとたおれる", 16: "フワリンは浮いている。がけからとんで当てよう",
  17: "ワープは入った向きのまま出てくる", 18: "トゲキューのはね返りで うしろのくぼみへ", 19: "ワープの先は加速床。あとは おまかせ", 20: "フライで池をこえて トランポリンへ"}
EN = {"ななめにねらえ": "Aim Diagonally", "くぼみにコロン": "Roll into the Dip", "フライで柵ごえ": "Fly over the Fence", "クッションでななめに": "Bank It Diagonally", "すなのブレーキ": "Sand Brake",
  "カーブで柵のむこうへ": "Curve around the Fence", "加速床でビュン": "Zoom on the Boost Pad", "チョークンの通り道": "Chalky's Path", "トゲキューではね返り": "Bounce off Spiky",
  "カタラックをガンガン": "Bang, Bang, Racky", "がけからフワリン": "Floaty off the Cliff", "ワープはそのままの向き": "Warp Keeps Your Heading", "はね返ってくぼみへ": "Bounce Back into the Dip",
  "ワープからビュン": "Warp, Then Zoom", "池とトランポリンの大舞台": "Pond and Trampoline Finale",
  "坂は球を低いほうへ引っぱる": "Slopes pull the ball downhill", "段を落ちると もどれない。順にたおそう": "No way back up a step. Take them in order",
  "かべではね返して ななめの2体をつなごう": "Bank off the wall to line up the two", "トランポリンは上から落ちると高くはねる": "Drop onto a trampoline to bounce high",
  "トゲキューは強くはね返す。はね返りを使おう": "Spiky bounces you hard. Use the rebound", "フワリンは浮いている。がけからとんで当てよう": "Floaty floats. Leap off the cliff to hit it",
  "ワープは入った向きのまま出てくる": "You leave a warp heading the same way", "トゲキューのはね返りで うしろのくぼみへ": "Rebound off Spiky into the dip behind you",
  "ワープの先は加速床。あとは おまかせ": "A boost pad waits past the warp", "フライで池をこえて トランポリンへ": "Fly over the pond onto the trampoline",
  "1〜20面が新しくなりました": "Stages 1–20 are all new",
  "ステージ1〜20を作りなおしました。進み・コイン・きせかえは そのままです": "Stages 1–20 have been rebuilt. Your progress, coins and skins are unchanged.",
  "1〜20面のベスト・ホールインワン・ゴーストは 新しく始まります（前の記録は消さずに残してあります）": "Bests, holes in one and ghosts for stages 1–20 start fresh (your old records are kept, not deleted).",
  "新しい面を見る": "See the new stages"}
CH_PREF = {1: [['chain', 2]], 2: [['dry']], 3: [['under', 2]], 4: [['chain', 2]], 5: [['fly']], 6: [['bank']], 7: [['spin'], ['dry']], 8: [['under', 2]], 9: [['under', 2]], 10: [['curve']],
  11: [['tile', 'dash']], 12: [['under', 2]], 13: [['tile', 'tramp']], 14: [['bank'], ['under', 2]], 15: [['bank'], ['under', 2]], 16: [['under', 2]], 17: [['tile', 'warp']],
  18: [['bank'], ['under', 2]], 19: [['tile', 'dash'], ['tile', 'warp']], 20: [['tile', 'tramp'], ['chain', 2]]}
def ch_ok(ch, s):
    k = ch[0]
    return (k == 'chain' and (s.get('maxChain') or 0) >= ch[1]) or (k in ('bank', 'curve', 'spin', 'fly') and (s.get(k) or 0) > 0) or (k == 'tile' and (s.get('killTiles') or {}).get(ch[1])) \
        or k == 'under' or (k == 'dry' and not s.get('water') and not s.get('ob') and not s.get('hurt'))
out = []
for n in range(1, 21):
    st = stages20.STAGES[n - 1]; r = json.load(open('res_%02d.json' % n)); assert r['hio'], n
    ch = next(c for c in CH_PREF[n] + [['under', 2]] if ch_ok(c, r['chs']))
    lo = round(r['rate'] * 0.6, 2); hi = round(r['rate'] * 1.6 + 0.05, 2)
    d = dict(id='n%03d' % n, name=st['name'], par=2, rev=10, hio=[lo, hi], minRegion=max(3, int(r['region'] * 0.6)), map=st['map'])
    if GIM[n - 1]: d['newGimmick'] = GIM[n - 1]
    if 'h' in st: d['h'] = st['h']
    d['route'] = dict(a=r['a'], p=r['p'], c=C[r['opt']], pts=r['pts']); d['ch'] = ch
    if n in INTRO: d['intro'] = INTRO[n]
    alt = {o: v for o, v in r.get('alt', {}).items() if v.get('hio')}
    if alt:
        o = max(alt, key=lambda k: alt[k]['region']); d['tut'] = dict(a=alt[o]['a'], p=alt[o]['p'], c=C[o])
    d['stats'] = {k: r[k] for k in ('rate', 'region', 'margin', 'arange', 'prange', 'bot_clear', 'bot_n', 'bot_avg', 'bot_par')}
    if 'waits' in r: d['stats']['waits'] = r['waits']
    out.append(d)
pathlib.Path('/home/claude/kyuppoke-src/stages375.json').write_text(json.dumps(dict(stages=out, en=EN), ensure_ascii=False, indent=1), encoding='utf-8')
for d in out: print(d['id'], d['name'], d['route']['a'], d['route']['p'], d['route']['c'], d['ch'], d.get('tut'), d['stats'])
