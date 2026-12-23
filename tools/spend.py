"""python spend.py <variant dir glob> [opp] [t] [n]: share of all metal spent (standing + lost) by unit, both sides"""
import json,glob,os,sys
from curve import U
from collections import Counter
pat=sys.argv[1]; opp=sys.argv[2] if len(sys.argv)>2 else 'qUber'; t=int(sys.argv[3]) if len(sys.argv)>3 else 720; top=int(sys.argv[4]) if len(sys.argv)>4 else 45
A=[Counter(),Counter()]; LV=[Counter(),Counter()]; n=0
for r in glob.glob(pat+'/results.json'):
    for g in json.load(open(r)):
        s=json.load(open(os.path.join(os.path.dirname(r),g['gid'],'samples.json'))); x=[q for q in s if abs(q['t']-t)<20]
        if not x: continue
        n+=1; i=0 if g["a"]!=opp else 1
        for j,k in ((0,i),(1,1-i)):
            for D,W in ((x[-1]['units'][k],1),(x[-1]['lost'][k],1)):
                for p,c in D.items():
                    if p in U and 'Commander' not in U[p][13]: A[j][U[p][0]]+=c*U[p][2]
S=[sum(a.values()) for a in A]; print('games',n,'t',t,'total each',round(S[0]/n),round(S[1]/n))
for u in sorted(set(A[0])|set(A[1]),key=lambda u:-max(A[0][u]/S[0],A[1][u]/S[1]))[:top]: print('%-26s HAR %6d %5.1f%%   OPP %6d %5.1f%%   %+6d'%(u,A[0][u]/n,100*A[0][u]/S[0],A[1][u]/n,100*A[1][u]/S[1],(A[0][u]-A[1][u])/n))
