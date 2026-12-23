"""python raid.py <games/exp-x> [opp] [t,t,...]: per variant and time, both sides' extractors, extractors lost, fabbers and value"""
import json,glob,os,sys
from curve import U
from collections import defaultdict
d=sys.argv[1]; opp=sys.argv[2] if len(sys.argv)>2 else 'qUber'; T=[int(x) for x in (sys.argv[3] if len(sys.argv)>3 else '480,720,960').split(',')]
N={p:U[p][0] for p in U}; R=defaultdict(list)
def stat(x,i):
    u,l=x['units'][i],x['lost'][i]; c=lambda D,*n: sum(v for p,v in D.items() if N.get(p) in n)
    pass
    val=lambda f: sum(v*U[p][2] for p,v in u.items() if p in U and 'Commander' not in U[p][13] and f(U[p][13]))
    return [c(u,'metal_extractor'),c(u,'metal_extractor_adv'),c(l,'metal_extractor')+c(l,'metal_extractor_adv'),
      sum(v for p,v in u.items() if p in U and 'Fabber' in U[p][13] and 'Commander' not in U[p][13]),
      val(lambda t:1)/1000,val(lambda t:'Structure' not in t and 'Fabber' not in t)/1000,
      sum(v*U[p][2] for p,v in l.items() if p in U and 'Commander' not in U[p][13])/1000]
for r in sorted(glob.glob(d+'/*/results.json')):
    v=os.path.basename(os.path.dirname(r)).rsplit('-',2)[0]
    for g in json.load(open(r)):
        i=0 if g['a']!=opp else 1; s=json.load(open(os.path.join(os.path.dirname(r),g['gid'],'samples.json')))
        for t in T:
            x=[q for q in s if abs(q['t']-t)<20]
            if x: R[v,t].append(stat(x[-1],i)+stat(x[-1],1-i))
        w=1 if g['winner'] not in (opp,'draw','void') else -1 if g['winner']==opp else 0; R[v,'w'].append(w)
print('%-10s %5s %3s | %s | %s'%('variant','t','n','mex  adv lost  fab value  army  lost$','opponent'))
for v in dict.fromkeys(k[0] for k in R):
    for t in T:
        L=R[v,t]
        if L:
            m=[sum(a[j] for a in L)/len(L) for j in range(14)]; f='%4.1f %4.1f %4.1f %4.1f %5.1f %5.1f %5.1f'
            print('%-10s %5d %3d | %s | %s'%(v,t,len(L),f%tuple(m[:7]),f%tuple(m[7:])))
    for t in T:
        L=R[v,t]
        if L:
            import math
            q=[math.log((a[4]+a[6]+.5)/(a[11]+a[13]+.5)) for a in L]; z=[math.log((a[4]+1)/(a[11]+1)) for a in L]; f=lambda q:(sum(q)/len(q),(sum((x-sum(q)/len(q))**2 for x in q)/max(1,len(q)-1)/len(q))**.5)
            print('%-10s %5d made v opp %+.3f +-%.3f   worth v opp %+.3f +-%.3f'%((v,t)+f(q)+f(z)))
    w=R[v,'w']; print('%-10s W%d L%d D%d'%(v,w.count(1),w.count(-1),w.count(0)))
