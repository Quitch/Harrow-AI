import json,os
from paths import LOCAL, MEDIA as M
C={}; FACTIONS=[f for f in ('legion','bugs','exiles') if os.path.isdir(os.path.join(LOCAL,'src',f))]
def load(p):
    """A spec from the game, or from the first faction mod that has it: a faction's changes to the game's own units are left out."""
    if p in C: return C[p]
    r=p.lstrip('/')
    for f in [os.path.join(M,r.replace('pa/','pa_ex1/',1)),os.path.join(M,r)]+[os.path.join(LOCAL,'src',x,r) for x in FACTIONS]:
        if os.path.exists(f):
            C[p]=json.load(open(f,encoding='utf-8-sig')); return C[p]
    return {}
def unit_list(f=None):
    """The game's unit list, or the units that a faction mod adds to it"""
    own=load('/pa/units/unit_list.json')['units']
    if not f: return own
    return [u for u in json.load(open(os.path.join(LOCAL,'src',f,'pa/units/unit_list.json'),encoding='utf-8-sig'))['units'] if u not in own]
def merge(a,b):
    o=dict(a)
    for k,v in b.items():
        o[k]=merge(o[k],v) if isinstance(v,dict) and isinstance(o.get(k),dict) else v
    return o
def res(p):
    s=load(p); b=s.get('base_spec')
    return merge(res(b),s) if b else s
def dps(tool):
    t=res(tool) if isinstance(tool,str) else tool
    am=t.get('ammo_id'); 
    if isinstance(am,list): am=am[0].get('id') if am and isinstance(am[0],dict) else (am[0] if am else None)
    a=res(am) if am else {}
    return (t.get('rate_of_fire') or 0)*((a.get('damage') or 0)+(a.get('splash_damage') or 0)), t.get('max_range') or 0, t.get('target_layers') or a.get('target_layers') or []
if __name__=='__main__':
    rows=[]
    for p in unit_list()+[u for f in FACTIONS for u in unit_list(f)]:
        u=res(p); ty=[x.replace('UNITTYPE_','') for x in u.get('unit_types',[])]
        if 'Commander' in ty and 'imperial_delta' not in p: continue
        d=0;r=0;arm=0;ae=0;ly=set()
        for t in u.get('tools') or []:
            sp=t.get('spec_id')
            if not sp: continue
            T=res(sp)
            if 'build_arm' in sp or T.get('tool_type')=='TOOL_BuildArm':
                cd=T.get('construction_demand') or {}; arm=max(arm,cd.get('metal') or 0); ae=max(ae,cd.get('energy') or 0)
            elif T.get('tool_type')=='TOOL_Weapon' or 'ammo_id' in T:
                x=dps(sp); d+=x[0]; r=max(r,x[1]); ly|=set(l.replace('WL_','') for l in x[2])
        pr=u.get('production') or {}; co=u.get('consumption') or {}
        rows.append((p.split('/')[-1][:-5],p,u.get('build_metal_cost') or 0,u.get('max_health') or 0,round(d),round(r),round((u.get('navigation') or {}).get('move_speed') or 0),arm,ae,pr.get('metal') or 0,pr.get('energy') or 0,co.get('energy') or 0,sorted(ly),ty,u.get('buildable_types','')))
    out=os.path.join(LOCAL,'units.json')
    with open(out+'.new','w') as f: json.dump(rows,f)
    os.replace(out+'.new',out)
    for r in rows:
        if not {'Custom58','Custom1','Custom2','Custom6'}&set(r[13]) and 'Commander' not in r[13] : flag='!'
        else: flag=''
        print(flag+r[0],int(r[2]),int(r[3]),'d%d r%d s%d'%(r[4],r[5],r[6]),('arm%g/%g'%(r[7],r[8]) if r[7] else ''),('+%gm+%ge'%(r[9],r[10]) if r[9] or r[10] else ''),('-%ge'%r[11] if r[11] else ''),'/'.join(r[12]),','.join(t for t in r[13] if t not in('Custom58','FactoryBuild','Important')))
