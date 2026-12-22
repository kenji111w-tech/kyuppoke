# gen378.py の前に1回：49面と58面の中身を入れかえる（難関を 49・59 に）・43面の 2打の道（おやつを使う道も数えたもの）を res に足す
import json
a = json.load(open('res_49.json')); b = json.load(open('res_58.json'))
if a['name'] == "ワープの先はキック":
    a['n'], b['n'] = 58, 49
    json.dump(b, open('res_49.json', 'w'), ensure_ascii=False); json.dump(a, open('res_58.json', 'w'), ensure_ascii=False); print('swapped 49 <-> 58')
r = json.load(open('res_43.json'))
T = {"roll:2": [36, 261, 0.4, 5], "roll+0.3:21": [11, 276, 0.75, 14], "roll+0.3:20": [6, 276, 0.5, 25], "roll+0.6:2": [28, 261, 0.45, 2], "roll+0.6:20": [5, 276, 0.5, 19], "fly:2": [39, 267, 0.3, 2]}   # two43.py 43 の結果
r['routes2'] = [dict(o=k.split(':')[0], sig=k.split(':')[1], n=v[0], a=v[1], p=v[2], ok2=v[3]) for k, v in T.items()]; r['route_sigs'] = sorted(set(x['sig'] for x in r['routes2']))
json.dump(r, open('res_43.json', 'w'), ensure_ascii=False); print('43 routes', r['route_sigs'])
