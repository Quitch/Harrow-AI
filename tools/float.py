"""python float.py <variant:params> ... --maps "A|B" [--draw S]: share of time with metal above 75%/25% and energy storage above 10%, per 60 s, averaged over maps (economy bottleneck)"""
import sys,os,subprocess,re,collections,json
R=os.path.dirname(os.path.abspath(__file__)); PY=sys.executable; av=sys.argv[1:]
def opt(n,d):
    if n in av: i=av.index(n); v=av[i+1]; del av[i:i+2]; return v
    return d
maps=opt('--maps','Canyon|Roc|Skaro|Bayrange|Haze|Rotunda'); draw=opt('--draw','720'); opp=opt('--opp','Absurd'); port=int(opt('--port','29000')); jobs=opt('--jobs','6')
show='--show' in av; av=[q for q in av if q!='--show']; ps=[]
for k,v in enumerate(av):
    n,_,p=v.partition(':')
    if show: ps.append((n,None)); continue
    d=os.path.join(R,'..','v','fl-'+n); os.makedirs(d,exist_ok=True)
    subprocess.check_call([PY,'build.py',d,'probe=1']+[q for q in p.split(',') if q],cwd=R)
    ps.append((n,subprocess.Popen([PY,'play.py','--a','v/fl-'+n,'--b',opp,'--maps',maps,'--jobs',jobs,'--out','fl/'+n,'--half','--draw',draw,'--sample','20','--debug','--wall','600','--port',str(port+100*k)],cwd=R,stdout=subprocess.DEVNULL)))
for n,p in ps: p and p.wait()
from curve import summ,U
val=lambda u:sum(U[p][2]*n for p,n in u.items() if p in U and 'Commander' not in U[p][13])
for n,_ in ps:
    B=collections.defaultdict(lambda:collections.defaultdict(lambda:[0,0])); inc=collections.defaultdict(list); mk=collections.defaultdict(list)
    root=os.path.join(R,'..','games','fl',n)
    for g in os.listdir(root):
        f=os.path.join(root,g,'stdout.txt')
        if not os.path.exists(f): continue
        T=0
        for l in open(f,encoding='utf8',errors='replace'):
            m=re.search(r'AIM sample \{"t":(\d+)',l)
            if m: T=int(m[1]); continue
            m=re.search(r'Harrow Probe (M25|M75|E10) (?!PlanetCount)\w+ (true|false)',l)
            if m: B[T//60*60][m[1]][m[2]=='true']+=1
        for x in json.load(open(os.path.join(root,g,'samples.json'))): inc[int(x['t'])//60*60].append((summ(x['units'][0])['inc'],summ(x['units'][1])['inc'])); L=x.get('lost') or [{},{}]; mk[int(x['t'])//60*60].append((val(x['units'][0])+val(L[0]),val(x['units'][1])+val(L[1])))
    print(n)
    for k in ('M25','M75','E10'): print('  %s '%k+' '.join('%4d'%(100*B[t][k][1]/max(1,sum(B[t][k]))) for t in sorted(B)))
    for i,k in ((0,'mad'),(1,'foe')): print('  %s '%k+' '.join('%4.0f'%(sum(q[i] for q in mk[t])/max(1,len(mk[t]))/100) for t in sorted(B)))
    for i,k in ((0,'inc'),(1,'foe')): print('  %s '%k+' '.join('%4d'%(sum(q[i] for q in inc[t])/max(1,len(inc[t]))) for t in sorted(B)))
