# -*- coding: utf-8 -*-
"""Auditoría del VAN monetario y del VAN económico de una propuesta: flujos por año, jornales de la Orden por tipo,
sensibilidad al valor del jornal (25 y 20), valor residual y jornal de equilibrio. Uso: python3 audita_econ.py <resultado.json> <salida.json>"""
import sys, json, os, copy
f_in, f_out = sys.argv[1], sys.argv[2]; sys.argv = ['x']; os.chdir('/home/claude/v6'); sys.path.insert(0, '/home/claude/v6')
import numpy as np
import v13
from v13 import *
import comercial17 as C17, com18
RES_ = json.load(open(f_in)); spec = RES_['spec']; pl = copy.deepcopy(RES_['plan'])
J0 = json.load(open('/home/claude/v13/avicola13.json')); J = J0['mod']; KC = 3*J0['pres']['canas']/J['ub_poc']
AVI = dict(guad=dict(J, canas_lote=KC), conv=dict(J, obra_m2=70.0, equipo_m2=30.0, jor_m2=1.5))
esc = dict(spec.get('esc', {})); esc['comercial'] = True
escenario13(spec.get('tec', 'cen'), spec.get('precio', 'loc'), avi=AVI[spec.get('avi', 'conv')], **esc)
com18.P18.update(spec.get('p18', {})); C17.P.update(spec.get('c17', {}))
d = simular(pl, detalle=True); R = d['R']
ny = 25; df = 1 / 1.1 ** np.arange(1, ny + 1); reg = slice(15, 25)
g = lambda k: np.array(R[k][:ny], float)
cj, ap, ev, jh, jo, jc, jt = g('caja_unidad'), g('aporte'), g('evitado'), g('jor_hundidos'), g('jor_obra'), g('jor_contratados'), g('jornales')
inv, rep, gasto = g('inversion'), g('reposicion'), g('gasto_com')
out = dict(nombre=RES_['nombre'], jornal_modelo=G['jornal'])
for w in (25.0, 20.0):
    econ = ap - jh * w
    out[f'van_econ_{int(w)}'] = float((econ * df).sum())
    out[f'flujo_econ_reg_{int(w)}'] = float(econ[reg].mean())
    vr = float(econ[reg].mean() / 0.10 * df[-1])                # perpetuidad del flujo económico de régimen, descontada al año 25
    out[f'residual_{int(w)}'] = vr; out[f'van_econ_{int(w)}_con_residual'] = out[f'van_econ_{int(w)}'] + vr
out['van_expl'] = float((cj * df).sum()); out['va_evitado'] = float((ev * df).sum()); out['va_jor_orden'] = float((jh * df).sum())
out['jornal_equilibrio'] = float(((cj + ev) * df).sum() / (jh * df).sum())
out['residual_expl'] = float(cj[reg].mean() / 0.10 * df[-1])
out['va_jor_obra'] = float((jo * df).sum()); out['va_jor_prod'] = float(((jh - jo) * df).sum())
out['serie'] = {k: [round(float(x)) for x in v] for k, v in dict(caja=cj, evitado=ev, aporte=ap, jor_orden=jh, jor_obra_orden=jo, jor_pagos=jc, jornales=jt,
                inversion=inv, reposicion=rep, gasto=gasto, econ25=ap - 25*jh, econ20=ap - 20*jh).items()}
# año en que el flujo económico acumulado descontado se vuelve positivo
acc = np.cumsum((ap - 25*jh) * df); out['anio_econ_pos'] = next((2027 + y for y in range(ny) if acc[y] >= 0 and acc[y:].min() >= 0), None)
out['cap_orden_anual'] = float(cap_hundido() * 12)
json.dump(out, open(f_out, 'w'), default=float)
print(out['nombre'], {k: (round(v) if isinstance(v, float) else v) for k, v in out.items() if k != 'serie'})
