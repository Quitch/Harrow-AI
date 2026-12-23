import json,sys,glob,os
# timeline of unit counts for one side: python tl.py <game dir> <side> [tmax]
s=json.load(open(os.path.join(sys.argv[1],'samples.json'))); side=int(sys.argv[2]); tm=int(sys.argv[3]) if len(sys.argv)>3 else 9999
for x in s:
    if x['t']>tm: break
    print(x['t'],' '.join('%s:%d'%(p.split('/')[-1].split('.')[0],n) for p,n in sorted(x['units'][side].items()) if 'imperial' not in p))
