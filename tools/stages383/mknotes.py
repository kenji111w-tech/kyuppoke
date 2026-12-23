import json
d=json.load(open('/home/claude/s83/stages383.json'))
print('| 面 | id | 名前 | HIO 率 | 窓 | ルート | a 直打ち | b 最寄り差 | c 一列度 | 曲がり | d おやつなし | 2打の入口 | bot |')
print('|---|---|---|---|---|---|---|---|---|---|---|---|---|')
for x in d['stages']:
    s=x['stats']; g=s['gate']; aw=s['awin']; pw=s['pwin']
    print('| %d | %s | %s | %.2f%% | %d°×%.2f | %s, %s%s | %s | %s° | %s | %s° | %s | %s | %s |' % (x['pos'], x['id'], x['name'], s['rate'], aw[1]-aw[0]+1, pw[1]-pw[0]+0.01, x['route']['a'], x['route']['p'], '（おやつ %s秒）' % s['ab'] if s.get('ab') is not None else '', g['direct'], g['dnear'], g['col'], g['turnK'], g.get('nosnack', '—') if 'nosnack' not in g else ('0（6つの打ち方）' if not sum(g['nosnack'].values()) else g['nosnack']), ' '.join(s['route_first']), s['bot_strokes']))
