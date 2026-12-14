# -*- coding: utf-8 -*-
"""Versión 19 (copia de run18 con rodeo fundador y parámetros G por corrida). Versión 18: reoptimización integral con el sistema comercial dentro del mismo problema y tope estricto de efectivo externo
medido en la caja mensual. Uso: python3 run18.py '<spec json>' <dir salida>

spec: nombre, tope (USD de efectivo externo máximo permitido), avi ('conv' o 'guad'), margen (fracción del tope que se usa como
objetivo de la caja mensual, por seguridad), tl (segundos por resolución), iter (resoluciones máximas), esc (opciones de escenario13),
p18 (cambios en com18.P18), c17 (cambios en comercial17.P), lb_final (pisos de escala final), mod (opciones del modelo)."""
import sys, json, copy, time, os
spec = json.loads(sys.argv[1]); OUT = sys.argv[2]; sys.argv = ['x']
os.chdir('/home/claude/v6'); sys.path.insert(0, '/home/claude/v6'); sys.path.insert(0, '/home/claude/lab'); sys.path.insert(0, '/home/claude/v19')
import numpy as np
import v13
from v13 import *
import comercial17 as C17, com18

J0 = json.load(open('/home/claude/v13/avicola13.json')); J = J0['mod']
KC = 3*J0['pres']['canas']/J['ub_poc']
AVI = dict(guad=dict(J, canas_lote=KC), conv=dict(J, obra_m2=70.0, equipo_m2=30.0, jor_m2=1.5))

import motor as MO, bio19
AGRO = ['MZP', 'MZB', 'MZL', 'ARR', 'PLA', 'LEG', 'HUE', 'FRU', 'CAF', 'CAC', 'MIE', 'MNI', 'MAN', 'PV', 'PD', 'PD2', 'TEC']
BLOQUES = dict(
    avicola=dict(act=['POC', 'POB', 'GAC', 'GAB', 'GAP'], fix=['SALm', 'MOL2', 'SIT', 'CAM', 'BOD', 'PIL']),
    porcino=dict(act=['CEC', 'CEK', 'CEE', 'CEB', 'LEC', 'CHP', 'CHL', 'CHC', 'CHA'], fix=['SIT2', 'SALA', 'MOL2', 'SIT', 'CAM', 'BOD', 'PIL']),
    transformacion=dict(act=['QUE', 'CHP', 'CHL', 'CHC', 'CHA', 'MAN', 'PRE'], fix=['LAC', 'SALA', 'TOS', 'PRES']),
    agricola=dict(act=AGRO, fix=['BEN', 'EXT', 'VIV', 'RIE', 'BOD', 'TOS']),
    leche=dict(act=['VAS', 'VAK', 'VAB', 'VASr', 'VAKr', 'VABr', 'QUE'], fix=['LAC']),
    guadua=dict(act=['GUR', 'GUL', 'GUB', 'GUF', 'PRE'], fix=['PRES']),
    tilapia=dict(act=['TIL'], fix=[]))
def preparar(spec):
    MO.preparar(spec, spec.get('estres'))   # 13/12: optimización con un escenario adverso dentro (robustez)

def resolver(K, tl, vem=None):
    capa = com18.Capa(S6.COM17['M'], S6.COM17['pc'], S6.COM17.get('fy27', 5/12))
    lb = dict(TIL=2.0); lb.update(spec.get('lb_final', {}))
    mod = dict(spec.get('mod', {})); obj_m = mod.pop('obj', None)
    if vem is not None: mod['van_econ_min'] = vem
    m = modelo13(K, tlim=tl, obj=spec.get('obj', 'van'), lb_final=lb, anio_lb=spec.get('anio_lb'), **mod)
    if obj_m: m['obj'] = obj_m
    m['com_hook'] = capa; m['highs'] = True
    if spec.get('gap_abs'): m['gap_abs'] = spec['gap_abs']
    sem = spec.get('semilla')
    if spec.get('libres') is not None:                         # laboratorio 13/12: vecindario por bloques sobre un plan base
        pb = json.load(open(spec['base']))['plan']; lib = set(); fl = set(); agua_libre = False
        for bq in spec['libres']:
            if bq == 'agua': agua_libre = True; continue
            lib |= set(BLOQUES[bq]['act']); fl |= set(BLOQUES[bq]['fix'])
        fb = {(a_, y_): v_ for a_, vv_ in pb['b'].items() if a_ in AK and a_ not in lib for y_, v_ in enumerate(vv_)}
        for a_ in AK:
            if a_ not in lib and a_ not in pb['b']: fb.update({(a_, y_): 0.0 for y_ in range(ND)})
        m['fijar'] = dict(tola=spec.get('tola', 0.05), tolf=spec.get('tolf', 0.10), b=fb, fix={k_: y_ for k_, y_ in pb['fix'].items() if k_ not in fl}, wat=({} if agua_libre else dict(pb['wat'])))
        if sem is None: sem = spec['base']
    if spec.get('fijar_hasta') is not None:                  # iteración 23: replanificación adaptativa; los años anteriores a la decisión quedan como se ejecutaron
        pb = json.load(open(spec['base']))['plan']; Y_ = int(spec['fijar_hasta'])
        fb = {(a_, y_): (pb['b'][a_][y_] if a_ in pb['b'] else 0.0) for a_ in AK for y_ in range(Y_)}
        m['fijar'] = dict(tola=spec.get('tola', 0.02), tolf=spec.get('tolf', 0.03), b=fb, fix={k_: y_ for k_, y_ in pb['fix'].items() if y_ is not None and y_ < Y_},
                          wat={k_: y_ for k_, y_ in pb['wat'].items() if y_ is not None and y_ < Y_},
                          no_antes={k_: Y_ for k_, y_ in list(pb['fix'].items()) + list(pb['wat'].items()) if y_ is None or y_ >= Y_})
        if sem is None: sem = spec['base']
    if sem:                                                   # solución inicial: el plan semilla evaluado por el propio optimizador
        ps = json.load(open(sem))['plan']; nd_ = len(next(iter(ps['b'].values())))
        mf = dict(m); mf['tlim'] = 300; mf['devolver_x'] = '/tmp/x0_%s.npy' % spec['nombre']
        mf['fijar'] = dict(fix=ps['fix'], wat=ps['wat']) if spec.get('semilla_modo', 'obras') == 'obras' else dict(tola=spec.get('tola', 0.05), tolf=spec.get('tolf', 0.10), b={(a_, y_): v_ for a_, vv_ in ps['b'].items() if a_ in AK for y_, v_ in enumerate(vv_)}, fix=ps['fix'], wat=ps['wat'])        # se fijan las obras de la semilla; los volúmenes los elige el optimizador con todas sus reglas
        try:
            pf = optimizar(mf); m['x0'] = np.load(mf['devolver_x']); print(spec['nombre'], 'semilla aceptada por el optimizador, objetivo', round(pf['milp']['objetivo']), flush=True)
        except Exception as e:
            print(spec['nombre'], 'semilla no factible en el optimizador:', str(e)[:120], flush=True)
    pl = optimizar(m)
    com = pl.get('com'); mi = pl.get('milp'); mi['plan_crudo'] = dict(b=copy.deepcopy(pl['b']), fix=dict(pl['fix']), wat=dict(pl['wat']))
    pl = cerrar_agua(ajustar13(redondear(pl)))
    import bio19 as _b19
    _b19.ND = len(next(iter(pl['b'].values())))
    if _b19.vacas_ok(pl): pl, _ = _b19.repara_vacas(pl)          # el redondeo puede pasar la regla de retención de vaquillonas
    if _b19.pisos_ok(pl): pl, _ = _b19.repara_pisos(pl)
    pl['reparaciones'] = MO.repara_completo(pl)          # 13/12: reparación en ciclo (reglas, cerdas, vacas, pisos, agua en año seco, balances)
    pl['com'] = com; pl['milp'] = mi
    return pl

def medir(pl):
    r = medir13(pl)
    ml, d = MO.medir_lab(pl); R = d['R']
    nd = len(next(iter(pl['b'].values()))); bio19.ND = nd
    f = ['balance_' + p for p in ml['neg']] + ['tierra_' + c for c in ml['tierra']] + ([] if ml['contrat_ok'] else ['contratados']) + ['instalacion_' + k for k in ml['falta_inst']] + ml['reglas']
    if not all(R['agua_dem'][y] <= R['agua_disp'][y] + 1e-6 for y in range(25)): f.append('agua')
    if bio19.vacas_ok(pl): f.append('vacas')
    if bio19.cerdas_ok(pl): f.append('cerdas')
    if bio19.pisos_ok(pl): f.append('pisos')
    r['lab'] = {k: v for k, v in ml.items() if k not in ('neg', 'tierra', 'falta_inst', 'reglas')}; r['lab']['fallas'] = f
    r['econ20'] = ml['e20']; r['valido'] = not f
    return r

preparar(spec)
CRIT = 'econ20' if (spec.get('obj') == 'econ' or (spec.get('mod') or {}).get('obj') == 'econ') else 'van'   # laboratorio: la selección sigue al objetivo
t0 = time.time(); tope = spec.get('tope'); objetivo = None if tope is None else tope * spec.get('margen', 0.95)
K = spec.get('K0', objetivo); hist = []; mejor = None; VEM = (spec.get('mod') or {}).get('van_econ_min')
for it in range(spec.get('iter', 6)):
    try: pl = resolver(K, spec.get('tl', 600), VEM)
    except RuntimeError as e:
        hist.append(dict(K=K, error=str(e)[:160])); break
    r = medir(pl)
    hist.append(dict(cota=pl['milp'].get('cota'), obj_opt=pl['milp'].get('objetivo'), K=None if K is None else round(K), ext=round(r['ext']), aporte=round(r['aporte']), caja=round(r['caja']), van=round(r['van']), econ20=round(r['econ20']), vancj=round(r['lab']['van_cj']), fallas=r['lab']['fallas'],
                     brecha=(pl.get('milp') or {}).get('brecha'), seg=round(time.time()-t0)))
    print(spec['nombre'], 'iter', it, hist[-1], flush=True)
    json.dump(dict(r, plan=pl, nombre=spec['nombre'], spec=spec, K=K), open('%s/%s_it%d.json' % (OUT, spec['nombre'], it), 'w'), default=float)
    ok = (objetivo is None or r['ext'] <= objetivo + 1.0) and r['valido'] and (spec.get('econ_min') is None or r['econ20'] >= spec['econ_min'])
    ult = (pl, r)
    if ok and (mejor is None or r[CRIT] > mejor[1][CRIT]): mejor = (pl, r)
    if objetivo is None: break
    if ok and len(hist) >= 2 and hist[-2].get('ext', 1e12) <= objetivo + 1.0: break     # dos soluciones factibles seguidas: alcanza
    if ok and it >= spec.get('iter_min', 1): break
    # la caja mensual simulada necesita más que lo que estimó el optimizador: se baja el tope del optimizador en la diferencia observada
    lam = spec.get('lam', 0.6)
    if spec.get('econ_min') is not None and r['econ20'] < spec['econ_min'] and (objetivo is None or r['ext'] <= objetivo + 1.0):
        VEM = (VEM or 0.0) + (spec['econ_min'] - r['econ20']) + 10000.0      # el optimizador es optimista: se exige más VAN económico en su propia cuenta
        print(spec['nombre'], 'VAN económico simulado bajo el mínimo: nuevo mínimo del optimizador', round(VEM), flush=True); continue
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
