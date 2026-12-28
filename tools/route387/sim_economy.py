#!/usr/bin/env python3
"""A（コインのしくみ）の試算：いま（第3.86版）と 推奨案 をくらべる。数はゲームの ECO_N（index.html）から読む。
人の動きの決めごと（かくりつ・1日に進む面の数）は下の ASSUME。答えは平均（N 回のくりかえし）。
使い方: python3 tools/route387/sim_economy.py [--md]
"""
import random, re, sys, pathlib, json
REPO = pathlib.Path(__file__).resolve().parents[2]
SRC = pathlib.Path('/home/claude/kyuppoke-src/ichinyan-bowl.v387.html')
txt = (SRC if SRC.exists() else REPO / 'index.html').read_text(encoding='utf-8')
m = re.search(r'const ECO_N = Object\.freeze\(\{(.*?)\}\);', txt, re.S)
N = {k: float(v) for k, v in re.findall(r'(\w+): ([\d.]+)', m.group(1))}
FREE = {i for i in range(1, int(N['freeUpTo']) + 1)} | {25, 26, 27, 43}   # ECO_FREE（ゲームで確かめた：n001〜n009・n025・n026・n027・n043）
ASSUME = dict(
    pace=10,            # 1日に進む新しい面の数
    hio_free=0.8,       # 無料でルートが見えている面（1〜9・お手本の面・ボス）でのホールインワンのかくりつ
    hio_self=0.3,       # ルートなしでのホールインワン
    hio_line=0.6,       # 線だけ（5）を見て
    hio_full=0.8,       # 全部（15）を見て
    replays_day=3,      # 「くりかえしあり」：1日に遊びなおす数（クリア +1。推奨案では、ルートで取ったホールインワンを自分の力で取りなおすのをねらう）
    replay_self=0.5,    # ルートを見たことがある面を、ルートなしでホールインワンできるかくりつ
    kuru=0.15,          # クルッとイン（+1・1日10まで）
    heart_out={1: 0.08, 2: 0.08, 3: 0.03},   # 13面からの初めての面でハートが 0 になるかくりつ（ルートを使うとき少ない）
    costume_every=10, costume_price=100,     # 「きせかえあり」：10面ごとに 100コインのものがほしくなる
)
N_RUN = 3000
CHECK = [10, 30, 50, 100]


def run(kind, plan, opt, rnd):
    A = ASSUME; coin = 0; it = il = 0; dk = 3   # はじめてのおくりもの：ドリンク 3
    hio_cnt = 0; hio_claimed = set(); route_hio = set(); rows = {}
    ads = ads_heart = want_fail = coin_route = 0; day = -1; ad_day = 0; again_day = 0; kuru_day = 0; nfull = 0
    def earn(n):
        nonlocal coin
        coin = min(coin + n, 99999)
    def first_hio(stage, boss=False):
        nonlocal hio_cnt, it, il, dk
        hio_claimed.add(stage); hio_cnt += 1
        earn(N['bossHio'] if boss else N['hio'])
        if not boss and stage <= N['freeUpTo']:
            if plan == 'now' or stage in (3, 6, 9): it += 1
        else: il += 1
        if hio_cnt == 1 or hio_cnt % 5 == 0: dk += 1
    def get_coins(need):   # 足りないときだけ広告（1日3回まで）
        nonlocal ads, ad_day
        while coin < need and ad_day < N['adDay']:
            ad_day += 1; ads += 1; earn(N['ad'])
        return coin >= need
    for s in range(1, 101):
        d = (s - 1) // A['pace']
        if d != day:
            day = d; ad_day = 0; again_day = 0; kuru_day = 0
            if opt.get('replay'):   # その日の遊びなおし
                for _ in range(A['replays_day']):
                    if again_day < N['againDay']: earn(N['again']); again_day += 1
                    cand = [x for x in route_hio if x not in hio_claimed] if plan == 'rec' else []
                    if cand and rnd.random() < A['replay_self']: first_hio(cand[0])
        free = s in FREE
        want = (kind == 3 and not free) or (kind == 2 and not free and s % 3 == 0) or (kind == 1 and not free and s % 25 == 0)
        lv = 0
        PF = 20 if plan == 'rec3' else N['routeFull']
        if want:   # 「全部」がほしい：全部のアイテム → 線のアイテム＋差 → 全部の値段（足りなければ広告）
            if it > 0: it -= 1; lv = 2
            elif il > 0 and get_coins(PF - N['routeLine']): il -= 1; coin -= PF - N['routeLine']; lv = 2; coin_route += 1
            elif get_coins(PF): coin -= PF; lv = 2; coin_route += 1
            else: want_fail += 1
            if lv == 2: nfull += 1
        # ハート（13面から・初めての面）
        if opt.get('heart') and s >= 13 and rnd.random() < A['heart_out'][kind if lv else 1]:
            if dk > 0: dk -= 1
            elif coin >= N['hpFull']: coin -= N['hpFull']
            else: ads_heart += 1   # ハートの広告（コインの広告とは別の回数）・まつ
        # クリア
        earn(N['first'] / 2 if (plan == 'rec2' and lv) else N['first'])
        p = A['hio_free'] if free else A['hio_full'] if lv == 2 else A['hio_self']
        if rnd.random() < p:
            if plan == 'now' or lv == 0: first_hio(s)
            else: route_hio.add(s)
        if rnd.random() < A['kuru'] and kuru_day < N['kuruDay']: earn(1); kuru_day += 1
        if s % 10 == 0 and opt.get('boss'):   # ボス（ルートはいつも無料＝推奨案でも「ルートなし」と同じあつかい）
            earn(N['boss'])
            if rnd.random() < (A['hio_free'] if kind == 3 else A['hio_self']): first_hio(1000 + s, boss=True)
        if opt.get('costume') and s % A['costume_every'] == 0:
            if get_coins(A['costume_price']): coin -= A['costume_price']
            else: want_fail += 1
        if s in CHECK:
            rows[s] = dict(coin=coin, it=it, il=il, ads=ads, ads_heart=ads_heart, fail=want_fail, full=nfull, dk=dk)
    return rows


def table(kind, plan, opt):
    rnd = random.Random(1234 + kind)
    acc = {s: {} for s in CHECK}
    for _ in range(N_RUN):
        r = run(kind, plan, opt, rnd)
        for s in CHECK:
            for k, v in r[s].items(): acc[s][k] = acc[s].get(k, 0) + v / N_RUN
    return acc


PLANS = (('now', 'いま'), ('rec', '推奨案'), ('rec2', '推奨案＋ルートを使った初クリアは5'), ('rec3', '推奨案＋全部 20'))
KIND = {1: '(1) ほとんど使わない', 2: '(2) 3面に1回「全部」', 3: '(3) 毎面「全部」'}
OPTS = [('ボス・くりかえし・ハート・きせかえ なし', {}), ('ボスあり', {'boss': 1}), ('ボス＋くりかえし＋ハート', {'boss': 1, 'replay': 1, 'heart': 1}), ('ぜんぶあり（＋きせかえ 10面ごとに100）', {'boss': 1, 'replay': 1, 'heart': 1, 'costume': 1})]
if __name__ == '__main__':
    md = '--md' in sys.argv
    print('ECO_N:', {k: N[k] for k in ('first', 'hio', 'boss', 'bossHio', 'again', 'ad', 'adDay', 'routeLine', 'routeFull', 'hpFull')})
    print('きめごと:', json.dumps(ASSUME, ensure_ascii=False))
    for oname, opt in OPTS:
        print('\n## ' + oname)
        print('| 人 | 案 | ' + ' | '.join('%d面' % s for s in CHECK) + ' |')
        print('|---|---|' + '---|' * len(CHECK))
        for kind in (1, 2, 3):
            for plan, pn in PLANS:
                t = table(kind, plan, opt)
                cells = ['%dコ・広告%.1f回%s・Ⓘ全%.1f/線%.1f' % (t[s]['coin'], t[s]['ads'], ('・買えず%.1f' % t[s]['fail']) if t[s]['fail'] >= 0.05 else '', t[s]['it'], t[s]['il']) for s in CHECK]
                print('| %s | %s | %s |' % (KIND[kind], pn, ' | '.join(cells)))
