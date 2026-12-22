import json
D = json.load(open('/home/claude/kyuppoke-src/stages379.json'))['stages']
rows = ['| 面 | id | 名前 | HIO 率 | 窓（角度×強さ） | ルート a,p（打ち方） | 2打の道（1打目でたおす敵の組） | bot | ★3 |', '|---|---|---|---|---|---|---|---|---|']
for d in D:
    s = d['stats']
    rows.append('| %d | %s | %s | %.2f%% | %d°×%.2f | %s, %s（%s） | %d（%s） | %s 平均 %s | %s |' % (d['pos'], d['id'], d['name'], s['rate'], s['awin'][1] - s['awin'][0] + 1, s['pwin'][1] - s['pwin'][0] + 0.01, d['route']['a'], d['route']['p'], s['opt'],
        len(set(frozenset(x['sig']) for x in s['routes2'])), ' '.join(sorted(set(x['o'] + ':' + x['sig'] for x in s['routes2']))), s['bot_strokes'], s['bot_avg'], d['ch']))
print('\n'.join(rows))
