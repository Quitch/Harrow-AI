"""What each side's naval and air works have made by time t: python firstsea.py <games/exp-x> <glob> <opp> <map regex> [t,t]"""
import json,glob,os,sys,re
from collections import Counter
from curve import U
d,gl,opp,rx=sys.argv[1:5]; ts=[int(x) for x in (sys.argv[5] if len(sys.argv)>5 else '150,210,300,420').split(',')]
T={(j,t):Counter() for j in (0,1) for t in ts}; n=Counter()
for f in glob.glob(os.path.join(d,gl+'-*','results.json')):
    g=json.load(open(f))[0]
    if not re.search(rx,g['map']): continue
    i=0 if g['a']!=opp else 1
    s=json.load(open(os.path.join(os.path.dirname(f),g['gid'],'samples.json')))
    for t in ts:
        x=[q for q in s if abs(q['t']-t)<16]
        if not x: continue
        for j,k in ((0,i),(1,1-i)):
            n[j,t]+=1
            for D in (x[-1]['units'][k],x[-1]['lost'][k]):
                for p,c in D.items():
                    if p in U and ('Naval' in U[p][13] or 'Factory' in U[p][13] or 'Fabber' in U[p][13]):
                        T[j,t][p.split('/')[-1].replace('.json','')]+=c
for t in ts:
    for j,w in ((0,'HAR'),(1,'OPP')):
        m=max(1,n[j,t]); print('%4d %s n=%d '%(t,w,n[j,t])+' '.join('%s %.1f'%(k,v/m) for k,v in T[j,t].most_common(16)))
