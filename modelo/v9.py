# -*- coding: utf-8 -*-
"""Versión 9 (10/12/2026): reevaluación integral. Lee la base central params9 y reoptimiza el sistema para una columna técnica
(con, cen, opt) y un nivel de precio al público (est, ref, med, loc). Sobre la cadena v5.1 -> v8.2."""
import os, sys, json, numpy as np
import v8, v81, v82, params9
from v82 import *
PAR = {x['clave']: x for x in params9.P}; PRE = params9.PRECIOS
LBK = 1 / params9.LB                                         # libras por kg
LEG = dict(con='prudente', cen='central', opt='favorable')
GUA0 = {a: A[a]['out']['cana'] / 1200.0 for a in GUA}        # factor de sitio: ribera 1, ladera 0,7, bosque 0,8
def val(k, tec): return PAR[k][tec]
def escenario9(tec, precio, bosque=False):
    for mod in (v8, v81, v82): mod.P_NUC = val('p_nucleo', tec)
    escenario82(LEG[tec], bosque)
    fc = 1.10 if tec == 'con' else 1.0
    G['jornal'] = float(val('jornal', tec))
    # demanda: el cerdo de los chacinados sale del consumo total de cerdo
    qch = val('q_chac', tec)
    Q = dict(pollo=val('q_pollo', tec), chac=qch, cerdo=val('q_cerdo_total', tec) - val('cerdo_por_chac', tec)*qch, queso=val('q_queso', tec), tilapia=val('q_tilapia', tec))
    for p, q in Q.items(): PROD[p]['q'] = float(q)
    # precios al público
    L = PRE[precio]
    S1 = dict(pollo=L['pollo']*LBK, cerdo=L['cerdo']*0.85*LBK, chac=L['chac']*LBK, queso=L['queso'], tilapia=L['tilapia']*LBK)
    for p, v in S1.items(): PROD[p]['s1'] = (PROD[p]['s1'][0], v)
    PROD['canap']['s2'] = 3.00 if precio == 'est' else val('p_canap', tec)
    A['PV']['cost'] = val('pv_costo', tec)
    c = 1 + val('contingencia', tec)
    for k, key in (('MOL2', 'planta_balanceado'), ('SALA', 'sala_despiece'), ('LAC', 'planta_lactea'), ('PRES', 'planta_preservado')): FIX[k]['c'] = round(c * val(key, tec))
    # granjas
    A['POC']['out'] = dict(pollo=103 * (1 - val('pollo_mort', tec)) * val('pollo_kg', tec)); A['POC']['jor'] = val('jor_pollos', tec)
    A['CEC']['jor'] = val('jor_cerdos', tec)
    # tilapia
    y = val('til_rinde', tec); A['TIL']['out'] = dict(tilapia=y * val('til_comercial', tec)); A['TIL']['cost'] = fc*(y*val('til_fcr', tec)*1.02 + 17650*0.07 + 500)
    # lechería y quesería
    lt = val('leche', tec)
    for a, r_ in RET.items():
        for z in (a, r_): A[z]['out'] = dict(A[z]['out'], leche=18980*lt/8)
    A['QUE']['out'] = dict(leche=-10000, queso=10000/val('leche_por_kg_queso', tec)*LBK)
    # guadua
    f = val('gua_canas', tec) * val('gua_aprov', tec)
    for a in GUA: A[a]['out'] = dict(cana=GUA0[a]*f)

def tir(fl):
    f = lambda r_: sum(x/(1+r_)**t for t, x in enumerate(fl))
    lo, hi = -0.5, 5.0
    if f(lo)*f(hi) > 0: return None
    for _ in range(80):
        m = (lo+hi)/2
        if f(lo)*f(m) <= 0: hi = m
        else: lo = m
    return (lo+hi)/2

if __name__ == '__main__':
    fn = os.environ.get('RES', '/home/claude/v9/res_v9.json'); tl = int(os.environ.get('TL', '150'))
    for arg in sys.argv[1:]:
        tec, pre = arg.split('_'); escenario9(tec, pre)
        try:
            m = modelo81(PISO); m['tlim'] = tl
            pl = redondear(optimizar(m)); o = informe(pl); k = o['K']; o['tir'] = tir(o['R']['aporte']); o['arg'] = arg
            print(arg, 'reg', round(o['regimen']), 'cob', round(o['cob']*100, 1), 'VAN', round(k['van_aporte']), 'TIR', None if o['tir'] is None else round(o['tir']*100, 1), 'inv10', round(k['inv_10a']), 'pico', round(k['max_capital']), 'PV', o['pv'],
                  'jor', round(o['jor_reg']), 'jorc', round(o['jorc_reg']), 'ventas', round(o['ventas_reg']), 'maiz_t', round(o['maizc_reg']/1000), flush=True)
            print('   L2036', {a: o['L'][a][9] for a in AK if o['L'][a][9] > 0}, flush=True)
            print('   aporte', [round(x/1000) for x in o['R']['aporte'][:16]], 'fix', pl['fix'], 'wat', pl['wat'], flush=True)
            try: prev = json.load(open(fn))
            except Exception: prev = {}
            prev[arg] = o; json.dump(prev, open(fn, 'w'), indent=1)
        except Exception as ex:
            import traceback; traceback.print_exc(); print(arg, 'ERROR', repr(ex), flush=True)
