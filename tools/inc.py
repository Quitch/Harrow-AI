"""python inc.py <games/exp-x> [variant regex] [opp]: average income, fabbers by kind and lost extractors per map, Harrow v opponent"""
import json,glob,os,sys,re
from curve import U,summ
opp=sys.argv[3] if len(sys.argv)>3 else 'Absurd'; rx=re.compile(sys.argv[2] if len(sys.argv)>2 else '.'); R={}
def fab(u):
    o=[0,0,0]
    for p,n in u.items():
        if p in U and 'Fabber' in U[p][13] and 'Mobile' in U[p][13]: o[2 if 'Naval' in U[p][13] else 1 if 'Air' in U[p][13] else 0]+=n
    return o
for r in glob.glob(os.path.join(sys.argv[1],'*','results.json')):
    if not rx.search(os.path.basename(os.path.dirname(r))): continue
    for g in json.load(open(r)):
        s=json.load(open(os.path.join(os.path.dirname(r),g['gid'],'samples.json'))); i=0 if g['a']!=opp else 1
        for t in (180,300,480,600,900):
            x=[q for q in s if abs(q['t']-t)<18]
            if x: R.setdefault(g['map'],{}).setdefault(t,[]).append((summ(x[-1]['units'][i])['inc'],summ(x[-1]['units'][1-i])['inc'],fab(x[-1]['units'][i]),fab(x[-1]['units'][1-i])))
for m in sorted(R):
    o=[]
    for t,v in sorted(R[m].items()):
        n=len(v); a=lambda f:sum(f(q) for q in v)/n
        o.append('%d: %3.0f v %3.0f fab %s v %s'%(t,a(lambda q:q[0]),a(lambda q:q[1]),'/'.join('%.0f'%a(lambda q:q[2][k]) for k in range(3)),'/'.join('%.0f'%a(lambda q:q[3][k]) for k in range(3))))
    print(m[:18].ljust(19),' | '.join(o))
