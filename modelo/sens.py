import sys, json, numpy as np, v6
from v6 import *
out = {}
DIR = [p for p in PK if PROD[p].get('q')]
def run(nombre, fp=1.0, fj=1.0, pv=25, K=5e6):
    old = {p: PROD[p]['s1'] for p in DIR}; oj = {a: A[a]['jor'] for a in ('CEC', 'POC', 'GAC', 'CHA')}
    for p in DIR: PROD[p]['s1'] = (old[p][0], old[p][1]*fp)
    for a in oj: A[a]['jor'] = oj[a]*fj
    try:
        pl = redondear(optimizar(modelo(K, pv=pv))); o = informe(pl); out[nombre] = o; k = o['K']
        print(nombre, 'reg', round(o['regimen']), 'cob', round(o['cob']*100, 1), 'VAN', round(k['van_aporte']), 'inv10', round(k['inv_10a']), 'cap', round(k['max_capital']), 'a60', o['anio60'], 'PV', o['pv'],
              'jor', round(o['jor_reg']), 'jorc', round(o['jorc_reg']), 'ventas', round(o['ventas_reg']), 'maiz_t', round(o['maizc_reg']/1000), flush=True)
        print('   L', {a: o['L'][a][9] for a in ('CEC', 'POC', 'GAC', 'PV', 'CHA', 'MAN')}, flush=True)
    except Exception as ex: print(nombre, 'ERROR', repr(ex), flush=True)
    for p in DIR: PROD[p]['s1'] = old[p]
    for a in oj: A[a]['jor'] = oj[a]
    json.dump(out, open('res_sens.json', 'w'), indent=1)
run('precios_mas10', fp=1.10)
run('trabajo_mitad', fj=0.5)
run('precios_mas10_trabajo_mitad', fp=1.10, fj=0.5)
run('precios_menos10', fp=0.90)
