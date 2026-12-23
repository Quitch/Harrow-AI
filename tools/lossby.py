"""python lossby.py <games/exp-x> <variant glob> <opp> <t> [map regex]: metal lost by unit up to time t, both sides, average per game"""
import json,sys,glob,os,re
from curve import U
from collections import Counter
d,v,opp,t=sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4]); rx=re.compile(sys.argv[5] if len(sys.argv)>5 else '.'); S=[Counter(),Counter()]; n=0
for f in glob.glob(os.path.join(d,v+'-*-*','results.json')):
    g=json.load(open(f))[0]
    if not rx.search(g['map']): continue
    s=json.load(open(os.path.join(os.path.dirname(f),g['gid'],'samples.json'))); x=[q for q in s if q['t']<=t+16]
    if not x: continue
    i=0 if g['a']!=opp else 1; n+=1
    for j,k in ((0,i),(1,1-i)):
        for p,c in x[-1]['lost'][k].items():
            if p in U and 'Commander' not in U[p][13]: S[j][U[p][0]]+=c*U[p][2]
print(n,'games; lost by',t)
for j,w in ((0,'mine'),(1,'foe')): print(w,'%.0f'%(sum(S[j].values())/n),' '.join('%s %.0f'%(k,c/n) for k,c in S[j].most_common(16)))
