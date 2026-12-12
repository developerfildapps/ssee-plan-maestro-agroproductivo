# -*- coding: utf-8 -*-
"""Métricas completas de una propuesta (versión 19: agrega VAN económico a USD 20, valor residual, jornal de equilibrio, cobertura sostenida,
trabajo por actividad y por mes, animales comprados y propios). Versión 18: vuelve a simular el plan y calcula caja mensual, política de transferencias,
VAN y TIR de la explotación, valor actual de las transferencias, rentabilidad económica, capital de trabajo, compras externas.
Uso: python3 metricas18.py <resultado.json> <salida.json> [stress json]"""
import sys, json, os, copy
f_in, f_out = sys.argv[1], sys.argv[2]; stress = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
sys.argv = ['x']; os.chdir('/home/claude/v6'); sys.path.insert(0, '/home/claude/v6')
import numpy as np
import v13
from v13 import *
import comercial17 as C17, com18

RES_ = json.load(open(f_in)); spec = RES_['spec']; pl = copy.deepcopy(RES_['plan'])
J0 = json.load(open('/home/claude/v13/avicola13.json')); J = J0['mod']; KC = 3*J0['pres']['canas']/J['ub_poc']
AVI = dict(guad=dict(J, canas_lote=KC), conv=dict(J, obra_m2=70.0, equipo_m2=30.0, jor_m2=1.5))
avi = dict(AVI[spec.get('avi', 'conv')])
if stress.get('f_obra'): avi['obra_m2'] *= stress['f_obra']; avi['equipo_m2'] *= stress['f_obra']
esc = dict(spec.get('esc', {})); esc['comercial'] = True
for k in ('f_precio', 'f_costo', 'f_dem', 'f_agua', 'f_part', 'cana'):
    if k in stress: esc[k] = stress[k]
escenario13(stress.get('tec', spec.get('tec', 'cen')), stress.get('precio', spec.get('precio', 'loc')), avi=avi, **esc)
for k, v in spec.get('ub', {}).items(): UB[k] = v
com18.P18.update(spec.get('p18', {})); C17.P.update(spec.get('c17', {})); C17.P['estructura'] = None
if 'fund' in spec:
    import v8; v8.FUND = spec['fund']
for k, v in spec.get('g', {}).items(): G[k] = v
if stress.get('sin_guadua'):                                      # versión 19: la guadua no cumple sus condiciones y todo el galpón se hace convencional
    G.pop('poc_mixto', None); G.pop('cana_previa_comprada', None)
for k, v in spec.get('p13', {}).items(): P13[k] = v
if stress.get('incobrable'): C17.P['incobrable'] = {k: v * stress['incobrable'] for k, v in C17.P['incobrable'].items()}
if stress.get('rampa_lenta'):
    C17.P['rampa'] = dict(C17.P['rampa'], MIN=[0.2, 0.4, 0.6, 0.8, 1.0], INS=[0.2, 0.4, 0.6, 0.8, 1.0], LOC=[0.4, 0.6, 0.8, 1.0], MAY=[0.4, 0.7, 1.0])
if stress.get('f_orden'): G['sunk_frac'] = G.get('sunk_frac', 1.0) * stress['f_orden']; G['obra_frac'] = G.get('obra_frac', 1.0) * stress['f_orden']
if stress.get('f_rinde'):
    for a in S.AK:
        if A[a]['out']: A[a]['out'] = {p: (v * stress['f_rinde'] if v > 0 else v) for p, v in A[a]['out'].items()}
def demorar(acts, n):
    for a in acts:
        if a in pl['b']:
            v = list(pl['b'][a]); pl['b'][a] = ([0.0]*n + v)[:len(v)]
            pl['b'][a][-1] += sum(v) - sum(pl['b'][a])
if stress.get('demora_cerdos'): demorar(('CEK',), stress['demora_cerdos']); pl['fix']['SIT2'] = None if pl['fix'].get('SIT2') is None else min(ND-1, pl['fix']['SIT2'] + stress['demora_cerdos'])
if stress.get('demora_repro'): demorar(('VABr', 'VAKr', 'VASr', 'VAFr'), stress['demora_repro'])
for a_, n_ in (stress.get('demora') or {}).items(): demorar((a_,), n_)
for k_, n_ in (stress.get('demora_fix') or {}).items():
    if pl['fix'].get(k_) is not None: pl['fix'][k_] = min(ND-1, pl['fix'][k_] + n_)
    if pl['wat'].get(k_) is not None: pl['wat'][k_] = min(ND-1, pl['wat'][k_] + n_)
if stress.get('demora_locales'):
    pl['com']['locales'] = {l: min(ND-1, y + stress['demora_locales']) for l, y in pl['com']['locales'].items()}
if stress.get('demora_vegetal'): demorar(('GUR', 'GUL', 'GUB', 'FRU', 'CAF', 'CAC'), stress['demora_vegetal'])

d = simular(pl, detalle=True); R = d['R']
cm = caja_mensual(pl, meses=300); un = np.array(cm['unidad']); ap_m = np.array(cm['aporte'])
ny = 25; df = 1 / 1.1 ** np.arange(1, ny + 1)
cj = np.array(R['caja_unidad'][:ny], float); ap = np.array(R['aporte'][:ny], float); ev = np.array(R['evitado'][:ny], float)
gasto = np.array(R['gasto_com'][:ny], float); reg = slice(15, 25)
acum = np.cumsum(un); ext = float(-min(0.0, acum.min())); mes_ext = int(np.argmin(acum)) + 1
# política de financiamiento y transferencias: los aportes externos cubren el saldo negativo; no se transfiere al seminario hasta que pasa el
# mínimo de la caja acumulada; desde entonces, cada diciembre se transfiere lo que excede una reserva de dos meses de egresos y lo que hará falta
# para cubrir los saldos negativos que todavía vengan
bal = 0.0; aportes_ext = 0.0; transf = np.zeros(ny); salida_mes = np.zeros(len(un))
egr = np.array([max(0.0, -x) for x in un])
for m in range(len(un)):
    bal += un[m]
    if bal < 0: aportes_ext += -bal; bal = 0.0
    if m % 12 == 11 and m + 1 >= mes_ext:
        y = m // 12
        if y >= ny: break
        fut = np.cumsum(un[m+1:]); falta = float(max(0.0, -fut.min())) if len(fut) else 0.0
        res_ = egr[max(0, m-11):m+1].sum() / 6.0
        t = max(0.0, bal - res_ - falta)
        transf[y] = t; bal -= t
primer = next((2027 + y for y in range(ny) if transf[y] > 1.0), None)
tir = None
xs = np.linspace(-0.9, 3.0, 8000); v = np.array([(cj / (1 + x) ** np.arange(1, ny + 1)).sum() for x in xs])
i = next((k for k in range(1, len(xs)) if v[k-1] > 0 >= v[k]), None)
if i is not None: tir = float(xs[i])
acc = np.cumsum(cj); rec = next((2027 + y for y in range(ny) if acc[y] >= 0 and y >= 1 and acc[:y].min() < 0), None)
jh = np.array(R['jor_hundidos'][:ny], float)
econ = ap - jh * G['jornal']
L = d['L']; com = d['com']
cxc = np.array(R['cxc'][:ny], float)
stock = np.array([c['stock'] if c else 0.0 for c in com[:ny]])
maiz_comp = np.maximum(np.array(R['maiz_uso'][:ny]) - np.array(R['maiz_prod'][:ny]), 0)
out = dict(
    nombre=RES_['nombre'], tope=spec.get('tope'), stress=stress,
    ext=ext, mes_ext=mes_ext, anio_ext=2027 + (mes_ext - 1) // 12, mes_cal=(mes_ext - 1) % 12 + 1, aportes_externos=aportes_ext,
    inv10=float(np.sum(R['inversion'][:10]) + np.sum(R['reposicion'][:10])), inv20=float(np.sum(R['inversion'][:20]) + np.sum(R['reposicion'][:20])),
    inv_serie=[round(float(R['inversion'][y] + R['reposicion'][y])) for y in range(ny)],
    ct_max=float((cxc + stock).max()), ventas=float(np.mean(R['ventas'][reg])), caja=float(cj[reg].mean()), evitado=float(ev[reg].mean()),
    aporte=float(ap[reg].mean()), gasto=float(gasto[reg].mean()), cobertura=float(ap[reg].mean() / gasto[reg].mean()),
    cobertura_monetaria=float(cj[reg].mean() / gasto[reg].mean()), cobertura_min=float((ap[reg] / gasto[reg]).min()),
    transferible=float(transf[reg].mean()), transf=[round(float(x)) for x in transf], primer_aporte=primer,
    anio60=next((2027 + y for y in range(ny) if ap[y] >= 0.6 * gasto[y]), None), anio100=next((2027 + y for y in range(ny) if ap[y] >= gasto[y]), None),
    anio60_m=next((2027 + y for y in range(ny) if cj[y] >= 0.6 * gasto[y]), None),
    van_explotacion=float((cj * df).sum()), tir=tir, van_transf=float((transf * df).sum()), van_aporte=float((ap * df).sum()),
    van_economico=float((econ * df).sum()), van_ext=float((np.minimum(np.array([un[12*y:12*y+12].sum() for y in range(ny)]), 0) * df).sum()),
    recupero=rec, emp=float(np.mean(R['jor_contratados'][reg]) / 250.0),   # incluye el personal comercial (sistema6: com_fte × 250 jornales)
    emp_com=float(np.mean([(com[y]['fte'] if com[y] else 0.0) for y in range(15, 25)])), emp_campo=float(np.mean(R['jor_contratados'][reg]) / 250.0 - np.mean([(com[y]['fte'] if com[y] else 0.0) for y in range(15, 25)])),
    puestos_totales=float(np.mean(R['jornales'][reg]) / 250.0), jor_orden=float(np.mean(jh[reg])), jornales=float(np.mean(R['jornales'][reg])),
    madura=next((2027 + y for y in range(ny) if ap[y] >= 0.95 * ap[reg].mean()), None),
    tierra={cl: round(sum(L[a][ND-1] * A[a]['land'][1] for a in L if a in A and A[a]['land'][0] == cl), 2) for cl in LAND},
    maiz_comprado=float(maiz_comp[reg].mean()), maiz_propio=float(np.mean(R['maiz_prod'][reg])),
    costos=float(np.mean(R['costos'][reg])), mo=float(np.mean(R['mo_contratada'][reg])), com_costo=float(np.mean(R['com_costo'][reg])), com_personal=float(np.mean(R['com_personal'][reg])),
    serie=dict(ap=[round(float(x)) for x in ap], cj=[round(float(x)) for x in cj], ev=[round(float(x)) for x in ev], gasto=[round(float(x)) for x in gasto],
               ventas=[round(float(R['ventas'][y])) for y in range(ny)], acum_mes=[round(float(x)) for x in acum[:240]]),
    locales=sorted(com[ny-1]['locales']) if com[ny-1] else [], apertura=dict(pl['com']['locales']), camiones=list(pl['com']['camiones']),
    personal=com[20]['personal'] if com[20] else {}, canal=com[20]['ing_canal'] if com[20] else {},
    L={a: round(float(L[a][ND-1]), 3) for a in L if L[a][ND-1] > 1e-6},
)
# ------------------------------------------------------------------ versión 19
cob = ap / gasto; cobm = cj / gasto
def sost(c, u=0.6):
    return next((2027 + y for y in range(ny) if (c[y:] >= u - 1e-9).all()), None)
for w_ in (25.0, 20.0):
    e_ = ap - jh * w_; out[f'van_econ_{int(w_)}'] = float((e_ * df).sum()); out[f'flujo_econ_reg_{int(w_)}'] = float(e_[reg].mean())
    out[f'residual_econ_{int(w_)}'] = float(e_[reg].mean() / 0.10 * df[-1])
out['residual_expl'] = float(cj[reg].mean() / 0.10 * df[-1]); out['va_evitado'] = float((ev * df).sum()); out['va_jor_orden'] = float((jh * df).sum())
out['jornal_equilibrio'] = float(((cj + ev) * df).sum() / max(1.0, (jh * df).sum()))
out.update(cob_serie=[round(float(x), 4) for x in cob], cobm_serie=[round(float(x), 4) for x in cobm], primer60=next((2027 + y for y in range(ny) if cob[y] >= 0.6), None),
           sost60=sost(cob), sost60_m=sost(cobm), cob_min_reg=float(cob[reg].min()), cob_peor_anio=int(2042 + int(np.argmin(cob[reg]))),
           cob_min_desde_sost=(float(cob[sost(cob) - 2027:].min()) if sost(cob) else None), cob_transf=float(transf[reg].mean() / gasto[reg].mean()),
           cob_media_2035_2051=float(cob[8:25].mean()))
rep_ = np.array(R['reposicion'][:ny], float); t0_ = next((y for y in range(ny) if rep_[y] > 1.0), None)
if t0_ is not None:                                      # fondo de reposición: provisión anual constante desde la primera reposición, la mínima que nunca deja el fondo en negativo
    n_ = np.arange(1, ny - t0_ + 1); prov_ = float(max(rep_[t0_:].mean(), (np.cumsum(rep_[t0_:]) / n_).max()))
    apf_ = ap.copy(); apf_[t0_:] = ap[t0_:] + rep_[t0_:] - prov_; fondo_ = np.cumsum(prov_ - rep_[t0_:])
else:
    prov_ = 0.0; apf_ = ap.copy(); fondo_ = np.zeros(1)
cobf = apf_ / gasto
out.update(fondo_prov=prov_, fondo_desde=(None if t0_ is None else 2027 + t0_), fondo_min=float(fondo_.min()), fondo_final=float(fondo_[-1]),
           cobf_serie=[round(float(x), 4) for x in cobf], sost60_f=sost(cobf), cobf_min_reg=float(cobf[reg].min()), cobf_reg=float(cobf[reg].mean()),
           sost_max_f=float(cobf[next((y for y in range(ny) if (cobf[y:] >= cobf[reg].min() - 1e-9).all()), ny - 1):].min()))
b_ = pl['b']; Lf = d['L']; yr = 20
jor_act = {}; jor_mes = {}; jor_obra_act = {}
for a in Lf:
    if a not in A: continue
    jp = float(np.mean([Lf[a][y] * A[a]['jor'] for y in range(15, 25)])); jc_ = float(sum(b_.get(a, [0.0] * ND)[y] * A[a].get('invj', 0.0) for y in range(ND)))
    if jp > 0.5 or jc_ > 0.5:
        jor_act[a] = round(jp, 1); jor_obra_act[a] = round(jc_, 1); jor_mes[a] = [round(float(Lf[a][yr] * A[a]['jor'] * A[a]['mes'][m]), 1) for m in range(12)]
jm20 = np.array(d['jm'])[yr]; capm = cap_hundido()
out.update(jor_act=jor_act, jor_obra_act=jor_obra_act, jor_mes_act=jor_mes, jor_mes_total=[round(float(x), 1) for x in jm20], cap_orden_mes=round(float(capm), 1),
           jor_contr_mes=[round(float(max(0.0, x - capm)), 1) for x in jm20], jor_obra_total=float(sum(jor_obra_act.values())),
           jor_orden_serie=[round(float(x)) for x in jh], jor_contr_serie=[round(float(x)) for x in R['jor_contratados'][:ny]])
VA_ = [a for a in ('VAB', 'VAK', 'VAS', 'VAF') if a in b_]; VR_ = [a for a in ('VABr', 'VAKr', 'VASr', 'VAFr') if a in b_]
out.update(vacas_compradas=float(10 * sum(sum(b_[a]) for a in VA_)), vacas_propias_final=float(10 * sum(Lf[a][ND - 1] for a in VR_ if a in Lf)),
           vacas_final=float(10 * sum(Lf[a][ND - 1] for a in VA_ + VR_ if a in Lf)), cerdas_compradas=float(sum(pl['com'].get('cerdas_compradas') or [])),
           madres_final=float(0.5 * sum(Lf[a][ND - 1] for a in ('CEC', 'CEK', 'LEC') if a in Lf)))
json.dump(out, open(f_out, 'w'), default=float)
print(out['nombre'], json.dumps(stress), 'ext', round(ext), 'aporte', round(out['aporte']), 'caja', round(out['caja']), 'van_expl', round(out['van_explotacion']),
      'tir', None if tir is None else round(tir, 3), 'primer', primer, 'a60', out['anio60'], 'rec', rec, flush=True)
