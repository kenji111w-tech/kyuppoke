import sys, json
d=json.load(open('/home/claude/s84/cur.json'))
for a in sys.argv[1:]:
    n,_,cs=a.partition(':'); s=d[n]; mp=[list(r) for r in s['map']]
    if cs:
        mp=[[('.' if c=='r' else c) for c in r] for r in mp]
        for k,c in enumerate(cs.split('|')): i,j=map(int,c.split(',')); mp[j][i]=str(k+1) if k<len(cs.split('|'))-1 else 'C'
    print(n,s['id'],s['name'],s['head'])
    h=s.get('h') or ['']*len(mp)
    print('    '+''.join(str(i%10) for i in range(len(mp[0]))))
    for j,(r,hh) in enumerate(zip(mp,h)): print('  %2d'%j,''.join(r),hh)
