# -*- coding: utf-8 -*-
"""Versión 19 (copia de run18 con rodeo fundador y parámetros G por corrida). Versión 18: reoptimización integral con el sistema comercial dentro del mismo problema y tope estricto de efectivo externo
medido en la caja mensual. Uso: python3 run18.py '<spec json>' <dir salida>

spec: nombre, tope (USD de efectivo externo máximo permitido), avi ('conv' o 'guad'), margen (fracción del tope que se usa como
objetivo de la caja mensual, por seguridad), tl (segundos por resolución), iter (resoluciones máximas), esc (opciones de escenario13),
p18 (cambios en com18.P18), c17 (cambios en comercial17.P), lb_final (pisos de escala final), mod (opciones del modelo)."""
import sys, json, copy, time, os
spec = json.loads(sys.argv[1]); OUT = sys.argv[2]; sys.argv = ['x']
os.chdir('/home/claude/v6'); sys.path.insert(0, '/home/claude/v6')
import numpy as np
import v13
from v13 import *
import comercial17 as C17, com18

J0 = json.load(open('/home/claude/v13/avicola13.json')); J = J0['mod']
KC = 3*J0['pres']['canas']/J['ub_poc']
AVI = dict(guad=dict(J, canas_lote=KC), conv=dict(J, obra_m2=70.0, equipo_m2=30.0, jor_m2=1.5))

def preparar(spec):
    esc = dict(spec.get('esc', {})); esc['comercial'] = True
    escenario13(spec.get('tec', 'cen'), spec.get('precio', 'loc'), avi=AVI[spec.get('avi', 'conv')], **esc)
    for k, v in spec.get('ub', {}).items(): UB[k] = v
    com18.P18.update(spec.get('p18', {}))
    C17.P.update(spec.get('c17', {}))
    C17.P['estructura'] = None
    if 'fund' in spec:                                   # v19: vientres comprados como máximo (unidades de 10 vacas)
        import v8; v8.FUND = spec['fund']
    for k, v in spec.get('g', {}).items(): G[k] = v
    for k, v in spec.get('p13', {}).items(): P13[k] = v

def resolver(K, tl):
    capa = com18.Capa(S6.COM17['M'], S6.COM17['pc'], S6.COM17.get('fy27', 5/12))
    lb = dict(TIL=2.0); lb.update(spec.get('lb_final', {}))
    mod = dict(spec.get('mod', {})); obj_m = mod.pop('obj', None)
    m = modelo13(K, tlim=tl, obj=spec.get('obj', 'van'), lb_final=lb, anio_lb=spec.get('anio_lb'), **mod)
    if obj_m: m['obj'] = obj_m
    m['com_hook'] = capa
    pl = optimizar(m)
    com = pl.get('com'); mi = pl.get('milp')
    pl = cerrar_agua(ajustar13(redondear(pl)))
    pl['com'] = com; pl['milp'] = mi
    return pl

def medir(pl):
    r = medir13(pl)
    return r

preparar(spec)
t0 = time.time(); tope = spec.get('tope'); objetivo = None if tope is None else tope * spec.get('margen', 0.95)
K = spec.get('K0', objetivo); hist = []; mejor = None
for it in range(spec.get('iter', 6)):
    try: pl = resolver(K, spec.get('tl', 600))
    except RuntimeError as e:
        hist.append(dict(K=K, error=str(e)[:160])); break
    r = medir(pl)
    hist.append(dict(K=None if K is None else round(K), ext=round(r['ext']), aporte=round(r['aporte']), caja=round(r['caja']), van=round(r['van']),
                     brecha=(pl.get('milp') or {}).get('brecha'), seg=round(time.time()-t0)))
    print(spec['nombre'], 'iter', it, hist[-1], flush=True)
    json.dump(dict(r, plan=pl, nombre=spec['nombre'], spec=spec, K=K), open('%s/%s_it%d.json' % (OUT, spec['nombre'], it), 'w'), default=float)
    ok = objetivo is None or r['ext'] <= objetivo + 1.0
    ult = (pl, r)
    if ok and (mejor is None or r['van'] > mejor[1]['van']): mejor = (pl, r)
    if objetivo is None: break
    if ok and len(hist) >= 2 and hist[-2].get('ext', 1e12) <= objetivo + 1.0: break     # dos soluciones factibles seguidas: alcanza
    if ok and it >= spec.get('iter_min', 1): break
    # la caja mensual simulada necesita más que lo que estimó el optimizador: se baja el tope del optimizador en la diferencia observada
    lam = spec.get('lam', 0.6)
    K = K - lam * (r['ext'] - objetivo) - 2000.0 if r['ext'] > objetivo else K + 0.4 * (objetivo - r['ext'])
    if K < 10000: break
if mejor is None:
    out = dict(nombre=spec['nombre'], spec=spec, noviable=True, hist=hist)
    if 'ult' in dir(): out['ultimo'] = dict(ult[1], plan=ult[0])
else:
    pl, r = mejor
    r = dict(r); r['plan'] = pl; r['milp'] = pl.get('milp'); r['hist'] = hist
    r.update(nombre=spec['nombre'], spec=spec, seg=round(time.time()-t0))
    out = r
json.dump(out, open(os.path.join(OUT, spec['nombre'] + '.json'), 'w'), default=float)
if out.get('noviable'): print(spec['nombre'], 'SIN PLAN', hist, flush=True)
else:
    print(spec['nombre'], 'FIN aporte', round(out['aporte']), 'caja', round(out['caja']), 'ext', round(out['ext']), 'mes', out['mes_ext'], 'van', round(out['van']),
          'vanc', round(out['van_caja']), 'a60', out['anio60'], 'ventas', round(out['ventas']), 'emp', round(out['emp'], 1), 'locales', out['plan']['com']['locales'],
          'camiones', out['plan']['com']['camiones'], 'L', {a: round(v, 2) for a, v in out['L'].items()}, round(time.time()-t0), 's', flush=True)
