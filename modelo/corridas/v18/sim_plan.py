# -*- coding: utf-8 -*-
"""Simula un plan fijo como fijo132 y guarda las series completas (25 años), la caja mensual y las métricas.
Uso: python3 sim_plan.py <spec json> <comercial 0|1> <salida.json>"""
import sys, json, copy, os
spec = json.loads(sys.argv[1]); COM = sys.argv[2] == '1'; OUT = sys.argv[3]; sys.argv = ['x']
os.chdir('/home/claude/v6'); sys.path.insert(0, '/home/claude/v6')
import v13
from v13 import *
import numpy as np
J0 = json.load(open('/home/claude/v13/avicola13.json')); J = J0['mod']
KC = 3*J0['pres']['canas']/J['ub_poc']
AVI = dict(guad=dict(J, canas_lote=KC), conv=dict(J, obra_m2=70.0, equipo_m2=30.0, jor_m2=1.5))
esc = dict(spec.get('esc', {})); esc['comercial'] = COM
escenario13(spec.get('tec', 'cen'), spec.get('precio', 'loc'), avi=AVI[spec['avi']], **esc)
pl = copy.deepcopy(json.load(open(spec['plan']))['plan'])
for a in S.AK: pl['b'].setdefault(a, [0.0]*ND)
for a in list(pl['b']):
    if a not in S.AK: pl['b'].pop(a)
    else: pl['b'][a] = (list(pl['b'][a]) + [0.0]*ND)[:ND]
if S6.COM17:
    for a in ('PD', 'PD2', 'PV', 'FLE'): pl['b'][a] = [0.0]*ND
    pl['fix']['FRIO'] = None
for k in S.FK: pl['fix'].setdefault(k, None)
for k in list(pl['fix']):
    if k not in S.FK: pl['fix'].pop(k)
for k in S.WK: pl['wat'].setdefault(k, None)
d = simular(pl, detalle=True); R = d['R']
cm = caja_mensual(pl, meses=300)
r = medir13(pl)
out = dict(R={k: [float(x) for x in np.array(v, float).ravel()[:25]] for k, v in R.items() if hasattr(v, '__len__') and len(v) >= 25},
           mensual={k: [float(x) for x in v] for k, v in cm.items() if hasattr(v, '__len__')},
           met={k: r[k] for k in ('aporte', 'caja', 'ext', 'mes_ext', 'van', 'van_caja', 'ventas', 'evitado', 'anio60', 'emp') if k in r})
if COM:
    out['com'] = [dict(ing_canal=c['ing_canal'], costos=c['costos'], costo_personal=c['costo_personal'], inversion=c['inversion'], reposicion=c['reposicion'], locales=c['locales'], camiones=c['camiones'], cxc=c['cxc'], stock=c['stock'], merma=float(sum(c['merma'].values())) if isinstance(c['merma'], dict) else c['merma']) for c in d['com']]
json.dump(out, open(OUT, 'w'), default=float)
print('ok', OUT, {k: round(v) if isinstance(v, float) else v for k, v in out['met'].items()})
