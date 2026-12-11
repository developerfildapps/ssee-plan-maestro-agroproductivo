# -*- coding: utf-8 -*-
"""Crecimiento autofinanciado por descomposición (v11). Sobre un esqueleto de plan sin granjas comerciales, cuatro bloques crecen año por año
todo lo que la caja mensual acumulada permite sin pasar el tope de efectivo externo: 1) pollos, puntos de venta y maní; 2) cerdos; 3) chacinados; 4) camión propio.
El momento de cada inversión resulta de la caja y no de una fecha fijada."""
import sys, json, copy, time, numpy as np, v11
from v11 import *
BLOQUES = [('POC', 'POB', 'GAC', 'GAB', 'PV', 'MAN'), ('CEC', 'CEE', 'CEB'), ('CHA',), ('FLE',)]
TODOS = [a for b in BLOQUES for a in b]
def armar(esq, T, s):
    """s[0]: puntos de venta; la producción de pollos, huevos y maní sigue a la capacidad efectiva de venta (los puntos nuevos venden 50 %, 80 % y 100 %).
    s[1]: cerdos, s[2]: chacinados, s[3]: camión; ninguno supera a la capacidad efectiva de venta."""
    pl = copy.deepcopy(esq); rp = list(A['PV'].get('ramp', [1])); e = []
    for y in range(ND):
        e.append(sum((s[0][k] - (s[0][k-1] if k else 0.0)) * rp[min(y-k, len(rp)-1)] for k in range(y+1)))
    fr = {}
    for ib, bl in enumerate(BLOQUES):
        for a in bl:
            if a == 'PV': f = list(s[0])
            elif ib == 0: f = list(e)
            elif ib == 1: f = [min(s[1][y], e[y]) for y in range(ND)]
            elif ib == 2: f = [min(s[2][y], s[1][y], e[y]) for y in range(ND)]
            else: f = [min(s[3][y], s[0][y]) for y in range(ND)]
            cum = [T.get(a, 0.0) * x for x in f]
            paso = S.PASO6.get(a, 1); cum = [round(c/paso)*paso for c in cum]
            for y in range(1, ND): cum[y] = max(cum[y], cum[y-1])
            pl['b'][a] = [round(max(cum[y] - (cum[y-1] if y else 0), 0), 4) for y in range(ND)]
    for k in FK:
        if k in ('MOL', 'FAE'): continue
        if not any(a in TODOS for a in FIX[k]['req']): continue
        ys = [y for y in range(ND) if any(pl['b'].get(a, [0]*ND)[y] > 0 for a in FIX[k]['req'])]
        pl['fix'][k] = min(ys) if ys else None                 # cada inversión fija entra el año de su primer uso, nunca antes
    return pl
def ext(pl):
    ac = np.cumsum(caja_mensual(pl, meses=180)['unidad']); return float(-min(0.0, ac.min()))
def crecer(esq, T, cap, wat=None, it=5, y0=0):
    esq = copy.deepcopy(esq)
    for a in TODOS: esq['b'][a] = [0.0]*ND
    if wat: esq['wat'] = dict(wat)
    s = [[0.0]*ND for _ in BLOQUES]
    if ext(armar(esq, T, s)) > cap: return None
    for y in range(y0, ND):
        for ib in range(len(BLOQUES)):
            if not any(T.get(a, 0) > 0 for a in BLOQUES[ib]): continue
            lo = s[ib][y-1] if y else 0.0; tope = 1.0
            if tope <= lo + 1e-6: s[ib][y:] = [lo]*(ND-y); continue
            def prueba(v):
                t = copy.deepcopy(s); t[ib][y:] = [v]*(ND-y); return ext(armar(esq, T, t)) <= cap
            if prueba(tope): lo = tope
            else:
                hi = tope
                for _ in range(it):
                    mid = (lo+hi)/2
                    if prueba(mid): lo = mid
                    else: hi = mid
            s[ib][y:] = [lo]*(ND-y)
    return ajustar(armar(esq, T, s)), s
INICIOS = (0, 2)
if __name__ == '__main__':
    tec, pre = sys.argv[1], sys.argv[2]; caps = [float(c) for c in sys.argv[3].split(',')]; fn = sys.argv[4]; meta = sys.argv[6] if len(sys.argv) > 6 else 'INF'
    escenario11(tec, pre); R = {}
    for f in ('res_a', 'res_b', 'res_c'):
        try: R.update(json.load(open(f'/home/claude/v11/{f}.json')))
        except Exception: pass
    T = {a: R[meta]['L'].get(a, 0.0) for a in TODOS}; out = {}
    try: out = json.load(open(fn))
    except Exception: pass
    for cap in caps:
        t0 = time.time(); mejor = None; nprob = 0
        for nom in sys.argv[5].split(','):
            if nom not in R or R[nom].get('noviable'): continue
            for wat in (None, R[meta]['plan']['wat']):
              for y0 in INICIOS:
                r0 = crecer(R[nom]['plan'], T, cap, wat=wat, y0=y0); nprob += 1
                if r0 is None: break
                pl, s = r0; r = medir11(pl)
                if r['pruebas'] or r['cap_mes'] > cap*1.02 + 300: continue
                if mejor is None or r['van'] > mejor['van']: r['plan'] = pl; r['s'] = [[round(x, 3) for x in b] for b in s]; r['esqueleto'] = nom; r['agua_meta'] = wat is not None; r['inicio'] = 2027 + y0; mejor = r
        k = f'C{int(cap/1000)}'
        if mejor is None: out[k] = dict(noviable=True, cap=cap, probados=nprob); print(k, 'sin plan', round(time.time()-t0), 's', flush=True)
        else:
            r = mejor; r['cap'] = cap; r['seg'] = round(time.time()-t0); out[k] = r
            print(k, 'aporte', round(r['aporte']), f"{r['aporte']/4950:.1f}%", 'caja', round(r['caja']), 'econ', round(r['econ']), 'ext', round(r['cap_mes']), 'mes', r['mes_min'], 'expos', r['meses_exposicion'], 'fte', round(r['fte'], 1), 'PV', round(r['pv'], 2), 'madura', r['madura'],
                  'acum10', round(r['acum10']), 'esq', r['esqueleto'], r['agua_meta'], r.get('inicio'), 'van', round(r['van']), 's', [b[-1] for b in r['s']], 's1', r['s'][0], r['seg'], 's', flush=True)
        json.dump(out, open(fn, 'w'), indent=1)
