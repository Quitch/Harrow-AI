"""python conds.py <stdout.txt> <item regex>: debug conditions per item and minute (true/false), and why items failed"""
import re,sys
from collections import defaultdict,OrderedDict
t=0; R=OrderedDict()
for l in open(sys.argv[1],encoding='utf8',errors='replace'):
    m=re.search(r'AIM sample {"t":(\d+)',l)
    if m: t=int(m.group(1)); continue
    m=re.search(r' (Harrow .*?) (\w+) (true|false)$',l.rstrip())
    if m and re.search(sys.argv[2],m.group(1)): k=(m.group(1),m.group(2)); R.setdefault(k,defaultdict(lambda:[0,0]))[t//30][m.group(3)=='false']+=1
    m=re.search(r'BuildItem \[(Harrow [^\[\]]*)\] condition \[(\w+)\] returned false',l)
    if m and re.search(sys.argv[2],m.group(1)): k=(m.group(1),'STOPPED BY '+m.group(2)); R.setdefault(k,defaultdict(lambda:[0,0]))[t//30][0]+=1
    m=re.search(r'BuildItem \[(Harrow [^\[\]]*)\] failed: (.*)$',l.rstrip())
    if m and re.search(sys.argv[2],m.group(1)): k=(m.group(1),'FAILED '+m.group(2)[:45]); R.setdefault(k,defaultdict(lambda:[0,0]))[t//30][0]+=1
for k in sorted(R): print('%-30s %-48s'%k,' '.join('%d:%d/%d'%(b*30,*R[k][b]) for b in sorted(R[k])))
