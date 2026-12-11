# -*- coding: utf-8 -*-
"""Frontera por tope de capital externo: relajación lineal del plan con tope sobre la caja de la explotación, redondeo a módulos
y medición del déficit mensual acumulado. Se acepta el mayor plan cuyo déficit medido no supera el tope."""
import sys, json, time, numpy as np, v10
from v10 import *
tec, pre = sys.argv[1], sys.argv[2]; caps = [float(c) for c in sys.argv[3].split(',')]; fn = sys.argv[4]; kw = {}
if len(sys.argv) > 5 and sys.argv[5] == 'enpie125': kw['enpie'] = 1.25
escenario10(tec, pre, **kw); out = {}
try: out = json.load(open(fn))
except Exception: pass
for cap in caps:
    mejor = None; t0 = time.time()
    for f in (1.0, 0.85, 0.7, 0.58, 0.47, 0.37, 0.28, 0.2, 0.13, 0.07):
        try:
            m = modelo10(cap * f, tlim=60); m['relax'] = True
            pl = redondear(optimizar(m))
            for k in FK:                                     # inversiones fijas completas desde el primer año con actividad que las requiere
                if k in ('MOL', 'FAE'): pl['fix'][k] = None; continue
                ys = [y for y in range(ND) if any(pl['b'][a][y] > 0 for a in FIX[k]['req'])]
                pl['fix'][k] = min(ys) if ys else None
            r = medir(pl)
        except Exception as e:
            continue
        if r['cap_mes'] <= cap * 1.02 + 500:
            r['plan'] = pl; r['K_lp'] = cap * f; mejor = r; break
    nom = f'{tec}_{pre}_{int(cap/1000)}' + ('_enpie' if kw else '')
    if mejor is None:
        out[nom] = dict(noviable=True, cap=cap); print(nom, 'NO VIABLE', round(time.time()-t0), 's', flush=True)
    else:
        r = mejor; r['cap'] = cap; out[nom] = r
        print(nom, 'aporte', round(r['aporte']), f"{r['aporte']/4950:.1f}%", 'caja', round(r['caja']), 'econ', round(r['econ']), 'cap_mes', round(r['cap_mes']), 'wc', round(r['wc']), 'inv1', round(r['inv1']), 'inv10', round(r['inv10']),
              'jorc', round(r['jorc']), 'fte', round(r['fte'], 1), 'PV', round(r['pv'], 2), 'madura', r['madura'], 'pruebas', len(r['pruebas']), round(time.time()-t0), 's', flush=True)
        print('   L', {a: round(v, 2) for a, v in r['L'].items()}, 'fix', r['fix'], flush=True)
    json.dump(out, open(fn, 'w'), indent=1)
