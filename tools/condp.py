"""python condp.py <stdout.txt> <item regex> [planet regex] [seconds]: like conds.py but one row per planet: true/false counts of each debug condition by time slice"""
import re,sys
from collections import OrderedDict
t=0; R=OrderedDict(); it=re.compile(sys.argv[2]); pl=re.compile(sys.argv[3] if len(sys.argv)>3 else '.'); step=int(sys.argv[4]) if len(sys.argv)>4 else 150
for l in open(sys.argv[1],encoding='utf8',errors='replace'):
    m=re.search(r'AIM sample {"t":(\d+)',l)
    if m: t=int(m.group(1)); continue
    m=re.search(r' - \S+_\d (.+?) Harrow (.+) (\w+) (true|false)$',l.rstrip())
    if m and it.search(m.group(2)) and pl.search(m.group(1)): R.setdefault((m.group(2),m.group(1),m.group(3)),{}).setdefault(t//step,[0,0])[m.group(4)=='false']+=1
    m=re.search(r'BuildItem \[Harrow ([^\]]*)\] failed: (.*)$',l.rstrip())
    if m and it.search(m.group(1)): R.setdefault((m.group(1),'-','FAILED '+m.group(2)[:50]),{}).setdefault(t//step,[0,0])[0]+=1
for k in sorted(R): print('%-16s %-11s %-40s'%k,' '.join('%d:%d/%d'%(b*step,*R[k][b]) for b in sorted(R[k])))
