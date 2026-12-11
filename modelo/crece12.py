# -*- coding: utf-8 -*-
"""Crecimiento por reinversión (v12). Sobre un plan base, el plan crece cada año hacia un plan meta todo lo que la caja mensual acumulada permite
sin pasar el tope. Los canales crecen primero; la producción y el producto comprado siguen a la capacidad efectiva de venta. 2027 queda sin bloque comercial.
Uso: python3 crece12.py '<json: nombre, canal, esc, meta, bases, topes>' carpeta"""
import sys, json, copy, time, os
import numpy as np
arg = json.loads(sys.argv[1]); out = sys.argv[2]; sys.argv = ['x']
import v12
from v12 import *
escenario12(arg.get('tec', 'cen'), arg.get('precio', 'loc'), arg.get('canal', 'pedidos'), **arg.get('esc', {}))
R = lambda n: json.load(open(os.path.join(out, n + '.json')))
CAN = ('PV', 'PD')
def armar(esq, meta, s):
    pl = copy.deepcopy(esq); rp = list(A['PV'].get('ramp', [1])); e = []
    for y in range(ND): e.append(sum((s[k] - (s[k-1] if k else 0.0)) * rp[min(y-k, len(rp)-1)] for k in range(y+1)))
    for a in AK:
        b0 = np.cumsum(esq['b'].get(a, [0]*ND)); b1 = np.cumsum(meta['b'].get(a, [0]*ND)); d = b1[-1] - b0[-1]
        if abs(d) < 1e-9 and a not in v12.BLOQUE: continue
        f = s if a in CAN else e
        if a in v12.BLOQUE: cum = [b1[-1]*f[y] for y in range(ND)]                      # el bloque comercial va de cero a la meta
        else: cum = [b0[y] + max(d, 0.0)*f[y] if d > 0 else b0[y] for y in range(ND)]   # el resto suma a lo que ya trae el plan base
        paso = S.PASO6.get(a, 1); cum = [round(c/paso)*paso for c in cum]
        for y in range(1, ND): cum[y] = max(cum[y], cum[y-1])
        pl['b'][a] = [round(max(cum[y] - (cum[y-1] if y else 0), 0), 4) for y in range(ND)]
    for k in FK:
        if k in ('MOL', 'FAE'): continue
        ys = [y for y in range(ND) if any(pl['b'].get(a, [0]*ND)[y] > 0 for a in FIX[k]['req'])]
        y0 = min(ys) if ys else None
        if y0 is None: pl['fix'][k] = None
        elif pl['fix'].get(k) is None or pl['fix'][k] > y0 or any(a in v12.BLOQUE for a in FIX[k]['req']): pl['fix'][k] = y0
    for q in WK:                                                                       # agua: el año más temprano entre el plan base y la meta
        ys = [v for v in (esq['wat'].get(q), meta['wat'].get(q)) if v is not None]
        pl['wat'][q] = min(ys) if ys else None
    return pl
def ext(pl):
    ac = np.cumsum(caja_mensual(pl, meses=240)['unidad']); return float(-min(0.0, ac.min()))
def crecer(esq, meta, cap, it=6):
    s = [0.0]*ND
    if ext(armar(esq, meta, s)) > cap: return None
    for y in range(1, ND):
        lo = s[y-1]
        def prueba(v):
            t = list(s); t[y:] = [v]*(ND-y); return ext(armar(esq, meta, t)) <= cap
        if prueba(1.0): lo = 1.0
        else:
            hi = 1.0
            for _ in range(it):
                mid = (lo+hi)/2
                if prueba(mid): lo = mid
                else: hi = mid
        s[y:] = [lo]*(ND-y)
        if lo >= 1.0: break
    return ajustar12(armar(esq, meta, s)), s
res = {}
for cap in arg['topes']:
    for mn in arg['meta']:
        for bn in arg['bases']:
            try: meta = R(mn); esq = R(bn)
            except Exception: continue
            if meta.get('noviable') or esq.get('noviable'): continue
            t0 = time.time(); r0 = crecer(esq['plan'], meta['plan'], cap*1000.0)
            if r0 is None: continue
            pl, s = r0; m = medir12(pl)
            if m['pruebas'] or m['ext'] > cap*1000.0 + 1: continue
            n = f"{arg['nombre']}_{cap}_{mn}_{bn}"; m.update(nombre=n, plan=pl, s=[round(x, 3) for x in s], spec=dict(tec=arg.get('tec', 'cen'), precio=arg.get('precio', 'loc'), canal=arg.get('canal', 'pedidos'), esc=arg.get('esc', {}), K=cap*1000.0, metodo='reinversion', meta=mn, base=bn), seg=round(time.time()-t0), hist=[], milp=None)
            json.dump(m, open(os.path.join(out, n + '.json'), 'w'))
            print(n, 'aporte', round(m['aporte']), f"{m['aporte']/4950:.1f}%", 'ext', round(m['ext']), 'ac5', round(m['ac5']), 'van', round(m['van']), 'a60', m['anio60'], 'mad', m['madura'], 's', m['s'], m['seg'], 's', flush=True)
