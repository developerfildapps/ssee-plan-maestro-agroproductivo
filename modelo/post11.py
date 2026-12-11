# -*- coding: utf-8 -*-
"""Posproceso v11: frontera por tope de efectivo externo (envolvente de todas las corridas), tabla comparativa, sensibilidades, balances y series."""
import sys, json, copy, numpy as np
sys.argv = ['x']
import v11, crece11
from v11 import *
D = '/home/claude/v11/'; RR = {}
for f in ('res_a', 'res_b', 'res_c'):
    for k, v in json.load(open(D + f + '.json')).items():
        if not v.get('noviable'): RR[k] = v
for f in ('res_crece4a', 'res_crece4b', 'res_crece4c', 'res_crece5a', 'res_crece5b'):
    try:
        for k, v in json.load(open(D + f + '.json')).items():
            if not v.get('noviable'): RR[k + ('b' if '5' in f else '')] = v
    except Exception as e: print('falta', f)
FL = dict(REF=('cen', 'ref', {}), CON=('con', 'loc', {}), OPT=('opt', 'loc', {}), PED=('cen', 'loc', dict(pedidos=True)), TIL0=('cen', 'loc', dict(til_agua=0.0)))
def setesc(k):
    t, p, kw = FL.get(k, ('cen', 'loc', {})); escenario11(t, p, **kw)
    if k in ('AGX', 'BASEag', 'BASEngag'):
        for q in WAT: WAT[q]['m3mes'] = 0.0
escenario11('cen', 'loc')
SINPISO = ('S2', 'S5', 'S10', 'S20')        # esqueletos sin el piso de café y cacao: quedan fuera de la frontera
# ---- limpieza: cada inversión fija del bloque comercial entra el año de su primer uso; se acepta si no sube el efectivo externo y mejora el valor actual
for k in [k for k in RR if k[0] == 'C' and k[1:2].isdigit()]:
    pl = copy.deepcopy(RR[k]['plan']); cambio = False
    for q in FK:
        if q in ('MOL', 'FAE') or pl['fix'].get(q) is None or not any(a in crece11.TODOS for a in FIX[q]['req']): continue
        ys = [y for y in range(ND) if any(pl['b'].get(a, [0]*ND)[y] > 0 for a in FIX[q]['req'])]
        if ys and min(ys) > pl['fix'][q]: pl['fix'][q] = min(ys); cambio = True
    if cambio:
        m = medir11(pl)
        if not m['pruebas'] and m['cap_mes'] <= RR[k]['cap'] and m['van'] > RR[k]['van']:
            m['plan'] = pl; m['cap'] = RR[k]['cap']; m['esqueleto'] = RR[k].get('esqueleto'); m['s'] = RR[k].get('s'); m['seg'] = RR[k].get('seg'); RR[k + 'l'] = m
            print('limpieza', k, 'ext', round(RR[k]['cap_mes']), '->', round(m['cap_mes']), 'van', round(RR[k]['van']), '->', round(m['van']), 'aporte', round(m['aporte']))
# ---- envolvente
CAPS = [0, 10, 20, 30, 40, 50, 75, 100, 125, 150, 175, 200, 250, 300, 400]
cand = {k: v for k, v in RR.items() if k not in FL and k not in ('AGX', 'BASEag', 'BASEngag', 'BASEng', 'NG', 'BASEref', 'EMP90') + SINPISO and not v.get('pruebas')}
front = {}
for c in CAPS:
    ok = [(v['van'], k) for k, v in cand.items() if v['cap_mes'] <= c*1000]
    front[c] = max(ok)[1] if ok else None
print('frontera', front)
e160 = [(v['van'], k) for k, v in cand.items() if v['cap_mes'] <= 160000]; front[160] = max(e160)[1]
SEL = ['BASE', 'BASEng', 'BASEag', 'BASEngag', 'P5', 'K200', 'K300', 'INF', 'EMP90', 'NG', 'AGX', 'TIL0', 'PED', 'REF', 'CON', 'OPT'] + sorted({v for v in front.values() if v} - {'P5', 'K200', 'K300', 'INF', 'BASE'}, key=lambda k: RR[k]['cap_mes'])
reg = slice(15, 25); out = {}; f0 = lambda x: f'{round(x):,}'.replace(',', '.')
GRU = {'Granjas': ['POC', 'POB', 'CEC', 'CEE', 'CEB', 'GAC', 'GAB'], 'Venta directa y agroindustria': ['PV', 'CHA', 'MAN', 'FLE', 'QUE', 'PRE'], 'Lechería': VACAS, 'Bambú': GUA, 'Tilapia': ['TIL']}
GRU['Cultivos, café, cacao y colmenas'] = [a for a in AK if not any(a in v for v in GRU.values())]
CAT = {'Granjas, sitio, camino, mezclado de alimento y faena': (GRU['Granjas'], ['MOL2', 'BOD', 'MOL', 'FAE', 'SALA', 'SALm', 'SIT', 'CAM'], []), 'Puntos de venta, camión, chacinados y maní': (['PV', 'CHA', 'MAN', 'FLE'], ['FRIO', 'TOS'], []),
       'Lechería y quesería': (VACAS + ['QUE'], ['LAC'], []), 'Bambú y preservado': (GUA + ['PRE'], ['PRES'], []), 'Tilapia': (['TIL'], [], []), 'Café y cacao con riego y pozos': (['CAF', 'CAC'], ['BEN', 'VIV', 'RIE'], ['POZO2', 'POZO3']),
       'Cultivos, colmenas y albarrada': ([a for a in GRU['Cultivos, café, cacao y colmenas'] if a not in ('CAF', 'CAC')], ['EXT'], ['ALB'])}
for k in SEL:
    setesc(k); pl = RR[k]['plan']; r = medir11(pl); d = simular(pl, detalle=True); R = d['R']; L = d['L']
    r['ing'] = {p: v for p, v in {p: [round(float(np.mean(d['v1'][p][reg]))*PROD[p]['s1'][1]), round(float(np.mean(d['v2'][p][reg]))*(PROD[p]['s2'] or 0)), round(float(np.mean(d['auto'][p][reg]))*PROD[p]['pa'])] for p in PK}.items() if sum(v) > 300}
    def con(fun):
        setesc(k); fun(); return float(np.mean(simular(pl, detalle=True)['R']['aporte'][reg]))
    def niv(n, solo=None):
        Lp = v9.PRE[n]
        for p, v in dict(pollo=Lp['pollo']*v9.LBK, cerdo=Lp['cerdo']*0.85*v9.LBK, chac=Lp['chac']*v9.LBK, queso=Lp['queso'], tilapia=Lp['tilapia']*v9.LBK).items():
            if solo is None or p in solo: PROD[p]['s1'] = (PROD[p]['s1'][0], v)
    r['s_ref'] = con(lambda: niv('ref')); r['s_chac_ref'] = con(lambda: niv('ref', ['chac'])); r['s_pollo_ref'] = con(lambda: niv('ref', ['pollo']))
    r['s_cana3'] = con(lambda: PROD['canap'].__setitem__('s2', 3.0)); r['s_maiz_techo'] = con(lambda: G.__setitem__('p_maiz_c', 19.61/v10.QQ100)); r['s_jornal30'] = con(lambda: G.__setitem__('jornal', 30.0)); r['s_dieta'] = con(lambda: A['POC'].__setitem__('cost', A['POC']['cost'] + 0.043*434))
    setesc(k); r['s_pago'] = float(np.mean(simular(pl, detalle=True, sunk_frac=0.0)['R']['aporte'][reg])); r['s_m10'] = float(np.mean(simular(pl, detalle=True, pm=pmx(0.9))['R']['aporte'][reg]))
    r['s_m20'] = float(np.mean(simular(pl, detalle=True, pm=pmx(0.8))['R']['aporte'][reg])); r['s_ins10'] = float(np.mean(simular(pl, detalle=True, costo_m=1.1)['R']['aporte'][reg]))
    cat = {}
    for c, (acts, fx, wt) in CAT.items():
        v = np.zeros(ND)
        for a in acts: v += np.array(pl['b'].get(a, [0]*ND)) * A[a]['inv']
        for q in fx:
            if pl['fix'].get(q) is not None: v[pl['fix'][q]] += FIX[q]['c']
        for q in wt:
            if pl['wat'].get(q) is not None: v[pl['wat'][q]] += WAT[q]['c']
        cat[c] = [round(float(x)) for x in v]
    r['cat'] = cat; r['R'] = {q: [round(float(x)) for x in R[q]] for q in ('ventas', 'costos', 'mo_contratada', 'estructura', 'coord', 'inversion', 'reposicion', 'evitado', 'caja_unidad', 'aporte', 'economico', 'jornales', 'jor_contratados', 'agua_dem', 'agua_disp')}
    r['mensual'] = [round(float(x)) for x in caja_mensual(pl, meses=180)['unidad']]
    y = 16; r['mo_grupo'] = {g: [round(float(sum(L[a][y]*A[a]['jor']*A[a]['mes'][m] for a in acts if a in L)), 1) for m in range(12)] for g, acts in GRU.items()}; r['jm'] = [round(float(x), 1) for x in d['jm'][y]]; r['cap_h'] = float(cap_hundido())
    r['agua_grupo'] = {g: round(float(sum(L[a][y]*A[a].get('agua', 0) for a in acts if a in L))) for g, acts in GRU.items()}
    r['ruta'] = {a: [round(float(x), 2) for x in L[a][:10]] for a in ('PV', 'POC', 'CEC', 'CHA', 'FLE', 'PRE', 'QUE', 'TIL') if a in L}
    r['plan'] = pl; r['wc_ruta'] = [round(float(sum(pl['b'].get(a, [0]*ND)[yy]*w for a, w in v11.WCU.items()))) for yy in range(ND)]
    r['milp'] = RR[k].get('milp'); r['esqueleto'] = RR[k].get('esqueleto'); r['cap'] = RR[k].get('cap'); r['s'] = RR[k].get('s'); out[k] = r
    print(k.ljust(12), 'ap', f0(r['aporte']).rjust(8), f"{r['aporte']/4950:5.1f}%", 'caja', f0(r['caja']).rjust(8), 'econ', f0(r['econ']).rjust(8), 'ext', f0(r['cap_mes']).rjust(8), 'mes', r['mes_min'], 'exp', r['meses_exposicion'], 'wc', f0(r['wc_incluido']), 'inv1', f0(r['inv1']), 'inv10', f0(r['inv10']), 'jor', f0(r['jor']), 'jorc', f0(r['jorc']),
          'fte', round(r['fte'], 1), 'PV', round(r['pv'], 2), 'ing1', r['primer_ingreso'], 'mad', r['madura'], 'van', f0(r['van']), 'tirc', None if r['tir_caja'] is None else round(r['tir_caja']*100), 'rec', r['rec'], 'ac10', f0(r['acum10']), 'cj10', f0(r['caja_acum10']),
          '| ref', f0(r['s_ref']), 'chacref', f0(r['s_chac_ref']), 'polloref', f0(r['s_pollo_ref']), 'm10', f0(r['s_m10']), 'm20', f0(r['s_m20']), 'pago', f0(r['s_pago']), 'cana3', f0(r['s_cana3']), 'maizT', f0(r['s_maiz_techo']), 'j30', f0(r['s_jornal30']), 'dieta', f0(r['s_dieta']), 'ins10', f0(r['s_ins10']), 'pr', len(r['pruebas']))
out['_frontera'] = front; out['_corridas'] = {k: dict(milp=v.get('milp'), seg=v.get('seg'), arg=v.get('arg'), aporte=v.get('aporte'), ext=v.get('cap_mes'), esq=v.get('esqueleto')) for k, v in RR.items()}
json.dump(out, open(D + 'res_post11.json', 'w'), indent=1, ensure_ascii=False)
