"""python nuked.py <game dir>...: silo events (loaded, fired) and enemy losses around them, for debug games"""
import sys,re,json
for d in sys.argv[1:]:
    t=0; full=None; prev=None; out=[]; L0=0
    for l in open(d.rstrip('/')+'/stdout.txt',encoding='utf8',errors='replace'):
        m=re.search(r'AIM sample (.*)$',l)
        if m:
            o=json.loads(m.group(1)); t=o['t']; n=[sum(c for p,c in o['units'][0].items() if 'nuke_launcher/' in p and 'anti' not in p),sum(o['units'][1].values())]; L=sum(o['lost'][1].values())
            if prev and n[0]!=prev[0]: out.append('%d silos %d'%(t,n[0]))
            if L-L0>=12: out.append('%d enemy lost %d (left %d)'%(t,L-L0,n[1]))
            L0=L; prev=n; continue
        m=re.search(r'Harrow Rocket FactoryHasOpenSlot (true|false)',l)
        if m and m.group(1)!=full: full=m.group(1); out.append('%d slot %s'%(t,'open' if full=='true' else 'FULL'))
        m=re.search(r'AIM result {"t":(\d+),"defeated":(\[.*?\])',l)
        if m: out.append('RESULT %s %s'%m.groups())
    print(d,'\n   ',' | '.join(out))
