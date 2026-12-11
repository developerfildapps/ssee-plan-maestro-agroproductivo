import sys, json, numpy as np, v6
from v6 import *
out = {}
for nombre, tope, ks in (('V20', 20000, (11000, 7000)), ('V50', 50000, (31000, 22000)), ('V100', 100000, (93000, 80000))):
    for K in ks:
        pl = redondear(optimizar(modelo(K))); o = informe(pl); k = o['K']
        print(nombre, 'Kopt', K, 'reg', round(o['regimen']), 'cob', round(o['cob']*100, 1), 'VAN', round(k['van_aporte']), 'inv1', round(k['inv_inicial']), 'inv2', round(k['inv_2a']), 'inv10', round(k['inv_10a']), 'cap', round(k['max_capital']), 'PV', o['pv'], flush=True)
        if k['max_capital'] <= tope * 1.02:
            out[nombre] = o; json.dump(out, open('res_caps.json', 'w'), indent=1); break
