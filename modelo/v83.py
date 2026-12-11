# -*- coding: utf-8 -*-
"""Revisión 8.3 (10/12/2026): supuestos de la validación comercial y productiva pasada por la Orden (conversación de ChatGPT del 10/12/2026).
Columna conservadora -> prudente, central revisado -> central, optimizado -> favorable, salvo donde se indica. Amplía v82."""
import os, sys, json, numpy as np
import v8, v81, v82
from v82 import *
Q0 = dict(pollo=28000.0, cerdo=12000.0, chac=2000.0, queso=12000.0, tilapia=3000.0)       # consumo por 1.000 consumidores (central y favorable)
QP = dict(pollo=26000.0, cerdo=10000.0, chac=1000.0, queso=8000.0, tilapia=1500.0)        # columna conservadora de la validación
PLANTAS = dict(MOL2=(25000, 18000, 15000), SALA=(25000, 20000, 15000), LAC=(25000, 20000, 15000), PRES=(22000, 15000, 12000))
GUA0 = {a: A[a]['out']['cana'] for a in GUA}
def escenario83(nombre, bosque, ref_precios=None):
    pr, fa = nombre == 'prudente', nombre == 'favorable'
    i = 0 if pr else (2 if fa else 1); fc = 1.10 if pr else 1.0
    nuc = (3.00, 2.50, 1.75)[i]                              # núcleo: lista TADEC de enero de 2025, USD 2,09 a 2,58 por kg
    for mod in (v8, v81, v82): mod.P_NUC = nuc
    escenario82(nombre, bosque)
    for p in Q0: PROD[p]['q'] = (QP if pr else Q0)[p]
    if pr if ref_precios is None else ref_precios:           # precios de la carnicería de referencia de Guayaquil (sin verificar)
        for p, v in dict(pollo=1.25*LB, cerdo=1.90*0.85*LB, chac=2.00*LB, queso=2.10, tilapia=1.80*LB).items(): PROD[p]['s1'] = (PROD[p]['s1'][0], v)
    PROD['canap']['s2'] = (3.50, 5.00, 7.00)[i]              # caña curada sin comprador comprometido
    A['PV']['cost'] = (32000, 27600, 24200)[i]
    for k, v in PLANTAS.items(): FIX[k]['c'] = round(1.15 * v[i])                          # 15 % de contingencia
    y, fcr = ((4000, 1.9), (6000, 1.6), (6000, 1.4))[i]      # tilapia: el rinde optimizado de 10 t/ha no se usa porque pide aireación sin presupuestar
    A['TIL']['out'] = dict(tilapia=y); A['TIL']['cost'] = fc*(y*fcr*1.02 + 17650*0.07 + 500)
    lt = (4.5, 6.0, 8.0)[i]                                  # litros por vaca en ordeño: Costa 4,5 (ESPAC 2024), central 6, favorable 8
    for a, r in RET.items():
        for z in (a, r): A[z]['out'] = dict(A[z]['out'], leche=18980*lt/8)
    f = (800*0.80, 1000*0.85, 1200*0.90)[i] / 1200           # cañas comercializables por hectárea
    for a in GUA: A[a]['out'] = dict(cana=GUA0[a]*f)
    return dict(nuc=nuc, lt=lt, f=f)

if __name__ == '__main__':
    fn = os.environ.get('RES', 'res_v83.json')
    for arg in sys.argv[1:]:
        esc, bos = arg.split('_'); escenario83(esc, bos == 'bosque')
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
