# -*- coding: utf-8 -*-
"""Versión 13.2 consolidada: valúa un plan fijo de la versión 13 con la unidad avícola dimensionada (3.240 m²)
y un método constructivo: 'conv' (presupuesto vigente: obra USD 70/m² relevada + equipo USD 30/m²),
'guad' (presupuesto desagregado con caña propia, condicionado) o 'guad_eq30' (obra de caña con el equipo vigente).
Uso: python3 fijo132.py '<spec json>' <dir salida>. Solo se adelantan o agregan obras de agua si el balance no cierra."""
import sys, json, copy
spec = json.loads(sys.argv[1]); OUT = sys.argv[2]; sys.argv = ['x']
import v13
from v13 import *
J0 = json.load(open('/home/claude/v13/avicola13.json')); J = J0['mod']
KC = 3*J0['pres']['canas']/J['ub_poc']                      # cañas propias por lote de galpón de guadua (1.530 cañas para 1.815,5 lotes)
AVI = dict(guad=dict(J, canas_lote=KC), conv=dict(J, obra_m2=70.0, equipo_m2=30.0, jor_m2=1.5), guad_eq30=dict(J, equipo_m2=30.0, canas_lote=KC))
avi = AVI[spec['avi']] if isinstance(spec['avi'], str) else spec['avi']
escenario13(spec.get('tec', 'cen'), spec.get('precio', 'loc'), avi=avi, **spec.get('esc', {}))
src = json.load(open(spec['plan'])); pl = copy.deepcopy(src['plan'])
for k, v in spec.get('swap', {}).items():                    # reemplazo controlado de decisiones (análisis causal)
    o = json.load(open(v['de']))['plan']
    for a in v.get('b', []): pl['b'][a] = list(o['b'].get(a, [0.0]*ND))
    for f in v.get('fix', []): pl['fix'][f] = o['fix'].get(f)
    for w in v.get('wat', []): pl['wat'][w] = o['wat'].get(w)
for a in S.AK: pl['b'].setdefault(a, [0.0]*ND)
for a in list(pl['b']):
    if a not in S.AK: pl['b'].pop(a)
    else: pl['b'][a] = (list(pl['b'][a]) + [0.0]*ND)[:ND]
if S6.COM17:                                                 # sistema comercial profesional: sin pedidos individuales ni punto de venta por consumidores
    for a in ('PD', 'PD2', 'PV', 'FLE'): pl['b'][a] = [0.0]*ND
    pl['fix']['FRIO'] = None
for k in S.FK: pl['fix'].setdefault(k, None)
for k in list(pl['fix']):
    if k not in S.FK: pl['fix'].pop(k)
for k in S.WK: pl['wat'].setdefault(k, None)
w0 = dict(pl['wat'])
if spec.get('cerrar_agua', True): pl = cerrar_agua(pl)
import numpy as _np
exc = {a: round(float(_np.cumsum(pl['b'][a]).max()), 3) for a in S.AK if _np.isfinite(S.UB.get(a, _np.inf)) and _np.cumsum(pl['b'][a]).max() > S.UB[a] + 1e-6}
r = medir13(pl); r['plan'] = pl; r['milp'] = None; r['excede_tope'] = exc
r.update(nombre=spec['nombre'], spec=spec, agua_cambios={k: [w0.get(k), pl['wat'][k]] for k in pl['wat'] if w0.get(k) != pl['wat'][k]})
json.dump(r, open('%s/%s.json' % (OUT, spec['nombre']), 'w'), default=float)
print(spec['nombre'], 'ap', round(r['aporte']), 'cj', round(r['caja']), 'ext', round(r['ext']), 'm', r['mes_ext'], 'van', round(r['van']), 'a60', r['anio60'], 'mad', r['madura'], 'inv10', round(r['inv10']), 'agua', r['agua_cambios'], 'propia', r['propia'], 'tope', exc, 'pr', r['pruebas'][:2], flush=True)
