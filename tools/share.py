"""python share.py <games/exp-x> <variant glob> <opp> [t,t] [map]: metal made into units and buildings (standing + lost) by group and map class, both sides, average per game. "map" lists the hybrid maps one by one"""
import json,glob,os,sys
from collections import Counter,defaultdict
from curve import U
d,gl,opp=sys.argv[1:4]; ts=[int(x) for x in (sys.argv[4] if len(sys.argv)>4 else '240,360,480,600').split(',')]; CL=json.load(open('classes.json')); A=defaultdict(Counter)
def group(T):
    if 'Commander' in T: return None
    if 'Fabber' in T and 'Mobile' in T: return 'fabAir' if 'Air' in T else 'fab'
    if 'MetalProduction' in T: return 'mex2' if 'Advanced' in T else 'mex'
    if 'EnergyProduction' in T: return 'power'
    if 'Factory' in T: return 'fac2' if 'Advanced' in T else 'fac'
    if 'Structure' in T: return 'def' if 'Defense' in T else 'other'
    if 'Mobile' in T: return 'armyAir' if 'Air' in T else 'armySea' if 'Naval' in T else 'army2' if 'Advanced' in T else 'army'
    return 'other'
for f in glob.glob(os.path.join(d,gl+'-*','results.json')):
    g=json.load(open(f))[0]; c=CL.get(g['map'],'?'); c=g['map'][:8] if len(sys.argv)>5 and c=='hybrid' else c; i=0 if g['a']!=opp else 1; s=json.load(open(os.path.join(os.path.dirname(f),g['gid'],'samples.json')))
    for t in ts:
        x=[q for q in s if abs(q['t']-t)<16]
        if not x: continue
        for w,k in (('HAR',i),('OPP',1-i)):
            a=A[c,t,w]; a['n']+=1
            for D in (x[-1]['units'][k],x[-1]['lost'][k]):
                for p,v in D.items():
                    if p in U and group(U[p][13]): a[group(U[p][13])]+=v*U[p][2]/1000
G=['mex','mex2','power','fac','fac2','fab','fabAir','def','other','army','army2','armyAir','armySea']
print('%-8s %4s %3s %6s | '%('class','t','','total')+' '.join('%7s'%x for x in G))
for c,t,w in sorted(A):
    a=A[c,t,w]; n=a['n']; print('%-8s %4d %s %5.1fk | '%(c,t,w,sum(a[x] for x in G)/n)+' '.join('%7.1f'%(a[x]/n) for x in G))
