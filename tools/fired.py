"""python fired.py <games/out>: per game, count of the special buildings and units on both sides every 4 min, and whether special platoons formed"""
import json,sys,os,glob,re
from curve import U
K=['nuke_launcher','anti_nuke_launcher','ion_defense','orbital_launcher','orbital_fighter','teleporter','naval_factory','naval_factory_adv','vehicle_factory_adv','air_factory_adv','energy_plant_adv','orbital_fabrication_bot','unit_cannon','radar_satellite']
for f in sorted(glob.glob(sys.argv[1]+'/0*/stdout.txt')):
    S=[]
    for l in open(f,encoding='utf8',errors='replace'):
        m=re.search(r'AIM sample (.*)$',l)
        if m: S.append(json.loads(m.group(1)))
        m=re.search(r'AIM result (.*)$',l)
        if m: r=json.loads(m.group(1)); print('RESULT',r['t'],r['defeated'])
    print('==',f.split(os.sep)[-2])
    me=int(sys.argv[2]) if len(sys.argv)>2 else 0
    for x in S[::8]+S[-1:]:
        o=[]
        for i in (me,1-me):
            c={U[p][0]:n for p,n in x['units'][i].items() if p in U}; o.append(' '.join('%s:%d'%(k.replace('_launcher','L').replace('factory','fac').replace('orbital','orb'),c[k]) for k in K if c.get(k)))
        v=[sum(U[p][2]*n for p,n in x['units'][i].items() if p in U and 'Commander' not in U[p][13])/1000 for i in (me,1-me)]
        print('%5d %4.0fk %s\n      %4.0fk %s'%(x['t'],v[0],o[0],v[1],o[1]))
