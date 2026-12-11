import json, numpy as np, v6
from v6 import *
pl = optimizar(modelo(20000, tlim=100))
for nm, p in (('sin redondear', pl), ('redondeado', redondear(pl))):
    d = simular(p, detalle=True); R = d['R']
    print(nm, 'cap', round(d['K']['max_capital']), 'aporte', [round(x/1000, 1) for x in R['aporte'][:15]])
    print('   acum', [round(x/1000, 1) for x in R['acum_aporte'][:15]])
    print('   desp', {q: round(float(d['desp'][q][:15].sum())) for q in PK if d['desp'][q][:15].sum() > 1}, 'coord', R['coord'][:12].tolist(), 'mo', [round(x) for x in R['mo_contratada'][:12]])
    print('   L', {a: [round(float(x), 1) for x in d['L'][a][:10]] for a in ('PV', 'CEC', 'POC', 'GAC', 'CHA', 'MAN', 'HUE')})
