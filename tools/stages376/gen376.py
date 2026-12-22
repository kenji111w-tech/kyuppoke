"""res_XX.json（fin.py の結果）から kyuppoke-src/stages376.json を作る"""
import json, pathlib
import fin
GIM = {21: 'lawn', 23: 'conv', 31: 'togebo', 34: 'togebo2'}
INTRO = {21: "芝の矢印の帯は 球をまっすぐ奥へ向ける", 23: "コンベアに乗せれば カップまで運んでくれる", 28: "段を落ちると もどれない。かべで返して くぼみへ", 29: "くぼ地のトランポリンで ポンとはねて むこうへ",
  30: "がけは一方通行。上の敵から順にたおそう", 31: "ハチダマに当たると −1。すきまを ななめに ぬけよう", 32: "ワープは2つ。どちらに入るかで 出口がちがう", 33: "くぼみは球を集める。どの敵を最後にのこす？",
  34: "動くハチダマは奥と手前に動く。すきをねらおう", 37: "矢印の帯で向きを変えて トゲ床をよけよう", 38: "風で谷をとびこえたら コンベアがカップへ運ぶ", 39: "バンパーは一度きり。強くはね返して つなげよう"}
EN = {"矢印の帯をわたれ": "Cross the Arrow Band", "コンベアにおまかせ": "Leave It to the Conveyor", "段々とすり鉢": "Terraces and the Bowl", "トランポリンのくぼ地": "Trampoline Hollow", "崖の段々をくだれ": "Down the Cliff Steps",
  "ハチダマの林": "Eight-Ball Grove", "ワープの二つの入口": "Two Warp Gates", "動くハチダマの通り道": "Moving Eight-Ball Alley", "矢印とトゲ床": "Arrows and Spikes", "風で谷こえ コンベアの島": "Wind Leap to Conveyor Isle",
  "バンパーのピンボール台": "Bumper Pinball Table",
  "芝の矢印の帯は 球をまっすぐ奥へ向ける": "The arrow band turns the ball straight ahead", "コンベアに乗せれば カップまで運んでくれる": "Ride the conveyor and it carries you to the cup",
  "段を落ちると もどれない。かべで返して くぼみへ": "No way back up a step. Bank off the wall into the bowl", "くぼ地のトランポリンで ポンとはねて むこうへ": "Bounce off the trampoline in the hollow to the far side",
  "がけは一方通行。上の敵から順にたおそう": "Cliffs are one-way. Take the upper enemies first", "ハチダマに当たると −1。すきまを ななめに ぬけよう": "Touching an eight ball costs 1. Slip through the gap diagonally",
  "ワープは2つ。どちらに入るかで 出口がちがう": "Two warps. Each leads to a different exit", "くぼみは球を集める。どの敵を最後にのこす？": "Bowls gather the ball. Which enemy will you leave for last?",
  "矢印の帯で向きを変えて トゲ床をよけよう": "Use the arrow band to turn and avoid the spikes", "風で谷をとびこえたら コンベアがカップへ運ぶ": "Leap the gap on the wind, then the conveyor carries you to the cup",
  "バンパーは一度きり。強くはね返して つなげよう": "Bumpers work once. Bounce hard and chain it",
  "21〜38面の 9面が新しくなりました": "9 stages between 21 and 38 are all new", "1〜20面と 21〜38面の9面が新しくなりました": "Stages 1–20 and 9 stages between 21 and 38 are all new",
  "ステージ 21・23・28〜32・34・38 を作りなおしました。進み・コイン・きせかえは そのままです": "Stages 21, 23, 28–32, 34 and 38 have been rebuilt. Your progress, coins and skins are unchanged.",
  "ステージ 1〜20 と 21・23・28〜32・34・38 を作りなおしました。進み・コイン・きせかえは そのままです": "Stages 1–20 and 21, 23, 28–32, 34, 38 have been rebuilt. Your progress, coins and skins are unchanged.",
  "作りなおした面のベスト・ホールインワン・ゴーストは 新しく始まります（前の記録は消さずに残してあります）": "Bests, holes in one and ghosts for the rebuilt stages start fresh (your old records are kept, not deleted)."}
CH_PREF = {21: [['tile', 'lawn']], 23: [['tile', 'conv']], 28: [['bank']], 29: [['tile', 'tramp'], ['bank']], 30: [['bank']], 31: [['dry']], 32: [['tile', 'warp']], 33: [['bank']], 34: [['dry']],
  37: [['tile', 'lawn']], 38: [['tile', 'conv'], ['tile', 'air']], 39: [['bank']]}
def ch_ok(ch, s):
    k = ch[0]
    return (k in ('bank', 'curve', 'spin', 'fly') and (s.get(k) or 0) > 0) or (k == 'tile' and (s.get('killTiles') or {}).get(ch[1])) or k == 'under' or (k == 'dry' and not s.get('water') and not s.get('ob') and not s.get('hurt'))
out = []
for n in sorted(fin.FINAL):
    r = json.load(open('res_%02d.json' % n)); assert r['hio'], n
    ch = next(c for c in CH_PREF[n] + [['under', 2]] if ch_ok(c, r['chs']))
    d = dict(id='n%03d' % n, name=r['name'], par=2, rev=10, hio=[round(r['rate'] * 0.6, 2), round(r['rate'] * 1.6 + 0.05, 2)], minRegion=max(3, int(r['region'] * 0.6)), map=r['map'])
    if n in GIM: d['newGimmick'] = GIM[n]
    if r.get('h'): d['h'] = r['h']
    d['route'] = dict(a=r['a'], p=r['p'], c=[0, 0, 0, 1, 1], pts=r['pts']); d['ch'] = ch
    if n in GIM: d['intro'] = INTRO[n]   # 名札の一言は「仕掛けが初めて出る面」だけ（第3.73版の決まり・test_web_flag1）
    d['stats'] = {k: r.get(k) for k in ('rate', 'region', 'margin', 'arange', 'prange', 'awin', 'pwin', 'bot_clear', 'bot_n', 'bot_avg', 'bot_par', 'route_sigs', 'routes2', 'hio_routes', 'waits')}
    out.append(d)
for p in ('/home/claude/kyuppoke-src/stages376.json', '/home/claude/kyuppoke/tests/stages376.json', '/home/claude/kyuppoke/tools/stages376/stages376.json'):
    pathlib.Path(p).write_text(json.dumps(dict(stages=out, en=EN), ensure_ascii=False, indent=1), encoding='utf-8')
for d in out: print(d['id'], d['name'], d['route']['a'], d['route']['p'], d['ch'], d['hio'], d['minRegion'], d['stats']['route_sigs'], len(d['stats']['hio_routes'] or []), 'bot', d['stats']['bot_clear'], d['stats']['bot_avg'])
