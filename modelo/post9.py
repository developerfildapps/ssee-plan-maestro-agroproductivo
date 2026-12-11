# -*- coding: utf-8 -*-
import json, sys, numpy as np, v9
from v9 import *
out = {}
for f in ('/home/claude/v9/res_v9_a.json', '/home/claude/v9/res_v9_b.json'):
    try: out.update(json.load(open(f)))
    except Exception: print('falta', f)
GR = ['CEC', 'POC', 'GAC', 'CER', 'POL', 'GAL']; VT = ['PV', 'CHA', 'MAN']; LE = VACAS + ['QUE']; BA = GUA + ['PRE']
CAT = {'Granjas, sitio, camino, planta de balanceado y sala de despiece': (GR, ['MOL2', 'BOD', 'MOL', 'FAE', 'SALA', 'SIT', 'CAM'], []),
       'Puntos de venta, camión con frío, chacinados y maní': (VT, ['FRIO', 'TOS'], []),
       'Lechería y quesería': (LE, ['LAC'], []),
       'Bambú y planta de preservado': (BA, ['PRES'], []),
       'Estanques de tilapia': (['TIL'], [], []),
       'Café y cacao con riego y pozos': (['CAF', 'CAC'], ['BEN', 'VIV', 'RIE'], ['POZO2', 'POZO3']),
       'Cultivos, colmenas y albarrada': ([a for a in AK if a not in GR + VT + LE + BA + ['TIL', 'CAF', 'CAC']], ['EXT'], ['ALB'])}
ET = [(0, 1), (1, 2), (2, 5), (5, 10)]; reg = slice(15, 25); res = {}
def ev(pl, **kw):
    d = simular(pl, detalle=True, **kw); return float(np.mean(d['R']['aporte'][reg]))
for k, o in out.items():
    tec, pre = k.split('_'); v9.escenario9(tec, pre); pl = o['plan']; d = simular(pl, detalle=True); R = d['R']; L = d['L']
    inv = R['inversion'] + R['reposicion']; ac = np.cumsum(R['aporte']); cat = {}
    for c, (acts, fx, wt) in CAT.items():
        v = np.zeros(ND)
        for a in acts: v += np.array(pl['b'][a]) * A[a]['inv']
        for q in fx:
            if pl['fix'].get(q) is not None: v[pl['fix'][q]] += FIX[q]['c']
        for q in wt:
            if pl['wat'].get(q) is not None: v[pl['wat'][q]] += WAT[q]['c']
        cat[c] = v
    v1 = {p: float(np.mean(d['v1'][p][reg])) for p in PK}; v2 = {p: float(np.mean(d['v2'][p][reg])) for p in PK}; au = {p: float(np.mean(d['auto'][p][reg])) for p in PK}
    ing = {p: (v1[p]*PROD[p]['s1'][1], v2[p]*(PROD[p]['s2'] or 0), au[p]*PROD[p]['pa']) for p in PK}
    tierra = {}
    for a in AK:
        cl, ha = A[a]['land']
        if cl and L[a][-1] > 0: tierra[cl] = tierra.get(cl, 0) + L[a][-1]*ha
    jm = np.array(d['jm']) if 'jm' in d else None
    Rm = lambda q: float(np.mean(R[q][reg]))
    r = dict(regimen=Rm('aporte'), cob=Rm('aporte')/495000, van=float(d['K']['van_aporte']), tir=v9.tir(list(R['aporte'])), pico=float(-ac.min()), anio_pico=int(2027 + ac.argmin()),
             recupero=int(2027 + next((i for i in range(NY) if ac[i] > 0 and i > ac.argmin()), NY-1)), total10=float(inv[:10].sum()), etapas=[float(inv[a:b].sum()) for a, b in ET],
             cat={c: [float(v[a:b].sum()) for a, b in ET] + [float(v.sum())] for c, v in cat.items()}, otros=float(inv[:10].sum() - sum(v.sum() for v in cat.values())),
             aporte=[round(float(x)) for x in R['aporte'][:16]], acum=[round(float(x)) for x in ac[:12]],
             vacas=round(float(sum(L[a][-1] for a in VACAS)*10)), vac_comp=float(sum(sum(pl['b'][a]) for a in RET)*10), pv=float(L['PV'][-1]), pv_ruta=[float(x) for x in L['PV'][:10]],
             pollos=round(float(L['POC'][-1]*103)), cerdos=round(float(L['CEC'][-1]*10)), gua_ha=round(float(sum(L[a][-1] for a in GUA)), 1), til_ha=float(L['TIL'][-1]), que=float(L['QUE'][-1]), pre=float(L['PRE'][-1]),
             caf=float(L['CAF'][-1]), cac=float(L['CAC'][-1]), mie=float(L['MIE'][-1]), cha=float(L['CHA'][-1]), man=float(L['MAN'][-1]),
             ventas=Rm('ventas'), evit=Rm('evitado'), costos=Rm('costos'), mo=Rm('mo_contratada'), coord=Rm('coord'), repo=Rm('reposicion'), jor=Rm('jornales'), jorc=Rm('jor_contratados'),
             maizc=Rm('maiz_comp'), maizp=Rm('maiz_prod'), agua_dem=Rm('agua_dem'), agua_disp=Rm('agua_disp'), tierra={c: round(v, 2) for c, v in tierra.items()},
             ing={p: [round(x) for x in t] for p, t in ing.items() if sum(t) > 300}, prod={p: round(float(np.mean(d['prod'][p][reg]))) for p in PK if np.mean(d['prod'][p][reg]) > 0},
             fix=pl['fix'], wat=pl['wat'], estres={q: v[0] for q, v in o['estres'].items()},
             jm_pico=None if jm is None else [round(float(x)) for x in jm.reshape(-1, 12)[15]] if jm.size >= 16*12 else None)
    res[k] = r
    print(k, 'reg', round(r['regimen']), f"{r['cob']*100:.1f}%", 'VAN', round(r['van']), 'TIR', None if r['tir'] is None else round(r['tir']*100, 1), 'pico', round(r['pico']), r['anio_pico'], 'rec', r['recupero'], 'inv10', round(r['total10']),
          '| PV', r['pv'], 'pollos', r['pollos'], 'cerdos', r['cerdos'], 'vacas', r['vacas'], 'gua', r['gua_ha'], 'til', r['til_ha'], 'que', r['que'], 'pre', r['pre'], 'cha', r['cha'], 'jorc', round(r['jorc']))
# ---- sensibilidades sobre el plan central (solo precios y costos: no alteran balances físicos)
if 'cen_med' in out:
    pl = out['cen_med']['plan']; S = {}
    def caso(nombre, f=None, **kw):
        v9.escenario9('cen', 'med')
        if f: f()
        S[nombre] = ev(pl, **kw)
    def precios(niv):
        L = v9.PRE[niv]
        for p, v in dict(pollo=L['pollo']*LBK, cerdo=L['cerdo']*0.85*LBK, chac=L['chac']*LBK, queso=L['queso'], tilapia=L['tilapia']*LBK).items(): PROD[p]['s1'] = (PROD[p]['s1'][0], v)
    def solo(p, lb): PROD[p]['s1'] = (PROD[p]['s1'][0], lb*LBK if p != 'queso' else lb)
    caso('Base')
    for niv in ('est', 'ref', 'loc'): caso('Precios al público: ' + v9.PRE[niv]['n'], lambda niv=niv: precios(niv))
    for x in (1.25, 1.70): caso(f'Pollo a USD {x:.2f} por libra', lambda x=x: solo('pollo', x))
    for x in (2.00, 5.00): caso(f'Chacinados a USD {x:.2f} por libra', lambda x=x: solo('chac', x))
    for x in (1.90*0.85, 2.25*0.85): caso(f'Cerdo a USD {x/0.85:.2f} por libra', lambda x=x: solo('cerdo', x))
    for x in (3.0, 3.5, 7.0): caso(f'Caña curada a USD {x:.2f}', lambda x=x: PROD['canap'].__setitem__('s2', x))
    for x in (20, 30): caso(f'Jornal a USD {x}', lambda x=x: G.__setitem__('jornal', float(x)))
    for x in (32000, 24200): caso(f'Costo del punto de venta USD {x}', lambda x=x: A['PV'].__setitem__('cost', x))
    for x in (0.9, 0.8, 0.7, 0.6): caso(f'Descuento de {round((1-x)*100)} % sobre el precio al público', None, pm=pmx(x))
    caso('Maíz 20 % más caro', None, pm=pmx(1.0, 1.2)); caso('Insumos 10 % más caros', None, costo_m=1.1); caso('Todo el trabajo pago', None, sunk_frac=0.0)
    def consumo():
        qch = 1000.0
        for p, q in dict(pollo=26000, chac=qch, cerdo=10000 - 1.2*qch, queso=8000, tilapia=1500).items(): PROD[p]['q'] = float(q)
    caso('Consumo de la columna conservadora', consumo)
    res['_sens'] = S
    for q, v in S.items(): print('  ', q, round(v), f'{v/4950:.1f}%')
    v9.escenario9('cen', 'med')
json.dump(res, open('/home/claude/v9/res_post9.json', 'w'), indent=1, ensure_ascii=False)
