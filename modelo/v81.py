# -*- coding: utf-8 -*-
"""Revisión 8.1 (10/12/2026): café y cacao dentro del plan, camino del seminario al sitio de granjas, ganado de faena por libra,
aves adultas de cría a USD 60-90 (no son aves de un día) y precios de plantas de vivero. Amplía v8."""
import os, sys, json, numpy as np
import v8
from v8 import *
# ---------------------------------------------------------------- camino seminario - sitio de granjas
CAM_M = 600 * 1.15                                           # traza de menor costo sobre el relieve (600 m) más 15 % de ajuste en el terreno (supuesto)
FIX['SIT']['c'] = 30000 - 3150                               # el acondicionamiento ya no incluye el camino
FIX['SIT']['n'] = 'Acondicionamiento del sitio de granjas: plataformas, agua, energía y cerco'
FIX['CAM'] = dict(n='Camino del seminario al sitio de granjas', c=0, req=['CEC', 'POC', 'GAC'], vida=30)
S.FK.append('CAM')
EST0 = G['estructura']
# ---------------------------------------------------------------- café y cacao con plantas de vivero
A['CAF']['inv'] = 1100 + 3333 * 1.10 * 0.50                  # establecimiento del modelo más plantas compradas a USD 0,50 con 10 % de replante
A['CAC']['inv'] = 2800                                       # incluye 1.111 plantas CCN51 a USD 0,80 con 10 % de replante (USD 978)
PISO = {('CAF', 0): 0.5, ('CAF', 1): 0.5, ('CAC', 1): 0.25, ('CAC', 2): 0.5, ('CAC', 3): 0.5, ('CAC', 4): 0.5}   # escala aprobada en la versión 5.1
def escenario81(nombre, bosque):
    escenario8(nombre, bosque)
    pr, fa = nombre == 'prudente', nombre == 'favorable'
    # ganado de faena en pie, por libra: relevado USD 2,00 a 2,50; prudente con el precio de feria de Manabí publicado (USD 1,30)
    pl = 1.30 if pr else (2.25 if fa else 2.00); pg = pl * LB
    gan = (3.5*180 + 1.65*180 + 1.5*400) * pg
    for a, r in RET.items():
        A[a]['out'] = dict(leche=18980, ganado=gan); A[r]['out'] = dict(leche=18980, ganado=gan)
        A[r]['inv'] = 4000 + 10*(120 + 180*pg)
    # ponedoras: ave adulta a USD 90 (relevado); galpón y equipo estimados
    A['GAC']['inv'] = 100*90 + 1500
    # camino: USD 4.500 por km relevado, más corte en ladera y alcantarillas estimados
    horas, alc = (120, 4) if pr else (60, 2)
    FIX['CAM']['c'] = round(CAM_M/1000*4500 + horas*40 + alc*600)
    G['estructura'] = EST0 + 0.05 * FIX['CAM']['c']          # mantenimiento anual del camino: 5 % (supuesto)

def modelo81(piso=PISO, **kw):
    m = modelo8(); m['min_b'] = dict(piso); m.update(kw); return m

if __name__ == '__main__':
    fn = os.environ.get('RES', 'res_v81.json')
    piso = PISO
    if os.environ.get('PISO') == 'amplio':                   # variante: 5 ha de café y 5 ha de cacao
        piso = {('CAF', 0): 0.5, ('CAF', 1): 0.5, ('CAF', 4): 1.0, ('CAF', 5): 1.5, ('CAF', 6): 1.5,
                ('CAC', 1): 0.25, ('CAC', 2): 0.75, ('CAC', 3): 1.0, ('CAC', 4): 1.5, ('CAC', 5): 1.5}
    if os.environ.get('PISO') == 'nada': piso = {}
    for arg in sys.argv[1:]:
        esc, bos = arg.split('_'); escenario81(esc, bos == 'bosque')
        try:
            pl = redondear(optimizar(modelo81(piso))); o = informe(pl); k = o['K']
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
