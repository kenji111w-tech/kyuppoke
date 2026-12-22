# 81〜100面の並べかえ（むずかしさの順に）：finB の結果（res_XX.json・XX は「作ったときの番号」）→ res380/res_NN.json（NN は面の番号）
import json, pathlib, shutil
MAP = {82: 81, 91: 82, 83: 83, 84: 84, 85: 85, 86: 86, 87: 87, 88: 88, 89: 89, 90: 90, 93: 91, 92: 92, 94: 93, 97: 94, 98: 95, 95: 96, 96: 97, 99: 98, 81: 99, 100: 100}
out = pathlib.Path('res380'); out.mkdir(exist_ok=True)
for a, b in MAP.items():
    r = json.load(open('res_%02d.json' % a)); r['n'] = b; r['made_as'] = a
    json.dump(r, open(out / ('res_%02d.json' % b), 'w'), ensure_ascii=False)
    print(a, '->', b, r['name'], r['rate'], r['awin'], r['pwin'])
