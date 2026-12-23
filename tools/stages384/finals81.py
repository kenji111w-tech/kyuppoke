import st81, auto
import finals as F80
POS2ID = dict(F80.POS2ID)
# 面の番号 → (地図の番号, 敵のマス, 名前, ルート(a,p), 打ち方, おやつの時刻, 残す敵の字)
F = {}
exec(open('/home/claude/s84/finals81_data.py', encoding='utf-8').read())
def get(n):
    f = F[n]; s = st81.ST[f[0]]; keep = f[6] if len(f) > 6 else ''
    if f[1]: s = auto.put(auto.strip(s, keep), f[1].split('|'))
    return dict(st=dict(map=s['map'], **({'h': s['h']} if s.get('h') else {})), name=f[2], route=f[3], o=f[4] if len(f) > 4 else 'roll', ab=f[5] if len(f) > 5 else None)
