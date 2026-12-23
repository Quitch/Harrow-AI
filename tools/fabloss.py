"""Metal lost in fabbers and extractors as a share of all metal lost, by class and time."""
import json,glob,os,sys
from collections import Counter,defaultdict
from curve import U
d,gl,opp=sys.argv[1:4]; CL=json.load(open('classes.json')); A=defaultdict(Counter)
for f in glob.glob(os.path.join(d,gl+'-*','results.json')):
    g=json.load(open(f))[0]; c=CL.get(g['map'],'?'); i=0 if g['a']!=opp else 1; s=json.load(open(os.path.join(os.path.dirname(f),g['gid'],'samples.json')))
    for t in (420,660,900):
        x=[q for q in s if abs(q['t']-t)<16]
        if not x: continue
        for w,k in (('HAR',i),('OPP',1-i)):
            a=A[c,t,w]; a['n']+=1
            for p,v in x[-1]['lost'][k].items():
                if p not in U: continue
                T=U[p][13]; m=U[p][2]*v/1000
                a['all']+=m
                if 'Fabber' in T and 'Mobile' in T and 'Commander' not in T: a['fab']+=m; a['nf']+=v
                elif 'MetalProduction' in T: a['mex']+=m
                elif 'Mobile' in T: a['army']+=m
                else: a['str']+=m
for k in sorted(A): a=A[k]; n=a['n']; print('%-8s %4d %s n=%2d lost %.1fk: army %.1f fabbers %.1f (%.1f units) extractors %.1f other buildings %.1f'%(*k,n,a['all']/n,a['army']/n,a['fab']/n,a['nf']/n,a['mex']/n,a['str']/n))
