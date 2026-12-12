# -*- coding: utf-8 -*-
"""Búsqueda local sobre la simulación mensual (versión 19, copia ampliada de ls18: objetivo económico o monetario, movimientos de uno y dos años y en bloque).
Versión 18: Parte de un plan del optimizador.
Fase 1: posterga un año, de a una, las inversiones de los años hasta el máximo déficit hasta que el efectivo externo queda bajo el objetivo;
en cada paso elige la postergación que menos valor actual del aporte pierde por dólar de efectivo externo que baja.
Fase 2: adelanta o posterga un año cada inversión y acepta el cambio que más valor actual suma sin pasar el objetivo.
Solo se aceptan planes que pasan todas las pruebas del modelo (producción propia, agua, tierra). Uso: python3 ls18.py <plan json> <objetivo USD> <salida json> [rondas fase 2]"""
import sys, json, copy, os, time
f_in, objetivo, f_out = sys.argv[1], float(sys.argv[2]), sys.argv[3]; RONDAS = int(sys.argv[4]) if len(sys.argv) > 4 else 6
OBJ19 = sys.argv[5] if len(sys.argv) > 5 else 'van'; PASOS = (1, 2) if (len(sys.argv) > 6 and sys.argv[6] == '2') else (1,)
COB19 = len(sys.argv) > 7 and sys.argv[7] == 'cob'; sys.argv = ['x']
os.chdir('/home/claude/v6'); sys.path.insert(0, '/home/claude/v6')
import v13
from v13 import *
import comercial17 as C17, com18
J0 = json.load(open('/home/claude/v13/avicola13.json')); J = J0['mod']
src = json.load(open(f_in)); spec = src.get('spec', {})
KC = 3*J0['pres']['canas']/J['ub_poc']; AVI = dict(guad=dict(J, canas_lote=KC), conv=dict(J, obra_m2=70.0, equipo_m2=30.0, jor_m2=1.5))
esc = dict(spec.get('esc', {})); esc['comercial'] = True
escenario13(spec.get('tec', 'cen'), spec.get('precio', 'loc'), avi=AVI[spec.get('avi', 'conv')], **esc)
for k, v in spec.get('ub', {}).items(): UB[k] = v
com18.P18.update(spec.get('p18', {})); C17.P.update(spec.get('c17', {})); C17.P['estructura'] = None
if 'fund' in spec:
    import v8; v8.FUND = spec['fund']
for k, v in spec.get('g', {}).items(): G[k] = v
for k, v in spec.get('p13', {}).items(): P13[k] = v
VAL = (lambda r: r['van_econ']) if OBJ19 == 'econ' else (lambda r: r['van'])   # OBJ19: v13 exporta un OBJ propio
pl0 = copy.deepcopy(src['plan']); t0 = time.time()
def cerdas_ok(pl):
    """Regla biológica del optimizador: cerdas(y) <= 3 x cerdas(y-1) + compradas(y)."""
    b = pl['b']; cb = list(pl['com'].get('cerdas_compradas') or []) + [0.0] * 40
    lev = lambda y: 0.5 * sum(sum(b.get(a, [0.0] * ND)[:y + 1]) for a in ('CEC', 'CEK', 'LEC'))
    return all(lev(y) <= 3 * lev(y - 1) + cb[y] + 1e-6 for y in range(1, ND))
import numpy as np
sys.path.insert(0, '/home/claude/v19'); import bio19
def cobf(r):
    ap = np.array(r['R']['aporte'], float); rep = np.array(r['R']['reposicion'], float); gas = np.array(r['gasto_serie'][:len(ap)], float)
    t0 = next((y for y in range(len(ap)) if rep[y] > 1.0), None)
    if t0 is not None:
        n_ = np.arange(1, len(ap) - t0 + 1); prov = float(max(rep[t0:].mean(), (np.cumsum(rep[t0:]) / n_).max())); ap = ap.copy(); ap[t0:] = ap[t0:] + rep[t0:] - prov
    return ap / gas
def sost(r, u=0.6):
    c = cobf(r); return next((y for y in range(len(c)) if (c[y:] >= u - 1e-9).all()), 99)
SOST0 = None
def valido(r, pl=None):
    ok = not r.get('pruebas') and r.get('agua13', {}).get('faltante_anual', 0) <= 1e-6 and (pl is None or (cerdas_ok(pl) and not bio19.vacas_ok(pl) and not bio19.pisos_ok(pl)))
    if ok and COB19 and SOST0 is not None: ok = sost(r) <= SOST0
    return ok
def movs(pl, ys, adelantar=False):
    out = []
    for p_ in PASOS:
        for a, v in pl['b'].items():
            for y in ys:
                if 0 <= y < ND - p_ and v[y] > 1e-6: out.append(('b', a, y, p_))
                if adelantar and p_ <= y < ND and v[y] > 1e-6: out.append(('b', a, y, -p_))
            if p_ == 1 and sum(1 for x in v if x > 1e-6) >= 2:          # en bloque: toda la actividad un año antes o después
                out.append(('bloque', a, 0, 1)); out.append(('bloque', a, 0, -1))
        for k, y in pl['fix'].items():
            if y is None or y not in ys: continue
            if y < ND - p_: out.append(('fix', k, y, p_))
            if adelantar and y >= p_: out.append(('fix', k, y, -p_))
        for l, y in pl['com'].get('locales', {}).items():
            if y not in ys: continue
            if y < ND - p_: out.append(('loc', l, y, p_))
            if adelantar and y >= 1 + p_: out.append(('loc', l, y, -p_))
    return out
def aplica(pl, mv):
    pl = copy.deepcopy(pl); t, k, y, d = mv
    if t == 'b':
        pl['b'][k][y + d] += pl['b'][k][y]; pl['b'][k][y] = 0.0
    elif t == 'bloque':
        v = list(pl['b'][k]); n = len(v)
        if d > 0:
            w = [0.0] + v[:-1]; w[-1] += v[-1]
        else:
            if v[0] > 1e-6: return None
            w = v[1:] + [0.0]
        pl['b'][k] = w
    elif t == 'fix':
        pl['fix'][k] = y + d
        if d > 0:
            for a in FIX[k]['req']:                           # lo que necesita la instalación se posterga con ella
                for yy in range(y, y + d):
                    if a in pl['b'] and pl['b'][a][yy] > 1e-6: pl['b'][a][y + d] += pl['b'][a][yy]; pl['b'][a][yy] = 0.0
    else:
        pl['com']['locales'][k] = y + d
    return pl
def ev(pl):
    if pl is None: return None
    try: return medir13(pl)
    except Exception: return None
r = ev(pl0); SOST0 = sost(r) if COB19 else None; print('cobertura sostenida desde', None if SOST0 is None else 2027 + SOST0, flush=True); pl = pl0; hist = [dict(fase=0, mov=None, ext=r['ext'], van=r['van'], van_econ=r['van_econ'], aporte=r['aporte'], mes=r['mes_ext'])]
print('inicio', round(r['ext']), round(r['van']), round(r['van_econ']), r['mes_ext'], r['pruebas'], flush=True)
# fase 1
for paso in range(40):
    if r['ext'] <= objetivo: break
    y0 = (r['mes_ext'] - 1) // 12; best = None
    for mv in movs(pl, range(0, ND), adelantar=True):
        p2 = aplica(pl, mv); r2 = ev(p2)
        if r2 is None or not valido(r2, p2) or r2['ext'] >= r['ext'] - 100: continue
        ok = r2['ext'] <= objetivo
        sc = (VAL(r) - VAL(r2)) / (r['ext'] - r2['ext'])
        key = (0 if ok else 1, -VAL(r2) if ok else sc)
        if best is None or key < best[0]: best = (key, mv, r2, p2)
    if best is None: print('fase 1 sin movimientos', flush=True); break
    _, mv, r, pl = best
    hist.append(dict(fase=1, mov=list(mv), ext=r['ext'], van=r['van'], van_econ=r['van_econ'], aporte=r['aporte'], mes=r['mes_ext']))
    print('f1', mv, round(r['ext']), round(r['van']), round(r['van_econ']), r['mes_ext'], round(time.time() - t0), flush=True)
# fase 2
if r['ext'] <= objetivo:
    for ronda in range(RONDAS):
        best = None
        for mv in movs(pl, range(0, ND), adelantar=True):
            p2 = aplica(pl, mv); r2 = ev(p2)
            if r2 is None or not valido(r2, p2) or r2['ext'] > objetivo or VAL(r2) <= VAL(r) + 200: continue
            if best is None or VAL(r2) > VAL(best[1]): best = (mv, r2, p2)
        if best is None: break
        mv, r, pl = best
        hist.append(dict(fase=2, mov=list(mv), ext=r['ext'], van=r['van'], van_econ=r['van_econ'], aporte=r['aporte'], mes=r['mes_ext']))
        print('f2', mv, round(r['ext']), round(r['van']), round(r['van_econ']), r['mes_ext'], round(time.time() - t0), flush=True)
        json.dump(dict(r, plan=pl, nombre=src.get('nombre'), spec=spec, ls=hist, origen=f_in, milp=src.get('milp'), hist=src.get('hist')), open(f_out, 'w'), default=float)
out = dict(r, plan=pl, nombre=src.get('nombre'), spec=spec, ls=hist, origen=f_in, milp=src.get('milp'), hist=src.get('hist'))
json.dump(out, open(f_out, 'w'), default=float)
print('FIN', round(r['ext']), round(r['van']), round(r['van_econ']), round(r['aporte']), 'ok' if r['ext'] <= objetivo else 'NO', flush=True)
