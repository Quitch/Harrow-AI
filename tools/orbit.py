"""python orbit.py <games/exp-x> <variant glob> <opp> [t,t]: average number of orbital and strategic units on each side over time, by map"""
import glob,json,os,sys
from collections import Counter,defaultdict
d,gl,opp=sys.argv[1:4]; ts=[int(x) for x in (sys.argv[4] if len(sys.argv)>4 else '600,900,1200,1500,1800').split(',')]; A=defaultdict(Counter)
K=dict(pad='orbital_launcher',yard='orbital_factory',ofab='orbital_fabrication_bot',avgr='orbital_fighter',beam='orbital_laser',rail='orbital_railgun',omega='orbital_battleship',gate='teleporter',cann='unit_cannon',nuke='nuke_launcher',anti='anti_nuke_launcher',umb='ion_defense',halley='delta_v_engine')
for f in glob.glob(os.path.join(d,gl,'results.json')):
    for g in json.load(open(f)):
        i=0 if g['a']!=opp else 1; s=json.load(open(os.path.join(os.path.dirname(f),g['gid'],'samples.json')))
        for t in ts:
            x=[q for q in s if abs(q['t']-t)<16]
            if x:
                for w,k in (('HAR',i),('OPP',1-i)):
                    a=A[g['map'],t,w]; a['n']+=1
                    for u,c in x[-1]['units'][k].items():
                        for n,p in K.items():
                            if u.endswith('/'+p+'.json'): a[n]+=c
for m,t,w in sorted(A): a=A[m,t,w]; print('%-10s %4d %s n%-3d'%(m[:10],t,w,a['n'])+' '.join('%s %.1f'%(n,a[n]/a['n']) for n in K if a[n]))
