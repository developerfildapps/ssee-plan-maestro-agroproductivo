import os
import os, sys, json, numpy as np
import capa_c
from capa_c import *
CAM_M = 600 * 1.15
FIX['SIT']['c'] = 30000 - 3150
FIX['SIT']['n'] = 'Acondicionamiento del sitio de granjas: plataformas, agua, energía y cerco'
FIX['CAM'] = dict(n='Camino del seminario al sitio de granjas', c=0, req=['CEC', 'POC', 'GAC'], vida=30)
S.FK.append('CAM')
EST0 = G['estructura']
A['CAF']['inv'] = 1100 + 3333 * 1.1 * 0.5
A['CAC']['inv'] = 2800
PISO = {('CAF', 0): 0.5, ('CAF', 1): 0.5, ('CAC', 1): 0.25, ('CAC', 2): 0.5, ('CAC', 3): 0.5, ('CAC', 4): 0.5}

def escenario81(nombre, bosque):
    escenario8(nombre, bosque)
    pr, fa = (nombre == 'prudente', nombre == 'favorable')
    pl = 1.3 if pr else 2.25 if fa else 2.0
    pg = pl * LB
    gan = (3.5 * 180 + 1.65 * 180 + 1.5 * 400) * pg
    for a, r in RET.items():
        A[a]['out'] = dict(leche=18980, ganado=gan)
        A[r]['out'] = dict(leche=18980, ganado=gan)
        A[r]['inv'] = 4000 + 10 * (120 + 180 * pg)
    A['GAC']['inv'] = 100 * 90 + 1500
    horas, alc = (120, 4) if pr else (60, 2)
    FIX['CAM']['c'] = round(CAM_M / 1000 * 4500 + horas * 40 + alc * 600)
    G['estructura'] = EST0 + 0.05 * FIX['CAM']['c']

def modelo81(piso=PISO, **kw):
    m = modelo8()
    m['min_b'] = dict(piso)
    m.update(kw)
    return m
if __name__ == '__main__':
    fn = os.environ.get('RES', 'res_v81.json')
    piso = PISO
    if os.environ.get('PISO') == 'amplio':
        piso = {('CAF', 0): 0.5, ('CAF', 1): 0.5, ('CAF', 4): 1.0, ('CAF', 5): 1.5, ('CAF', 6): 1.5, ('CAC', 1): 0.25, ('CAC', 2): 0.75, ('CAC', 3): 1.0, ('CAC', 4): 1.5, ('CAC', 5): 1.5}
    if os.environ.get('PISO') == 'nada':
        piso = {}
    for arg in sys.argv[1:]:
        esc, bos = arg.split('_')
        escenario81(esc, bos == 'bosque')
        try:
            pl = redondear(optimizar(modelo81(piso)))
            o = informe(pl)
            k = o['K']
            print(arg, 'reg', round(o['regimen']), 'cob', round(o['cob'] * 100, 1), 'VAN', round(k['van_aporte']), 'inv10', round(k['inv_10a']), 'pico', round(k['max_capital']), 'a60', o['anio60'], 'PV', o['pv'], 'jor', round(o['jor_reg']), 'jorc', round(o['jorc_reg']), 'ventas', round(o['ventas_reg']), 'maiz_t', round(o['maizc_reg'] / 1000), flush=True)
            print('   L2036', {a: o['L'][a][9] for a in AK if o['L'][a][9] > 0}, flush=True)
            print('   aporte', [round(x / 1000) for x in o['R']['aporte'][:16]], 'fix', pl['fix'], 'wat', pl['wat'], flush=True)
            print('   estres', {q: round(v[0]) for q, v in o['estres'].items()}, flush=True)
            try:
                prev = json.load(open(fn))
            except Exception:
                prev = {}
            prev[arg] = o
            json.dump(prev, open(fn, 'w'), indent=1)
        except Exception as ex:
            import traceback
            traceback.print_exc()
            print(arg, 'ERROR', repr(ex), flush=True)
