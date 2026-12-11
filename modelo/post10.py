# -*- coding: utf-8 -*-
import json, numpy as np, v10
from v10 import *
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter as CL
R_ = {}
for f in ('res_a', 'res_b', 'res_c', 'res_d'):
    try: R_.update(json.load(open(f'/home/claude/v10/{f}.json')))
    except Exception: pass
ESC = dict(F25=('cen', 'loc', {}), F75=('cen', 'loc', {}), F100=('cen', 'loc', {}), F200=('cen', 'loc', {}), F300=('cen', 'loc', {}), Finf=('cen', 'loc', {}), EMP90=('cen', 'loc', {}), S50=('cen', 'loc', {}), S13=('cen', 'loc', {}),
           Rinf=('cen', 'ref', {}), ENPIE=('cen', 'ref', dict(enpie=1.25)), AGUAEX=('cen', 'loc', {}), CONinf=('con', 'loc', {}))
GR = ['CEC', 'POC', 'GAC', 'CER', 'POL', 'GAL']; VT = ['PV', 'CHA', 'MAN']; LE = VACAS + ['QUE']; BA = GUA + ['PRE']
CAT = {'Granjas, sitio, camino, planta de balanceado y sala de despiece': (GR, ['MOL2', 'BOD', 'MOL', 'FAE', 'SALA', 'SIT', 'CAM'], []),
       'Puntos de venta, camión con frío, chacinados y maní': (VT, ['FRIO', 'TOS'], []), 'Lechería y quesería': (LE, ['LAC'], []), 'Bambú y planta de preservado': (BA, ['PRES'], []),
       'Estanques de tilapia': (['TIL'], [], []), 'Café y cacao con riego y pozos': (['CAF', 'CAC'], ['BEN', 'VIV', 'RIE'], ['POZO2', 'POZO3']),
       'Cultivos, colmenas y albarrada': ([a for a in AK if a not in GR + VT + LE + BA + ['TIL', 'CAF', 'CAC']], ['EXT'], ['ALB'])}
f0 = lambda x: f'{round(x):,}'.replace(',', '.')
out = {}
def setesc(k):
    t, p, kw = ESC[k]; escenario10(t, p, **kw)
    if k == 'AGUAEX':
        for q in WAT: WAT[q]['m3mes'] = 0.0
for k in ESC:
    if k not in R_ or R_[k].get('noviable'): continue
    setesc(k); pl = R_[k]['plan']; r = medir(pl); d = simular(pl, detalle=True); R = d['R']; L = d['L']; reg = slice(15, 25)
    # sobreventa por balances negativos de insumos intermedios en años de arranque
    sob = 0.0
    for y in range(NY):
        if d['prod']['leche'][y] < 0: sob += -d['prod']['leche'][y] / 8 * 2.2046 * PROD['queso']['s1'][1]
        if d['prod']['cana'][y] < 0: sob += -d['prod']['cana'][y] * (PROD['canap']['s2'] or 0)
    ing = {p: [round(float(np.mean(d['v1'][p][reg]))*PROD[p]['s1'][1]), round(float(np.mean(d['v2'][p][reg]))*(PROD[p]['s2'] or 0)), round(float(np.mean(d['auto'][p][reg]))*PROD[p]['pa'])] for p in PK}
    r.update(sobreventa=sob, ing={p: v for p, v in ing.items() if sum(v) > 300}, vacas=round(sum(L[a][-1] for a in VACAS)*10), gua=round(sum(L[a][-1] for a in GUA), 1),
             pollos=round(L['POC'][-1]*100), cerdos=round(L['CEC'][-1]*10), pv_ruta=[round(float(x), 2) for x in L['PV'][:10]],
             estr=dict(ref=None))
    # sensibilidades de precio sobre el plan fijo
    def con(fun):
        setesc(k); fun(); return float(np.mean(simular(pl, detalle=True)['R']['aporte'][reg]))
    def niv(n):
        Lp = v9.PRE[n]
        for p, v in dict(pollo=Lp['pollo']*v9.LBK, cerdo=Lp['cerdo']*0.85*v9.LBK, chac=Lp['chac']*v9.LBK, queso=Lp['queso'], tilapia=Lp['tilapia']*v9.LBK).items(): PROD[p]['s1'] = (PROD[p]['s1'][0], v)
    r['s_ref'] = con(lambda: niv('ref')); r['s_loc'] = con(lambda: niv('loc'))
    r['s_cana3'] = con(lambda: PROD['canap'].__setitem__('s2', 3.0)); r['s_maiz_techo'] = con(lambda: G.__setitem__('p_maiz_c', 19.61/v10.QQ100)); r['s_maiz_local'] = con(lambda: G.__setitem__('p_maiz_c', 16/v10.QQ100))
    r['s_jornal30'] = con(lambda: G.__setitem__('jornal', 30.0))
    setesc(k); r['s_pago'] = float(np.mean(simular(pl, detalle=True, sunk_frac=0.0)['R']['aporte'][reg])); r['s_m10'] = float(np.mean(simular(pl, detalle=True, pm=pmx(0.9))['R']['aporte'][reg]))
    r['s_m20'] = float(np.mean(simular(pl, detalle=True, pm=pmx(0.8))['R']['aporte'][reg])); r['s_ins10'] = float(np.mean(simular(pl, detalle=True, costo_m=1.1)['R']['aporte'][reg]))
    cat = {}
    for c, (acts, fx, wt) in CAT.items():
        v = np.zeros(ND)
        for a in acts: v += np.array(pl['b'][a]) * A[a]['inv']
        for q in fx:
            if pl['fix'].get(q) is not None: v[pl['fix'][q]] += FIX[q]['c']
        for q in wt:
            if pl['wat'].get(q) is not None: v[pl['wat'][q]] += WAT[q]['c']
        cat[c] = [round(float(x)) for x in v]
    r['cat'] = cat; r['R'] = {q: [round(float(x)) for x in R[q]] for q in ('ventas', 'costos', 'mo_contratada', 'estructura', 'coord', 'inversion', 'reposicion', 'evitado', 'caja_unidad', 'aporte', 'jornales', 'jor_contratados', 'jor_hundidos')}
    r['mensual'] = [round(float(x)) for x in caja_mensual(pl, meses=60)['unidad']]
    out[k] = r
    print(k, 'aporte', f0(r['aporte']), f"{r['aporte']/4950:.1f}%", 'caja', f0(r['caja']), f"{r['caja']/4950:.1f}%", 'econ', f0(r['econ']), 'cap_mes', f0(r['cap_mes']), 'wc', f0(r['wc']), 'inv1', f0(r['inv1']), 'inv10', f0(r['inv10']), 'jor', f0(r['jor']), 'jorc', f0(r['jorc']),
          'fte', round(r['fte'], 1), 'perm', round(r['fte_perm'], 1), 'PV', r['pv'], 'pollos', r['pollos'], 'cerdos', r['cerdos'], 'vacas', r['vacas'], 'gua', r['gua'], 'madura', r['madura'], 'rec', r['rec'], 'TIRcaja', None if r['tir_caja'] is None else round(r['tir_caja']*100),
          '| ref', f0(r['s_ref']), 'm10', f0(r['s_m10']), 'm20', f0(r['s_m20']), 'pago', f0(r['s_pago']), 'cana3', f0(r['s_cana3']), 'maizT', f0(r['s_maiz_techo']), 'maizL', f0(r['s_maiz_local']), 'ins10', f0(r['s_ins10']), 'sobrev', f0(sob), 'pruebas', len(r['pruebas']))
json.dump(out, open('/home/claude/v10/res_post10.json', 'w'), indent=1, ensure_ascii=False)
for k in ('F25', 'F100', 'Finf'):
    if k in out: print(k, 'ing', out[k]['ing'], '\n   L', {a: round(v, 2) for a, v in out[k]['L'].items()}, '\n   fix', out[k]['fix'], out[k]['wat'], 'pv_ruta', out[k]['pv_ruta'], 'inv_ruta', out[k]['inv_ruta'], 'caja_ruta', out[k]['caja_ruta'][:10], 'agua', round(out[k]['agua_dem']), round(out[k]['agua_disp']), 'maiz', round(out[k]['maizc']/1000))
