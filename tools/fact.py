"""python fact.py --opp qPlatinum --maps wet --tag p7 --base "a=1,b=2" M:x=1,y=2 F:z=3 ... : two-level factorial series.
Every factor is on in half the versions, so every game counts for every factor. With k factors it plays the half design 2^(k-1), where the last
factor's level is the product of the others: with five, no effect is mixed with another effect of one or two factors. Seats alternate by version and map."""
import argparse,itertools,json,os,queue,subprocess,sys,threading
from collections import defaultdict
from paths import TOOLS as R, WORK as ROOT
from lint import main as lint
PY=sys.executable
ap=argparse.ArgumentParser(); ap.add_argument('f',nargs='+'); ap.add_argument('--opp',default='qPlatinum'); ap.add_argument('--maps',default='wet'); ap.add_argument('--tag',required=True); ap.add_argument('--base',default='')
ap.add_argument('--jobs',type=int,default=11); ap.add_argument('--draw',default='2400'); ap.add_argument('--port',type=int,default=23100); ap.add_argument('--both',action='store_true'); ap.add_argument('--full',action='store_true'); ap.add_argument('--show',action='store_true')
a=ap.parse_args(); PL=json.load(open(os.path.join(R,'pools.json'))); CL=json.load(open(os.path.join(R,'classes.json'))); maps=PL.get(a.maps) or a.maps.split('|')
F=[x.partition(':') for x in a.f]; k=len(F); arms=[]
for v in itertools.product((0,1),repeat=k if a.full else k-1):
    if not a.full: v=v+((sum(v)+k)%2,)
    arms.append(v)
name=lambda v:'x'+''.join(map(str,v)); jobs=[]; n=0
for i,v in enumerate(arms):
    d=os.path.join(ROOT,'v',a.tag+'-'+name(v)); ps=dict(p.split('=',1) for p in a.base.split(',') if p)
    for on,(_,_,x) in zip(v,F):
        if on: ps.update(p.split('=',1) for p in x.split(','))
    if not a.show:
        os.makedirs(d,exist_ok=True); subprocess.check_call([PY,'build.py',d]+['%s=%s'%q for q in ps.items()],cwd=R)
        if lint(d): sys.exit('lint failed: '+name(v))
for j,m in enumerate(maps):
    for i,v in enumerate(arms):
        for s in ((0,1) if a.both else ((sum(v[:3])+j)%2,)): jobs.append((v,m,s,n)); n+=1
Q=queue.Queue(); [Q.put(j) for j in jobs]; res=[]
where=lambda v,n:'exp-%s/%s-0-%d'%(a.tag,name(v),n)
def read(v,m,s,n):
    f=os.path.join(ROOT,'games',where(v,n),'results.json')
    if not os.path.exists(f): return
    w=json.load(open(f))[0]['winner']; me='v/%s-%s'%(a.tag,name(v)); res.append((v,m,1 if w==me else 0 if w==a.opp else .5))
def lane():
    while True:
        try: v,m,s,n=Q.get_nowait()
        except queue.Empty: return
        me='v/%s-%s'%(a.tag,name(v)); x,y=(me,a.opp) if not s else (a.opp,me)
        subprocess.run([PY,'play.py','--a',x,'--b',y,'--maps',m,'--jobs','1','--half','--out',where(v,n),'--draw',a.draw,'--wall','2400','--port',str(a.port+4*n)],cwd=R,stdout=subprocess.DEVNULL); read(v,m,s,n)
if a.show: [read(*j) for j in jobs]
else: ts=[threading.Thread(target=lane) for _ in range(a.jobs)]; [t.start() for t in ts]; [t.join() for t in ts]
def line(label,rows):
    print('%s: %.1f of %d = %.0f%%'%(label,sum(r[2] for r in rows),len(rows),100*sum(r[2] for r in rows)/max(1,len(rows))))
    pm=defaultdict(list); [pm[r[1]].append(r[2]) for r in rows]; mean={m:sum(x)/len(x) for m,x in pm.items()}
    def eff(sign):
        on=[r[2]-mean[r[1]] for r in rows if sign(r[0])]; off=[r[2]-mean[r[1]] for r in rows if not sign(r[0])]
        if len(on)<2 or len(off)<2: return None
        q=lambda x:sum((z-sum(x)/len(x))**2 for z in x)/(len(x)-1)/len(x)
        return sum(on)/len(on)-sum(off)/len(off),(q(on)+q(off))**.5
    for i in range(k):
        e=eff(lambda v:v[i]); print('   %-6s %+4.0f%% +-%.0f'%(F[i][0],100*e[0],100*e[1])) if e else None
    if label=='all' and k>2:
        for i,j in itertools.combinations(range(k),2):
            e=eff(lambda v:v[i]==v[j])
            if e and abs(e[0])>1.5*e[1]: print('   %s x %s %+4.0f%% +-%.0f'%(F[i][0],F[j][0],100*e[0],100*e[1]))
line('all',res)
for c in sorted(set(CL.get(r[1],'?') for r in res)): line(c,[r for r in res if CL.get(r[1],'?')==c])
for v in arms: x=[r[2] for r in res if r[0]==v]; print('  ',name(v),'%.1f/%d'%(sum(x),len(x)),end='')
print()
