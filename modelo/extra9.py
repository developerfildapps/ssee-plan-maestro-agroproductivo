import sys, json, numpy as np, v9
from v9 import *
caso = sys.argv[1]
if caso == 'bosque': v9.escenario9('cen', 'med', True)
elif caso == 'enpie125': v9.escenario9('cen', 'med'); PROD['cerdo']['s2'] = 1.25 * v8.LB / 0.75
elif caso == 'enpie125_ref': v9.escenario9('cen', 'ref'); PROD['cerdo']['s2'] = 1.25 * v8.LB / 0.75
m = modelo81(PISO); m['tlim'] = 150
pl = redondear(optimizar(m)); o = informe(pl); k = o['K']; ac = np.cumsum(o['R']['aporte'])
print(caso, 'reg', round(o['regimen']), 'cob', round(o['regimen']/4950, 1), 'VAN', round(k['van_aporte']), 'TIR', round(v9.tir(o['R']['aporte'])*100, 1), 'pico', round(-ac.min()), 'inv10', round(k['inv_10a']), 'PV', o['pv'], 'jorc', round(o['jorc_reg']), 'ventas', round(o['ventas_reg']))
print('   L', {a: o['L'][a][-1] for a in AK if o['L'][a][-1] > 0})
print('   v2 cerdo', round(np.mean(o['v2']['cerdo'][15:25])), 'canap', round(np.mean(o['v2']['canap'][15:25])))
json.dump(o, open(f'/home/claude/v9/res_extra_{caso}.json', 'w'))
