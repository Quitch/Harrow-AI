"""python endings.py <games/exp-x> <variant glob> <opp> [class]: how each lost game stood just before the Commander died. Army values in thousands of metal by
domain, mine v theirs, and "SNIPE" when my standing army (land, sea and air) was at least 0.8 of theirs: the Commander died in a game that was not lost"""
import glob,json,os,sys
from collections import Counter,defaultdict
from curve import U
d,gl,opp=sys.argv[1:4]; only=sys.argv[4] if len(sys.argv)>4 else None; CL=json.load(open('classes.json')); N=defaultdict(Counter)
def dom(T):
    if 'Commander' in T or 'Fabber' in T: return None
    if 'Structure' in T: return 'nuke' if 'Nuke' in T else 'fac' if 'Factory' in T else 'mex' if 'MetalProduction' in T else None
    if 'Mobile' not in T: return None
    for a in ('Orbital','Air','Naval'):
        if a in T: return {'Orbital':'orb','Air':'air','Naval':'sea'}[a]
    return 'land'
for f in sorted(glob.glob(os.path.join(d,gl+'-*','results.json'))):
    g=json.load(open(f))[0]; c=CL.get(g['map'],'?')
    if g['winner']!=opp or (only and c!=only): continue
    i=0 if g['a']!=opp else 1; s=json.load(open(os.path.join(os.path.dirname(f),g['gid'],'samples.json'))); x=s[-1]; v=[Counter(),Counter()]; top=Counter()
    for j,k in ((0,i),(1,1-i)):
        for p,n in x['units'][k].items():
            if p in U and dom(U[p][13]):
                v[j][dom(U[p][13])]+=n*U[p][2]/1000
                if j and dom(U[p][13]) in('orb','air','sea','land','nuke'): top[U[p][0]]+=n
    a,b=(sum(q[z] for z in('land','sea','air')) for q in v); kind='SNIPE' if a>=.8*b else 'close' if a>=.45*b else 'lost'; N[c][kind]+=1
    print('%-18s %5d %-5s '%(g['map'][:18],g['t'],kind)+' '.join('%s %.1f/%.1f'%(z,v[0][z],v[1][z]) for z in('mex','fac','land','sea','air','orb','nuke') if v[0][z]+v[1][z]>.1)+' | '+' '.join('%s %d'%q for q in top.most_common(6)))
for c in N: print(c,dict(N[c]))
