# -*- coding: utf-8 -*-
"""Búsqueda local sobre la simulación mensual (versión 18). Parte de un plan del optimizador.
Fase 1: posterga un año, de a una, las inversiones de los años hasta el máximo déficit hasta que el efectivo externo queda bajo el objetivo;
en cada paso elige la postergación que menos valor actual del aporte pierde por dólar de efectivo externo que baja.
Fase 2: adelanta o posterga un año cada inversión y acepta el cambio que más valor actual suma sin pasar el objetivo.
Solo se aceptan planes que pasan todas las pruebas del modelo (producción propia, agua, tierra). Uso: python3 ls18.py <plan json> <objetivo USD> <salida json> [rondas fase 2]"""
import sys, json, copy, os, time
f_in, objetivo, f_out = sys.argv[1], float(sys.argv[2]), sys.argv[3]; RONDAS = int(sys.argv[4]) if len(sys.argv) > 4 else 6; sys.argv = ['x']
os.chdir('/home/claude/v6'); sys.path.insert(0, '/home/claude/v6')
import v13
from v13 import *
import comercial17 as C17, com18
J0 = json.load(open('/home/claude/v13/avicola13.json')); J = J0['mod']
src = json.load(open(f_in)); spec = src.get('spec', {})
escenario13('cen', 'loc', avi=dict(J, obra_m2=70.0, equipo_m2=30.0, jor_m2=1.5), comercial=True); com18.P18.update(spec.get('p18', {}))
pl0 = copy.deepcopy(src['plan']); t0 = time.time()
def cerdas_ok(pl):
    """Regla biológica del optimizador: cerdas(y) <= 3 x cerdas(y-1) + compradas(y)."""
    b = pl['b']; cb = list(pl['com'].get('cerdas_compradas') or []) + [0.0] * 40
    lev = lambda y: 0.5 * sum(sum(b.get(a, [0.0] * ND)[:y + 1]) for a in ('CEC', 'CEK', 'LEC'))
    return all(lev(y) <= 3 * lev(y - 1) + cb[y] + 1e-6 for y in range(1, ND))
def valido(r, pl=None): return not r.get('pruebas') and r.get('agua13', {}).get('faltante_anual', 0) <= 1e-6 and (pl is None or cerdas_ok(pl))
def movs(pl, ys, adelantar=False):
    out = []
    for a, v in pl['b'].items():
        for y in ys:
            if 0 <= y < ND - 1 and v[y] > 1e-6: out.append(('b', a, y, 1))
            if adelantar and 1 <= y < ND and v[y] > 1e-6: out.append(('b', a, y, -1))
    for k, y in pl['fix'].items():
        if y is None or y not in ys: continue
        if y < ND - 1: out.append(('fix', k, y, 1))
        if adelantar and y >= 1: out.append(('fix', k, y, -1))
    for l, y in pl['com'].get('locales', {}).items():
        if y not in ys: continue
        if y < ND - 1: out.append(('loc', l, y, 1))
        if adelantar and y >= 2: out.append(('loc', l, y, -1))
    return out
def aplica(pl, mv):
    pl = copy.deepcopy(pl); t, k, y, d = mv
    if t == 'b':
        pl['b'][k][y + d] += pl['b'][k][y]; pl['b'][k][y] = 0.0
    elif t == 'fix':
        pl['fix'][k] = y + d
        if d > 0:
            for a in FIX[k]['req']:                           # lo que necesita la instalación se posterga con ella
                if a in pl['b'] and pl['b'][a][y] > 1e-6: pl['b'][a][y + 1] += pl['b'][a][y]; pl['b'][a][y] = 0.0
    else:
        pl['com']['locales'][k] = y + d
    return pl
def ev(pl):
    try: return medir13(pl)
    except Exception: return None
r = ev(pl0); pl = pl0; hist = [dict(fase=0, mov=None, ext=r['ext'], van=r['van'], aporte=r['aporte'], mes=r['mes_ext'])]
print('inicio', round(r['ext']), round(r['van']), r['mes_ext'], r['pruebas'], flush=True)
# fase 1
for paso in range(40):
    if r['ext'] <= objetivo: break
    y0 = (r['mes_ext'] - 1) // 12; best = None
    for mv in movs(pl, range(0, ND), adelantar=True):
        p2 = aplica(pl, mv); r2 = ev(p2)
        if r2 is None or not valido(r2, p2) or r2['ext'] >= r['ext'] - 100: continue
        ok = r2['ext'] <= objetivo
        sc = (r['van'] - r2['van']) / (r['ext'] - r2['ext'])
        key = (0 if ok else 1, -r2['van'] if ok else sc)
        if best is None or key < best[0]: best = (key, mv, r2, p2)
    if best is None: print('fase 1 sin movimientos', flush=True); break
    _, mv, r, pl = best
    hist.append(dict(fase=1, mov=list(mv), ext=r['ext'], van=r['van'], aporte=r['aporte'], mes=r['mes_ext']))
    print('f1', mv, round(r['ext']), round(r['van']), r['mes_ext'], round(time.time() - t0), flush=True)
# fase 2
if r['ext'] <= objetivo:
    for ronda in range(RONDAS):
        best = None
        for mv in movs(pl, range(0, ND), adelantar=True):
            p2 = aplica(pl, mv); r2 = ev(p2)
            if r2 is None or not valido(r2, p2) or r2['ext'] > objetivo or r2['van'] <= r['van'] + 200: continue
            if best is None or r2['van'] > best[1]['van']: best = (mv, r2, p2)
        if best is None: break
        mv, r, pl = best
        hist.append(dict(fase=2, mov=list(mv), ext=r['ext'], van=r['van'], aporte=r['aporte'], mes=r['mes_ext']))
        print('f2', mv, round(r['ext']), round(r['van']), r['mes_ext'], round(time.time() - t0), flush=True)
        json.dump(dict(r, plan=pl, nombre=src.get('nombre'), spec=spec, ls=hist, origen=f_in, milp=src.get('milp'), hist=src.get('hist')), open(f_out, 'w'), default=float)
out = dict(r, plan=pl, nombre=src.get('nombre'), spec=spec, ls=hist, origen=f_in, milp=src.get('milp'), hist=src.get('hist'))
json.dump(out, open(f_out, 'w'), default=float)
print('FIN', round(r['ext']), round(r['van']), round(r['aporte']), 'ok' if r['ext'] <= objetivo else 'NO', flush=True)
