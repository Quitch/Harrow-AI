"""python conv.py <games/exp-x> <variant prefix> <opp> [t,t]: per game, army and total value ratio at each time, and who won"""
import json,sys,glob,os
from curve import U
d,v,opp=sys.argv[1:4]; T=[int(x) for x in (sys.argv[4] if len(sys.argv)>4 else '480,720,960,1200,1500').split(',')]
C=json.load(open('classes.json')); R=[]
def w(u):
    a=t=0
    for p,n in u.items():
        if p not in U: continue
        ty=U[p][13]
        if 'Commander' in ty: continue
        t+=U[p][2]*n
        if 'Mobile' in ty and 'Offense' in ty: a+=U[p][2]*n
    return a/1000,t/1000
for f in glob.glob(os.path.join(d,v+'-0-*','results.json')):
    for g in json.load(open(f)):
        i=0 if g['a']!=opp else 1; s=json.load(open(os.path.join(os.path.dirname(f),g['gid'],'samples.json'))); o=[]
        for t in T:
            x=[q for q in s if abs(q['t']-t)<16]
            if not x: o.append('%-13s'%''); continue
            a,b=w(x[-1]['units'][i]),w(x[-1]['units'][1-i]); o.append('%5.1f/%5.1f %s'%(a[0],b[0],'+' if a[1]>1.15*b[1] else '-' if b[1]>1.15*a[1] else '='))
        R.append((C.get(g['map'],'?'),g['map'],'WIN ' if g['winner'] not in(opp,'draw') else 'loss' if g['winner']==opp else 'draw',g['t'],o))
print(' '*36+'  '.join('%-13s'%t for t in T)); [print('%-7s %-16s %s %5d  %s'%(a,b[:16],c,t,'  '.join(o))) for a,b,c,t,o in sorted(R)]
