import json
from stats import res
from lint import SPEC, ev
W="fabrication_bot fabrication_vehicle fabrication_aircraft fabrication_ship fabrication_bot_adv fabrication_vehicle_adv fabrication_aircraft_adv imperial_delta fabrication_bot_combat fabrication_bot_combat_adv orbital_fabrication_bot".split()
P={p.split('/')[-1][:-5]:p for p in SPEC}
st=[p for p,s in SPEC.items() if 'Structure' in s and 'NoBuild' not in s and 'Debug' not in s]
for w in W:
    b=res(P[w]).get('buildable_types',''); print(w,'|',' '.join(sorted(p.split('/')[-1][:-5] for p in st if ev(b,SPEC[p]))))
for f in "bot_factory vehicle_factory air_factory naval_factory bot_factory_adv vehicle_factory_adv air_factory_adv naval_factory_adv".split():
    b=res(P[f]).get('buildable_types',''); print(f,'|',' '.join(sorted(p.split('/')[-1][:-5] for p in SPEC if 'Mobile' in SPEC[p] and ev(b,SPEC[p]))))
