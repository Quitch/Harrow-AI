"""python mains.py <games/exp-x> <opp> [class]: which planet each side's main base is on through a game, from the server's AI log, with the time, the
result, and any planet launch. The main base follows the Commander, so it shows where the Commander went"""
import glob,json,os,re,sys
d,opp=sys.argv[1:3]; only=sys.argv[3] if len(sys.argv)>3 else 'orbital'; CL=json.load(open('classes.json'))
for f in sorted(glob.glob(os.path.join(d,'*','results.json'))):
    g=json.load(open(f))[0]
    if CL.get(g['map'])!=only: continue
    t=0; on={}; H={}; ev=[]; seen=set()
    for l in open(os.path.join(os.path.dirname(f),g['gid'],'stdout.txt'),encoding='utf8',errors='replace'):
        m=re.search(r'AIM sample \{"t":(\d+)',l)
        if m: t=int(m.group(1)); continue
        m=re.search(r'Army: (\S+) - Creating a new base with id (\d+) on planet (\d+)',l)
        if m: on[m.group(1),m.group(2)]=m.group(3); q=(m.group(1),m.group(3)); seen.add(q); continue
        m=re.search(r'Army: (\S+) - Base id (\d+) is now the main base',l)
        if m:
            w='OPP' if m.group(1).startswith(opp) else 'HAR'; p=on.get((m.group(1),m.group(2)),'?'); h=H.setdefault(w,[])
            if not h or h[-1][1]!=p: h.append((t,p))
        if 'Planet Launch initiated' in l: ev.append('LAUNCH %d'%t)
    print('%-11s %-4s %4d'%(g['map'][:11],'LOSS' if g['winner']==opp else 'draw' if g['winner'] in('draw','void') else 'WIN',g['t']),' | '.join(w+' '+' '.join('%d:p%s'%x for x in H.get(w,[])) for w in('HAR','OPP')),' '.join(ev))
