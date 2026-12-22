import json
D = json.load(open('/home/claude/kyuppoke-src/stages380.json'))['stages']
rows = ['| 面 | id | 名前 | HIO 率 | 窓（角度×強さ） | ルート a,p（打ち方） | 2打の道（1打目でたおす敵の組） | bot | ★3 |', '|---|---|---|---|---|---|---|---|---|']
for d in sorted(D, key=lambda d: d['pos']):
    s = d['stats']
    rows.append('| %d | %s | %s | %.2f%% | %d°×%.2f%s | %s, %s（%s%s） | %d（%s） | %s 平均 %s | %s |' % (d['pos'], d['id'], d['name'], s['rate'], s['awin'][1] - s['awin'][0] + 1, s['pwin'][1] - s['pwin'][0] + 0.01, (' t%s〜%s' % tuple(s['twin'])) if s.get('twin') else '', d['route']['a'], d['route']['p'], s['opt'], '' if s.get('ab') is None else ' おやつ %s秒' % s['ab'],
        len(set(frozenset(x['sig']) for x in s['routes2'])), ' '.join(sorted(set(x['o'] + ':' + x['sig'] for x in s['routes2']))), s['bot_strokes'], s['bot_avg'], d['ch']))
print('\n'.join(rows))
r = [d['stats']['rate'] for d in D if d['pos'] > 80]; print('\n81〜100面の HIO 率の平均 %.2f%%（%d面）' % (sum(r) / len(r), len(r)))
