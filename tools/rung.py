"""python rung.py --opp qPlatinum --maps dev --tag p1 --jobs 11 --draw 2400 [--both] name:param=v,... : decided games, W/L by class, paired against the first variant"""
import argparse,json,os,subprocess,sys,threading,queue,math
from collections import defaultdict
from paths import TOOLS as R, WORK as ROOT
PY=sys.executable
ap=argparse.ArgumentParser(); ap.add_argument('v',nargs='+'); ap.add_argument('--opp',default='qPlatinum'); ap.add_argument('--maps',default='dev'); ap.add_argument('--tag',required=True); ap.add_argument('--jobs',type=int,default=11); ap.add_argument('--draw',default='2400'); ap.add_argument('--both',action='store_true'); ap.add_argument('--port',type=int,default=36000)
a=ap.parse_args(); PL=json.load(open(R+'/pools.json')); CL=json.load(open(R+'/classes.json')); maps=PL.get(a.maps) or a.maps.split('|')
from lint import main as lint
Q=queue.Queue(); names=[]; k=0; jobs=[]
for x in a.v:
    n,_,ps=x.partition(':'); names.append(n); d=os.path.join(ROOT,'v',a.tag+'-'+n); os.makedirs(d,exist_ok=True)
    subprocess.check_call([PY,'build.py',d]+[p for p in ps.split(',') if p],cwd=R)
    if lint(d): sys.exit('lint failed: '+n)
for m in maps:
    for seat in ((0,1) if a.both else (0,)):
        for n in names: jobs.append((n,m,seat,k)); k+=1
[Q.put(j) for j in jobs]; res=defaultdict(dict)
def lane():
    while True:
        try: n,m,seat,k=Q.get_nowait()
        except queue.Empty: return
        me,op='v/%s-%s'%(a.tag,n),a.opp; out='exp-%s/%s-0-%d'%(a.tag,n,k); x,y=(me,op) if not seat else (op,me)
        subprocess.run([PY,'play.py','--a',x,'--b',y,'--maps',m,'--jobs','1','--half','--out',out,'--draw',a.draw,'--wall','2400','--port',str(a.port+4*k)],cwd=R,stdout=subprocess.DEVNULL)
        g=json.load(open(os.path.join(ROOT,'games',out,'results.json')))[0]; res[n][m,seat]=1 if g['winner']==me else 0 if g['winner']==op else .5
ts=[threading.Thread(target=lane) for _ in range(a.jobs)]; [t.start() for t in ts]; [t.join() for t in ts]
b=res[names[0]]
for n in names:
    S=res[n]; c=defaultdict(list); [c[CL.get(m,'?')].append(v) for (m,s),v in S.items()]; D=[S[q]-b[q] for q in S if q in b]; mu=sum(D)/len(D); se=(sum((x-mu)**2 for x in D)/max(1,len(D)-1)/len(D))**.5
    print('%-10s %.1f of %d = %.0f%%  | %s | v first %+.2f +-%.2f'%(n,sum(S.values()),len(S),100*sum(S.values())/len(S),'  '.join('%s %.1f/%d'%(q,sum(v),len(v)) for q,v in sorted(c.items())),mu,se))
    print('      ',' '.join('%s%s'%(m[:7],{1:'+',0:'-',.5:'='}[v]) for (m,s),v in sorted(S.items())))
