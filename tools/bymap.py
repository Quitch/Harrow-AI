"""python bymap.py <games/exp-x> [opp]: outcome per map and variant: W/L with the minute, or ln(value ratio) when undecided"""
import json,glob,os,sys,math
from curve import U,summ
opp=sys.argv[2] if len(sys.argv)>2 else 'Absurd'; R={}; V=[]
val=lambda u:sum(U[p][2]*n for p,n in u.items() if p in U and 'Commander' not in U[p][13])
for d in sorted(glob.glob(os.path.join(sys.argv[1],'*'))):
    v=os.path.basename(d).rsplit('-',2)[0]; f=os.path.join(d,'results.json')
    if not os.path.exists(f): continue
    if v not in V: V.append(v)
    for g in json.load(open(f)):
        s=json.load(open(os.path.join(d,g['gid'],'samples.json'))); i=0 if g['a']!=opp else 1
        a,b=val(s[-1]['units'][i])+300,val(s[-1]['units'][1-i])+300
        w=g['winner']; t=(g['t'] or 0)/60
        R.setdefault(g['map'],{}).setdefault(v,[]).append('L%d'%t if w==opp else '%+.1f'%math.log(a/b) if w in('draw','void') else 'W%d'%t)
print(' '*22+''.join(v.ljust(12) for v in V))
for m in sorted(R): print(m[:21].ljust(22)+''.join(','.join(R[m].get(v,['-'])).ljust(12) for v in V))
