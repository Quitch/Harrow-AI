"""Fabbers alive by kind, and ever made, against extractors: python fabs.py <games/exp-x> <glob> <opp> <map regex>"""
import json,glob,os,sys,re
from collections import Counter
from curve import U
d,gl,opp,rx=sys.argv[1:5]; ts=(180,300,420,540,660,780,900)
A={}; n=Counter()
for f in glob.glob(os.path.join(d,gl+'-*','results.json')):
    g=json.load(open(f))[0]
    if not re.search(rx,g['map']): continue
    i=0 if g['a']!=opp else 1; s=json.load(open(os.path.join(os.path.dirname(f),g['gid'],'samples.json')))
    for t in ts:
        x=[q for q in s if abs(q['t']-t)<16]
        if not x: continue
        for j,k in ((0,i),(1,1-i)):
            n[j,t]+=1; c=A.setdefault((j,t),Counter())
            for w,D in (('',x[-1]['units'][k]),('L',x[-1]['lost'][k])):
                for p,v in D.items():
                    if p not in U: continue
                    T=U[p][13]
                    if 'Fabber' in T and 'Mobile' in T and 'Commander' not in T: c[('ship' if 'Naval' in T else 'air' if 'Air' in T else 'land')+('2' if 'Advanced' in T else '')+w]+=v
                    if 'MetalProduction' in T or 'metal_extractor' in p: c['mex'+w]+=v
for t in ts:
    for j,w in ((0,'HAR'),(1,'OPP')):
        m=max(1,n[j,t]); c=A.get((j,t),Counter())
        print('%4d %s n=%2d basic alive: land %.1f air %.1f ship %.1f = %.1f | 0.6*mex %.1f mex %.1f | lost land %.1f air %.1f ship %.1f'%(t,w,n[j,t],c['land']/m,c['air']/m,c['ship']/m,(c['land']+c['air']+c['ship'])/m,.6*c['mex']/m,c['mex']/m,c['landL']/m,c['airL']/m,c['shipL']/m))
