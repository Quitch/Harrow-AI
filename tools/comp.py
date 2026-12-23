"""python comp.py <games/exp-x> <variant> <t> [opp] [map regex]: average unit counts and metal per side at time t (games still running then)"""
import json,sys,glob,os,re
from curve import U
from collections import Counter
d,v,t=sys.argv[1],sys.argv[2],float(sys.argv[3]); opp=sys.argv[4] if len(sys.argv)>4 else 'Absurd'; rx=re.compile(sys.argv[5] if len(sys.argv)>5 else '.'); S=[Counter(),Counter()]; n=0
for r in glob.glob(os.path.join(d,v+'-*-*','results.json')):
    for g in json.load(open(r)):
        if not rx.search(g['map']): continue
        s=json.load(open(os.path.join(os.path.dirname(r),g['gid'],'samples.json'))); x=[q for q in s if abs(q['t']-t)<25]
        if not x: continue
        i=0 if g['a']!=opp else 1; n+=1
        for p,c in x[-1]['units'][i].items(): S[0][p]+=c
        for p,c in x[-1]['units'][1-i].items(): S[1][p]+=c
print(n,'games'); A,B=S
rows=[(U[p][2]*(A[p]+B[p])/n,U[p][0],A[p]/n,B[p]/n,U[p][2]*A[p]/n,U[p][2]*B[p]/n) for p in set(A)|set(B) if p in U]
for r in sorted(rows,reverse=True)[1:46]: print('%-26s mine %5.1f foe %5.1f | metal %6.0f %6.0f %+6.0f'%(r[1:]+(r[4]-r[5],)))
