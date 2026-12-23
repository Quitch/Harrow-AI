"""python grow.py <games/exp-x> <variant glob> <opp> [map regex]: every minute by map class: basic/advanced extractors standing and lost, fabbers by kind, defences, both sides (games still running)"""
import json,sys,glob,os,re
from curve import U
from collections import defaultdict
d,v,opp=sys.argv[1:4]; rx=re.compile(sys.argv[4] if len(sys.argv)>4 else '.'); C=json.load(open('classes.json')); A=defaultdict(list)
K=('metal_extractor','metal_extractor_adv')
for f in glob.glob(os.path.join(d,v+'-*-*','results.json')):
    g=json.load(open(f))[0]
    if not rx.search(g['map']): continue
    s=json.load(open(os.path.join(os.path.dirname(f),g['gid'],'samples.json'))); i=0 if g['a']!=opp else 1
    for t in range(120,961,60):
        x=[q for q in s if abs(q['t']-t)<16]
        if not x: continue
        o=[]
        for k in (i,1-i):
            c=defaultdict(int); l=defaultdict(int)
            for p,n in x[-1]['units'][k].items():
                if p not in U: continue
                c[U[p][0]]+=n; T=U[p][13]
                if 'Fabber' in T and 'Commander' not in T: c['fab']+=n; c['afab' if 'Air' in T else 'sfab' if 'Naval' in T else 'lfab']+=n
                if 'Structure' in T and 'Defense' in T: c['def']+=n*U[p][2]
                if 'EnergyProduction' in T and 'Structure' in T: c['pw']+=n*U[p][9+0] if 0 else n*(10 if 'Advanced' in T else 1)
            for p,n in x[-1]['lost'][k].items():
                if p in U: l[U[p][0]]+=n
            o.append([c[K[0]],c[K[1]],l[K[0]],c['afab'],c['sfab'],c['lfab'],c['def']/1000,c['pw']])
        A[C.get(g['map']),t].append(o)
print('class     t   n |  mex adv lost  air sea land  def  pw |  same for the opponent')
for (c,t),L in sorted(A.items()):
    n=len(L); m=lambda j,q: sum(r[j][q] for r in L)/n
    print('%-8s %4d %3d | %s | %s'%(c,t,n,*(' '.join('%4.1f'%m(j,q) for q in range(8)) for j in (0,1))))
