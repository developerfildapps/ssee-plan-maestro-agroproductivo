# -*- coding: utf-8 -*-
"""Frontera estructural (versión 19): parte del plan de una propuesta y evalúa todas las combinaciones de grupos de actividades que se
pueden sacar, con el mismo calendario para lo que queda. Mide efectivo externo, VAN de la explotación, VAN económico con el jornal de la
Orden a USD 25 y a USD 20, cobertura media y sostenida con fondo de reposición, empleo pago, jornales de la Orden y maíz comprado.
Uso: python3 frontera19.py <resultado.json> <avi conv|guad> <salida.json>"""
import sys, json, os, copy, itertools, time
f_in, AVIK, f_out = sys.argv[1], sys.argv[2], sys.argv[3]; sys.argv = ['x']; os.chdir('/home/claude/v6'); sys.path.insert(0, '/home/claude/v6')
import numpy as np
import v13
from v13 import *
import comercial17 as C17, com18
RES_ = json.load(open(f_in)); spec = RES_['spec']; pl0 = copy.deepcopy(RES_['plan'])
J0 = json.load(open('/home/claude/v13/avicola13.json')); J = J0['mod']; KC = 3*J0['pres']['canas']/J['ub_poc']
AVI = dict(guad=dict(J, canas_lote=KC), conv=dict(J, obra_m2=70.0, equipo_m2=30.0, jor_m2=1.5))
esc = dict(spec.get('esc', {})); esc['comercial'] = True
escenario13(spec.get('tec', 'cen'), spec.get('precio', 'loc'), avi=AVI[AVIK], **esc)
com18.P18.update(spec.get('p18', {})); C17.P.update(spec.get('c17', {})); C17.P['estructura'] = None
GR = dict(pollos=dict(b=['POC', 'POB']), cerdos=dict(b=['CEC', 'CEK', 'CEE', 'CEB', 'LEC'], fix=['SIT2'], cerdas=True), chacinados=dict(b=['CHP', 'CHL', 'CHC'], fix=['SALA']),
          lecheria=dict(b=['VAB', 'VAK', 'VAS', 'VAF', 'VABr', 'VAKr', 'VASr', 'VAFr', 'QUE'], fix=['LAC']), venta_cana=dict(b=['PRE'], fix=['PRES']), local=dict(loc=True))
presentes = [g for g, d in GR.items() if (any(sum(pl0['b'].get(a, [0])) > 1e-6 for a in d.get('b', [])) or (d.get('loc') and pl0['com'].get('locales')))]
df = 1 / 1.1 ** np.arange(1, 26); reg = slice(15, 25)
def quitar(pl, grupos):
    pl = copy.deepcopy(pl)
    for g in grupos:
        d = GR[g]
        for a in d.get('b', []):
            if a in pl['b']: pl['b'][a] = [0.0] * len(pl['b'][a])
        for k in d.get('fix', []): pl['fix'][k] = None
        if d.get('cerdas'): pl['com']['cerdas_compradas'] = [0.0] * len(pl['com'].get('cerdas_compradas') or [])
        if d.get('loc'): pl['com']['locales'] = {}
    activos = {a for a, v in pl['b'].items() if sum(v) > 1e-6}
    for k, y in list(pl['fix'].items()):                     # instalaciones que ya no usa ninguna actividad
        if y is not None and FIX[k]['req'] and not (set(FIX[k]['req']) & activos) and k not in ('PIL',): pl['fix'][k] = None
    return pl
def podar_agua(pl):
    for k in sorted([k for k, y in (pl.get('wat') or {}).items() if y is not None], key=lambda k: -pl['wat'][k]):
        y0 = pl['wat'][k]; pl['wat'][k] = None
        try:
            d = simular(pl, detalle=True); L = d['L']
            if agua13({a: float(L[a][-1]) for a in L if L[a][-1] > 1e-6}, pl['wat']).get('faltante_anual', 0) > 1e-6: pl['wat'][k] = y0
        except Exception: pl['wat'][k] = y0
    return pl
def medir(pl):
    r = medir13(pl); d = simular(pl, detalle=True); R = d['R']
    g = lambda k: np.array(R[k][:25], float)
    cj, ap, ev, jh, gasto, rep = g('caja_unidad'), g('aporte'), g('evitado'), g('jor_hundidos'), g('gasto_com'), g('reposicion')
    t0 = next((y for y in range(25) if rep[y] > 1.0), None)
    if t0 is not None:
        n_ = np.arange(1, 25 - t0 + 1); prov = float(max(rep[t0:].mean(), (np.cumsum(rep[t0:]) / n_).max())); apf = ap.copy(); apf[t0:] = ap[t0:] + rep[t0:] - prov
    else: apf = ap.copy()
    cob = ap / gasto; cobf = apf / gasto
    sost = lambda c, u=0.6: next((2027 + y for y in range(25) if (c[y:] >= u - 1e-9).all()), None)
    out = dict(ext=r['ext'], mes_ext=r['mes_ext'], pruebas=r['pruebas'], agua=r['agua13'].get('faltante_anual', 0), aporte=float(ap[reg].mean()), caja=float(cj[reg].mean()),
               cob=float(cob[reg].mean()), cob_min=float(cob[reg].min()), cobf_min=float(cobf[reg].min()), sost60_f=sost(cobf), sost50_f=sost(cobf, 0.5),
               van_expl=float((cj * df).sum()), van_aporte=float((ap * df).sum()))
    for w in (25.0, 20.0):
        e = ap - jh * w; out[f'van_econ_{int(w)}'] = float((e * df).sum()); out[f'van_econ_{int(w)}_res'] = float((e * df).sum() + e[reg].mean() / 0.1 * df[-1])
    out.update(jeq=float(((cj + ev) * df).sum() / max(1.0, (jh * df).sum())), jor_orden=float(jh[reg].mean()), emp=float(np.mean(R['jor_contratados'][15:25]) / 250.0),
               maiz_comp=float(np.mean(np.maximum(np.array(R['maiz_uso'][15:25]) - np.array(R['maiz_prod'][15:25]), 0))), ventas=float(np.mean(R['ventas'][15:25])))
    return out
res = []; t = time.time()
combos = [c for k in range(len(presentes) + 1) for c in itertools.combinations(presentes, k) if not ('cerdos' in c and 'chacinados' not in c and 'chacinados' in presentes)]
for c in combos:
    pl = podar_agua(quitar(pl0, c))
    try: m = medir(pl)
    except Exception as e: m = dict(error=repr(e)[:200])
    m.update(quitados=list(c), avi=AVIK); res.append(m)
    print(AVIK, c, {k: (round(v) if isinstance(v, float) and abs(v) > 5 else (round(v, 3) if isinstance(v, float) else v)) for k, v in m.items() if k in ('ext', 'cob', 'cobf_min', 'sost60_f', 'van_expl', 'van_econ_25', 'van_econ_20', 'emp', 'jor_orden')}, round(time.time() - t), flush=True)
json.dump(dict(base=f_in, avi=AVIK, presentes=presentes, combos=res), open(f_out, 'w'), default=float)
