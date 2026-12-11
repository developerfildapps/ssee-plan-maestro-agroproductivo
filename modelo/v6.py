# -*- coding: utf-8 -*-
"""Versión 6: agroindustria, venta directa y cuatro escalas de capital. Parte del modelo v5.1 (sistema6 = sistema.py parcheado)."""
import sys, json, numpy as np
import sistema6 as S
from sistema6 import *
G['ptope'] = 100; G['hired_max_mes'] = 1e5; G['coord_costo'] = 12000.0     # administrador a USD 1.000 por mes (supuesto)
A['CAF']['out'] = dict(cafe=169.0)          # rinde medio de Manabí 2025 (El Diario 25/06/2026) hasta medir el propio
# ---- productos: canal de venta directa (s1) con tope = q por cada 1.000 consumidores atendidos (PV)
PROD['cerdo'].update(s1=(0, 4.19), q=12000.0)      # USD 1,90/lb de canal; 12 kg por persona
PROD['pollo'].update(s1=(0, 2.76), q=28000.0)      # USD 1,25/lb; 28 kg por persona
PROD['huevo'].update(s1=(520, 3.40), q=7000.0)     # USD 3,50 por cubeta menos empaque; 7 cubetas por persona
PROD['hort'].update(s1=(0, 0.60), q=20000.0)
PROD['fruta'].update(s1=(0, 0.50), q=20000.0)
PROD['plat'].update(s1=(0, 0.30), q=20000.0)
PROD['cafe'].update(s1=(0, 7.39), q=540.0)
PROD['miel'].update(s1=(300, 8.0), q=50.0)
PROD['mani'] = dict(n='Maní tostado, pasta y sal prieta', u='lb', dem=2.0, pa=2.50, s1=(0, 2.30), s2=None, q=2000.0)
PROD['chac'] = dict(n='Chacinados', u='kg', dem=2.0, pa=6.61, s1=(0, 6.00), s2=None, q=2000.0)
for p in ('mani', 'chac'): S.PK.append(p)
base = dict(land=(None, 0), mes=uni(), mult=(1, 1, 1), fert=0)
A['CEC'] = dict(base, n='Cerdos de engorde, módulo comercial', u='lote de 10 por año', inv=800, invj=10, vida=12, repo=0.6, cost=1340, jor=15, agua=1.2, maiz=1660, out=dict(cerdo=735), ramp=[1], N=12)
A['POC'] = dict(base, n='Pollos parrilleros, módulo comercial', u='lote de 100 por año', inv=150, invj=3, vida=12, repo=0.6, cost=249, jor=3, agua=0.1, maiz=294, out=dict(pollo=183), ramp=[1], N=4)
A['GAC'] = dict(base, n='Gallinas ponedoras, módulo comercial', u='100 aves', inv=2000, invj=20, vida=12, repo=0.6, cost=1477, jor=10, agua=0.75, maiz=2400, out=dict(huevo=876), ramp=[.85, 1], N=30)
A['PV'] = dict(base, n='Punto de venta propio', u='1.000 consumidores', inv=8000, invj=20, vida=10, repo=0.5, cost=21500, jor=0, agua=0, maiz=0, out={}, ramp=[.5, .8, 1], N=0)
A['CHA'] = dict(base, n='Chacinados', u='1.000 kg por año', inv=500, invj=5, vida=10, repo=0.5, cost=600, jor=25, agua=2, maiz=0, out=dict(chac=1000, cerdo=-1200), ramp=[1], N=0)
A['MAN'] = dict(base, n='Procesado de maní', u='1.000 lb por año', inv=300, invj=2, vida=10, repo=0.5, cost=1176, jor=6, agua=0, maiz=0, out=dict(mani=1000), ramp=[1], N=0)
NEW = ['CEC', 'POC', 'GAC', 'PV', 'CHA', 'MAN']
for a in NEW: S.AK.append(a); FAM[a] = a; S.FAMK.append(a)
G0.update(CEC=40, POC=150, GAC=15, PV=1, CHA=2, MAN=2)
UB.update(CEC=400, POC=3000, GAC=150, PV=15, CHA=40, MAN=40)
S.MINS.update(CEC=30, POC=100, GAC=10)
S.PASO6.update(PV=0.05, CHA=0.1, MAN=0.1, HUE=0.01)
for k in ('BOD',): FIX[k]['req'] += ['CEC', 'POC', 'GAC']
FIX['MOL2'] = dict(n='Planta de balanceado de 1 a 2 t por hora', c=18000, req=['CEC', 'POC', 'GAC'], vida=15)
FIX['FRIO'] = dict(n='Camioneta con furgón térmico y cámara de frío', c=25000, req=['PV'], vida=8)
FIX['SALA'] = dict(n='Sala de despiece, chacinados y faena de aves con permisos', c=15000, req=['PV', 'CHA', 'CEC', 'POC'], vida=15)
FIX['TOS'] = dict(n='Tostadora y molino para maní y café', c=2500, req=['MAN'], vida=10)
for k in ('MOL2', 'FRIO', 'SALA', 'TOS'): S.FK.append(k)
POB3 = 78117 + 41879 + 25630; POB6 = POB3 + 271145 + 322925 + 99937
OBJ = 0.6 * 100 * 450 * 12 * 11 / 12

def modelo(K, pv=15, **kw):
    m = dict(K=K, obj='aporte', alb=True, aprendizaje=True, tlim=120, ub=dict(MZL=1.0, PV=pv), ub_hasta={('CAF', 3): 1.0, ('PV', 0): 0.0},
             bmax=dict(CAF=1.5, PV=2))
    m.update(kw); return m

def pmx(f_dir=1.0, f_maiz=1.0):
    pm = {p: np.full(NY, f_dir if PROD[p].get('q') else 1.0) for p in PK}; pm['maiz'] = np.full(NY, f_maiz); return pm

def informe(pl):
    d = simular(pl, detalle=True); R = d['R']; L = d['L']; k = d['K']
    reg = slice(15, 25)
    o = dict(plan=pl, K={q: (float(v) if not isinstance(v, bool) else v) for q, v in k.items()},
             R={q: [round(float(x), 1) for x in R[q]] for q in ('aporte', 'ventas', 'evitado', 'costos', 'mo_contratada', 'inversion', 'reposicion', 'jornales', 'jor_contratados', 'maiz_comp', 'maiz_prod', 'coord', 'caja_unidad', 'gasto_com', 'agua_dem', 'agua_disp')},
             L={a: [round(float(x), 2) for x in L[a]] for a in AK}, v1={p: [round(float(x), 1) for x in d['v1'][p]] for p in PK},
             v2={p: [round(float(x), 1) for x in d['v2'][p]] for p in PK}, auto={p: [round(float(x), 1) for x in d['auto'][p]] for p in PK},
             desp={p: [round(float(x), 1) for x in d['desp'][p]] for p in PK}, prod={p: [round(float(x), 1) for x in d['prod'][p]] for p in PK})
    o['regimen'] = float(np.mean(R['aporte'][reg])); o['cob'] = o['regimen'] / float(R['gasto_com'][20])
    o['anio60'] = next((2027 + y for y in range(NY) if R['aporte'][y] >= OBJ), None)
    o['ventas_reg'] = float(np.mean(R['ventas'][reg])); o['evit_reg'] = float(np.mean(R['evitado'][reg]))
    o['jor_reg'] = float(np.mean(R['jornales'][reg])); o['jorc_reg'] = float(np.mean(R['jor_contratados'][reg])); o['maizc_reg'] = float(np.mean(R['maiz_comp'][reg]))
    o['pv'] = float(L['PV'][-1]); o['cuota3'] = o['pv'] * 1000 / POB3; o['cuota6'] = o['pv'] * 1000 / POB6
    o['estres'] = {}
    def reg_de(**kw):
        dd = simular(pl, detalle=True, **kw); return float(np.mean(dd['R']['aporte'][reg])), float(dd['K']['van_aporte'])
    o['estres']['Base'] = (o['regimen'], k['van_aporte'])
    o['estres']['Precios de venta directa 10 % más bajos'] = reg_de(pm=pmx(0.9))
    o['estres']['Precios de venta directa 20 % más bajos'] = reg_de(pm=pmx(0.8))
    o['estres']['Maíz 20 % más caro'] = reg_de(pm=pmx(1.0, 1.2))
    o['estres']['Costos de insumos 10 % más altos'] = reg_de(costo_m=1.1)
    o['estres']['Todo el trabajo pago'] = reg_de(sunk_frac=0.0)
    o['estres']['Precios 10 % más bajos y costos 10 % más altos'] = reg_de(pm=pmx(0.9), costo_m=1.1)
    return o

if __name__ == '__main__':
    out = {}
    try: out = json.load(open('res_v6.json'))
    except Exception: pass
    corr = dict(V20=modelo(20000), V50=modelo(50000), V100=modelo(100000), VMAX=modelo(5e6),
                VMAX_pv5=modelo(5e6, pv=5), VMAX_pv10=modelo(5e6, pv=10), VMAX_pv25=modelo(5e6, pv=25), V0_sinPV=modelo(5e6, pv=0))
    for k in (sys.argv[1:] or list(corr)):
        try:
            pl = redondear(optimizar(corr[k])); o = informe(pl); out[k] = o
            K = o['K']
            print(k, 'reg', round(o['regimen']), 'cob', round(o['cob']*100, 1), 'VAN', round(K['van_aporte']), 'inv1', round(K['inv_inicial']), 'inv2', round(K['inv_2a']), 'inv10', round(K['inv_10a']),
                  'cap', round(K['max_capital']), 'a60', o['anio60'], 'PV', o['pv'], 'jor', round(o['jor_reg']), 'jorc', round(o['jorc_reg']), 'maizc_t', round(o['maizc_reg']/1000), flush=True)
            print('   L2036', {a: o['L'][a][9] for a in AK if o['L'][a][9] > 0}, 'fix', pl['fix'], 'wat', pl['wat'], flush=True)
            print('   aporte', [round(x/1000) for x in o['R']['aporte'][:15]], flush=True)
        except Exception as ex:
            print(k, 'ERROR', repr(ex), flush=True)
        json.dump(out, open('res_v6.json', 'w'), indent=1)
