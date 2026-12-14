# -*- coding: utf-8 -*-
"""Fichas por actividad, dietas de tilapia y de lechería, tierra, restricciones activas y calendario del proyecto maestro."""
import sys, json
plan = sys.argv[1]; sal = sys.argv[2]; esc = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
sys.argv = ['x']
import numpy as np
import v13
from v13 import *
sys.path.insert(0, '/home/claude/v30'); import estado30   # versión 30
src, pl, _LAB = estado30.prepara(plan)
for _k, _v in (src.get('spec') or {}).get('g', {}).items(): G[_k] = _v          # v19: parámetros de la corrida (construcción progresiva)
d = simular(pl, detalle=True); ND = estado30.ajusta(d, pl); R = d['R']; L = d['L']; Y = 19; pm = G['p_maiz_c']
YR = slice(15, 25)                                      # régimen 2042-2051: promedio de los diez años
mr = lambda v: float(np.mean(np.asarray(v, float)[YR]))
# ---------- destino de cada producto en régimen
prod = {}
import flujos132 as _FL
_DS = _FL.calcular(pl, d)['dest']                      # mismo destino que la matriz de trazabilidad (incluye queso adicional, mermas y uso interno)
for p in S.PK:
    if p not in _DS: continue
    pr = PROD[p]; ds = _DS[p]; v1 = mr(ds['v1']); v2 = mr(ds['v2']); au = mr(ds['auto']); bruto = mr(ds['bruto'])
    if bruto <= 0: continue
    prod[p] = dict(n=pr.get('n', p), u=pr['u'], producido=bruto, proceso=mr(ds['proceso']), uso_interno=mr(ds['obra']) + mr(ds['uso']), merma=mr(ds['merma']), auto=au, venta1=v1, venta2=v2,
                   sin_destino=mr(ds['desp']), precio1=(mr(ds['fac'])/(v1+v2) if v1+v2 > 1e-9 else pr['s1'][1]), precio2=pr.get('s2') or 0.0, precio_auto=pr['pa'], fact=mr(ds['fac']), ahorro=au*pr['pa'])
# ---------- ficha por actividad
UBI = dict(GRJ='Sitio de granjas sur-sudeste (UTM 550745 E, 9816715 N)', GR2='Segundo sitio de granjas en el bloque sur, a ubicar con GPS a 700 m o más del sitio avícola', BJD='Bajo junto a Lepanto (centro UTM 550126 E, 9817202 N)',
           RIP='Riberas y fondos de valle', REC='Laderas fuertes del bloque norte', SEC='Vegetación secundaria (unidad SAF)', PL='Tierra plana abierta junto al núcleo', LAD='Ladera abierta del bloque norte', BAJ='Borde del bajo')
OTR = dict(QUE='Planta láctea en el núcleo', PRE='Planta de preservado en el núcleo', CHP='Sala de despiece y chacinados en el núcleo', CHL='Sala de despiece y chacinados en el núcleo', CHC='Sala de despiece y chacinados en el núcleo', MAN='Tostadora en el núcleo',
           MIE='Apiarios en el borde del bosque', GAP='Gallinero existente', LEG='Asociadas al maíz')
fich = []
ing_act = {a: 0.0 for a in L}; aho_act = {a: 0.0 for a in L}
for p, q in prod.items():
    tot = sum(mr(L[a])*A[a]['out'].get(p, 0) for a in L if A[a]['out'].get(p, 0) > 0)
    for a in L:
        o = A[a]['out'].get(p, 0)
        if o > 0 and tot > 0: f = mr(L[a])*o/tot; ing_act[a] += f*q['fact']; aho_act[a] += f*q['ahorro']
# el valor de los insumos propios procesados se asigna a la planta que vende; la actividad primaria figura con venta cero cuando todo va a proceso
for a in sorted(L, key=lambda a: -ing_act.get(a, 0)):
    lv = mr(L[a])
    if lv < 1e-6: continue
    q = A[a]; ini = next((2027+y for y in range(ND) if L[a][y] > 1e-6), None); pleno = next((2027+y for y in range(25) if L[a][y] >= 0.98*lv), None)
    costo = lv*(q['cost'] + max(q.get('maiz', 0), 0)*pm); jor = lv*q['jor']
    fich.append(dict(a=a, n=q['n'], u=q['u'], escala=lv, clase=q['land'][0], superficie=lv*q['land'][1] if q['land'][0] else 0.0, ubicacion=UBI.get(q['land'][0]) or OTR.get(a, 'Núcleo'),
                     productos={p: lv*o for p, o in q['out'].items()}, maiz_kg=lv*q.get('maiz', 0), facturacion=ing_act.get(a, 0.0), ahorro=aho_act.get(a, 0.0), costo=costo, jornales=jor,
                     ganancia=ing_act.get(a, 0.0) - costo, inversion=float(sum(pl['b'][a]))*q['inv'], capital_trabajo=float(sum(pl['b'][a]))*v11.WCU.get(a, 0.0), agua_mes_seco=lv*q.get('agua', 0), inicio=ini, pleno=pleno))
# ---------- tierra y restricciones activas
tierra = {cl: dict(disponible=av, usada=sum(mr(L[a])*A[a]['land'][1] for a in L if A[a]['land'][0] == cl)) for cl, av in LAND.items()}
act = []
for cl, t in tierra.items():
    if t['disponible'] > 0 and t['usada'] >= 0.98*t['disponible']: act.append(f'tierra {cl}: {t["usada"]:.2f} de {t["disponible"]:.2f} ha')
cons = 0.0
for a in ('TIL', 'CEK', 'MIE', 'CAF', 'PRE'):
    if a in L and mr(L[a]) >= 0.98*UB[a] > 0: act.append(f'tope de {a}: {mr(L[a]):.2f}')
if d.get('com'):                                              # sistema comercial: capacidad de canal agotada en el año de régimen
    import comercial17 as _c17
    o_ = d['com'][Y]
    for (p_, c_, l_), q_ in o_['x'].items():
        if c_ == 'ORI': continue
        cap_ = _c17.capacidad(p_, c_, l_, S6.COM17['pc'], 99)
        if q_ >= 0.98*cap_ > 0 and p_ in ('pollo', 'cerdo', 'queso', 'tilapia', 'huevo'): act.append(f'mercado de {p_} en {c_} {l_}: {q_:.0f} de {cap_:.0f}')
# ---------- dietas de tilapia y de lechería con el mismo método
v12.REQ.clear(); v12.REQ.update(tilapia_inicio=('c', 3000, 32.0, 1.70, 0.90, 5.0, 0.10, 0.05, 0.04), tilapia_engorde=('c', 2900, 28.0, 1.45, 0.80, 6.0, 0.20, 0.05, 0.04),
                               vaca_concentrado=('c', 2950, 16.0, 0.60, 0.80, 9.0, 0.35, 0.02, 0.03), ternero_iniciador=('c', 3100, 18.0, 0.85, 0.80, 6.0, 0.10, 0.03, 0.04))
try: die = {k: dict(costo=float(v['costo']), mezcla={i: float(x) for i, x in v['mezcla'].items()}, pb=float(v['pb']), em=float(v['em'])) for k, v in v12.dietas('cen', pm).items()}
except Exception as e: die = dict(error=str(e))
out = dict(prod=prod, fichas=fich, tierra=tierra, activas=act, dietas=die, consumidores=cons,
           anual={k: [float(x) for x in np.array(R[k])[:25]] for k in ('ventas', 'evitado', 'costos', 'mo_contratada', 'estructura', 'coord', 'inversion', 'reposicion', 'jornales', 'jor_contratados', 'caja_unidad', 'aporte', 'economico')},
           Ly={a: [float(x) for x in L[a][:ND]] for a in L if max(L[a]) > 1e-6}, fix={k: (None if v is None else 2027+v) for k, v in pl['fix'].items()}, wat={k: (None if v is None else 2027+v) for k, v in pl['wat'].items()},
           inv_fix={k: FIX[k]['c'] for k in pl['fix'] if pl['fix'][k] is not None}, inv_wat={k: WAT[k]['c'] for k in pl['wat'] if pl['wat'][k] is not None}, nombres_fix={k: FIX[k]['n'] for k in FIX}, nombres_wat={k: WAT[k]['n'] for k in WAT},
           b={a: [float(x) for x in pl['b'][a]] for a in pl['b'] if sum(pl['b'][a]) > 0}, inv_unit={a: float(A[a]['inv']) for a in pl['b'] if sum(pl['b'][a]) > 0}, wcu={a: float(v11.WCU.get(a, 0.0)) for a in pl['b'] if sum(pl['b'][a]) > 0})
json.dump(out, open(sal, 'w'), default=float)
print('fichas', len(fich), 'facturación', round(sum(f['facturacion'] for f in fich)), 'ventas modelo', round(float(R['ventas'][Y])), 'activas', act); print('dietas', {k: (round(v['costo'], 3) if 'costo' in v else v) for k, v in die.items()} if 'error' not in die else die)
for f in fich: print(f"{f['a']:4s} {f['n'][:38]:38s} {f['escala']:8.2f} {f['u'][:18]:18s} sup {f['superficie']:5.2f} fact {f['facturacion']:9.0f} costo {f['costo']:8.0f} jor {f['jornales']:6.0f} inv {f['inversion']:7.0f} {f['inicio']} {f['pleno']}")
