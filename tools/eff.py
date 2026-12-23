"""python eff.py <variant dir glob> [opp]: metal that extractors gave against metal turned into units and buildings, by 2-minute window and side"""
import json,glob,os,sys
from curve import U
from collections import defaultdict
pat=sys.argv[1]; opp=sys.argv[2] if len(sys.argv)>2 else 'qUber'; W=120
prod={p:u[9] for p,u in U.items() if u[9]}; I=defaultdict(lambda:[0,0,0,0,0]); M=defaultdict(lambda:[0,0,0,0])
for r in glob.glob(pat+'/results.json'):
    for g in json.load(open(r)):
        s=json.load(open(os.path.join(os.path.dirname(r),g['gid'],'samples.json'))); i=0 if g["a"]!=opp else 1; mp=g['map']
        for a,b in zip(s,s[1:]):
            dt=b['t']-a['t']; w=int(a['t']//W)*W
            for j,k in ((0,i),(1,1-i)):
                inc=lambda x: 20+sum(prod.get(p,0)*c for p,c in x['units'][k].items() if 'Commander' not in (U[p][13] if p in U else []))
                made=lambda x: sum(c*U[p][2] for D in (x['units'][k],x['lost'][k]) for p,c in D.items() if p in U and 'Commander' not in U[p][13])
                g1=(inc(a)+inc(b))/2*dt; m1=made(b)-made(a); I[w][2*j]+=g1; I[w][2*j+1]+=m1; M[mp][2*j]+=g1 if a['t']>240 else 0; M[mp][2*j+1]+=m1 if a['t']>240 else 0
            I[w][4]+=dt
for w in sorted(I):
    x=I[w]; print('%5d  HAR income %5.0f/s used %4.0f%% | OPP income %5.0f/s used %4.0f%%'%(w,x[0]/x[4],100*x[1]/x[0],x[2]/x[4],100*x[3]/x[2]))
print('  '.join('%s %.0f/%.0f'%(m,100*x[1]/x[0],100*x[3]/x[2]) for m,x in sorted(M.items())))
