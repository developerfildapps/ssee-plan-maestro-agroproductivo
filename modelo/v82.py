# -*- coding: utf-8 -*-
"""Revisión 8.2 (10/12/2026): ganado de faena al precio de feria publicado (la Orden descartó su relevado de USD 2,00-2,50)
y aves de un día a los precios de referencia nacionales pasados por la Orden. Amplía v81."""
import os, sys, json, numpy as np
import v81
from v81 import *
def escenario82(nombre, bosque):
    escenario81(nombre, bosque)
    pr, fa = nombre == 'prudente', nombre == 'favorable'
    com = lambda lo, hi: hi if pr else (lo if fa else (lo + hi) / 2)
    fc = 1.10 if pr else 1.0; tec = not pr
    # ganado de faena en pie: ferias de Manabí USD 1,30 por libra (El Comercio, 2026); prudente con la feria de Santo Domingo, USD 1,10
    pl = 1.10 if pr else 1.30; pg = pl * LB
    gan = (3.5*180 + 1.65*180 + 1.5*400) * pg
    for a, r in RET.items():
        A[a]['out'] = dict(leche=18980, ganado=gan); A[r]['out'] = dict(leche=18980, ganado=gan)
        A[r]['inv'] = 4000 + 10*(120 + 180*pg)
    # pollito BB blanco de un día: USD 0,75 a 0,90 (referencia nacional pasada por la Orden)
    pb = com(0.75, 0.90)
    A['POC']['cost'] = 103*pb + fc*(136*P_SOYA + 22.6*P_NUC + 15 + 5)
    # pollita BB ponedora de un día: USD 1,80 a 2,00; levante hasta postura estimado en USD 5,85 por ave
    pp = com(1.80, 2.00) + 5.85
    A['GAC']['cost'] = 67*pp + fc*(1000*P_SOYA + 360*0.12 + 240*P_NUC + 30 + 88)
    A['GAC']['inv'] = (100*pp + 1325) * (1.25 if tec else 1.0)
    return dict(pl=pl, pb=pb, pp=pp)

if __name__ == '__main__':
    fn = os.environ.get('RES', 'res_v82.json')
    for arg in sys.argv[1:]:
        esc, bos = arg.split('_'); escenario82(esc, bos == 'bosque')
        try:
            pl = redondear(optimizar(modelo81(PISO))); o = informe(pl); k = o['K']
            print(arg, 'reg', round(o['regimen']), 'cob', round(o['cob']*100, 1), 'VAN', round(k['van_aporte']), 'inv10', round(k['inv_10a']), 'pico', round(k['max_capital']), 'a60', o['anio60'], 'PV', o['pv'],
                  'jor', round(o['jor_reg']), 'jorc', round(o['jorc_reg']), 'ventas', round(o['ventas_reg']), 'maiz_t', round(o['maizc_reg']/1000), flush=True)
            print('   L2036', {a: o['L'][a][9] for a in AK if o['L'][a][9] > 0}, flush=True)
            print('   aporte', [round(x/1000) for x in o['R']['aporte'][:16]], 'fix', pl['fix'], 'wat', pl['wat'], flush=True)
            print('   estres', {q: round(v[0]) for q, v in o['estres'].items()}, flush=True)
            try: prev = json.load(open(fn))
            except Exception: prev = {}
            prev[arg] = o; json.dump(prev, open(fn, 'w'), indent=1)
        except Exception as ex:
            import traceback; traceback.print_exc(); print(arg, 'ERROR', repr(ex), flush=True)
