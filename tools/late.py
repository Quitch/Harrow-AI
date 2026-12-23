"""python late.py <game dir> [opp]: value by group for both sides every 2 min"""
import json,sys,os
from curve import U
from collections import Counter
d=sys.argv[1]; opp=sys.argv[2] if len(sys.argv)>2 else 'Absurd'
r=[g for g in json.load(open(os.path.join(os.path.dirname(d.rstrip('/\\')),'results.json')))][0]; i=0 if r['a']!=opp else 1
s=json.load(open(os.path.join(d,'samples.json')))
def grp(p):
    n,t=U[p][0],U[p][13]
    if 'Commander' in t: return None
    if 'nuke' in n: return 'nuke!'
    if 'Structure' in t:
        if 'MetalProduction' in t: return 'mex'
        if 'EnergyProduction' in t: return 'pwr'
        if 'Factory' in t: return 'fac2' if 'Advanced' in t else 'fac'
        return 'orbS' if 'Orbital' in t else 'def'
    if 'Fabber' in t: return 'fab'
    for a,b in (('Orbital','orb'),('Air','air'),('Naval','sea')):
        if a in t: return b
    return 'land2' if 'Advanced' in t else 'land'
print(r['map'],r['winner'],r['t'])
for k,x in enumerate(s):
    if k%4 and k!=len(s)-1: continue
    o=[]
    for j in (i,1-i):
        c=Counter()
        for p,n in x['units'][j].items():
            if p in U:
                g=grp(p)
                if g: c[g]+=n*U[p][2]
        o.append(' '.join('%s %.1f'%(g,c[g]/1000) for g in 'mex pwr fac fac2 fab def land land2 air sea orb orbS nuke!'.split() if c[g]>=100))
    print('%5d | %s\n      | %s'%(x['t'],*o))
