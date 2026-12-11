import json, sys, numpy as np, v83
from v83 import *
out = {}
for f in sys.argv[2:]: out.update(json.load(open(f)))
res = {}
GR = ['CEC', 'POC', 'GAC', 'CER', 'POL', 'GAL']; VT = ['PV', 'CHA', 'MAN']; LE = VACAS + ['QUE']; BA = GUA + ['PRE']
CAT = {'Granjas, sitio, planta de balanceado y sala de despiece': (GR, ['MOL2', 'BOD', 'MOL', 'FAE', 'SALA', 'SIT', 'CAM']),
       'Puntos de venta, camión con frío, chacinados y maní': (VT, ['FRIO', 'TOS']),
       'Lechería y quesería': (LE, ['LAC']),
       'Bambú y planta de preservado': (BA, ['PRES']),
       'Estanques de tilapia': (['TIL'], []),
       'Café y cacao con riego y pozos': (['CAF', 'CAC'], ['BEN', 'VIV', 'RIE']),
       'Cultivos, colmenas y albarrada': ([a for a in AK if a not in GR + VT + LE + BA + ['TIL', 'CAF', 'CAC']], ['EXT'])}
ET = [(0, 1), (1, 2), (2, 5), (5, 10)]
for esc in [k for k in ('prudente_sin', 'central_sin', 'favorable_sin', 'prudente_bosque', 'central_bosque', 'favorable_bosque') if k in out]:
    e, bq = esc.split('_'); v83.escenario83(e, bq == 'bosque'); o = out[esc]; pl = o['plan']; d = simular(pl, detalle=True); R = d['R']; L = d['L']
    inv = R['inversion'] + R['reposicion']; ac = np.cumsum(R['aporte'])
    cat = {}
    for c, (acts, fx) in CAT.items():
        v = np.zeros(ND)
        for a in acts: v += np.array(pl['b'][a]) * A[a]['inv']
        for k in fx:
            if pl['fix'].get(k) is not None: v[pl['fix'][k]] += FIX[k]['c']
        for k in WK:
            if pl['wat'].get(k) is not None and (c.startswith('Cultivos') == (k == 'ALB')) and (c.startswith('Cultivos') or c.startswith('Café')): v[pl['wat'][k]] += WAT[k]['c']
        cat[c] = v
    tot_cat = sum(cat.values()); reg = slice(15, 25)
    vac = sum(np.array(L[a]) for a in VACAS) * 10; comp = sum(sum(pl['b'][a]) for a in RET) * 10; ret = sum(sum(pl['b'][a]) for a in RET.values()) * 10
    # ingresos por producto en régimen
    v1 = {p: float(np.mean(d['v1'][p][reg])) for p in PK}; v2 = {p: float(np.mean(d['v2'][p][reg])) for p in PK}; au = {p: float(np.mean(d['auto'][p][reg])) for p in PK}
    ing = {p: (v1[p]*PROD[p]['s1'][1], v2[p]*(PROD[p]['s2'] or 0), au[p]*PROD[p]['pa']) for p in PK}
    r = dict(etapas=[float(inv[a:b].sum()) for a, b in ET], total10=float(inv[:10].sum()), pico=float(-ac.min()), anio_pico=int(2027 + ac.argmin()), recupero=int(2027 + next(i for i in range(NY) if ac[i] > 0 and i > ac.argmin())),
             aporte_et=[float(R['aporte'][a:b].sum()) for a, b in ET], regimen=o['regimen'], cob=o['regimen']/495000, cat={c: [float(v[a:b].sum()) for a, b in ET] + [float(v.sum())] for c, v in cat.items()}, otros=float(inv[:10].sum() - tot_cat.sum()),
             acum=[round(float(x)) for x in ac[:10]], aporte=[round(float(x)) for x in R['aporte'][:15]], vacas=[round(float(x)) for x in vac[:14]], vac_comp=comp, vac_ret=ret,
             L2036={a: L[a][9] for a in AK if L[a][9] > 0}, Lreg={a: float(np.mean(L[a][reg])) for a in AK if L[a][-1] > 0}, pv=o['pv'], ventas=o['ventas_reg'], evit=o['evit_reg'], jor=o['jor_reg'], jorc=o['jorc_reg'], maiz=o['maizc_reg'],
             ing={p: [round(x) for x in t] for p, t in ing.items() if sum(t) > 500}, estres={q: v[0] for q, v in o['estres'].items()}, van=o['K']['van_aporte'],
             prod={p: round(float(np.mean(d['prod'][p][reg]))) for p in PK if np.mean(d['prod'][p][reg]) > 0}, fix=pl['fix'], wat=pl['wat'],
             costos=float(np.mean(R['costos'][reg])), mo=float(np.mean(R['mo_contratada'][reg])), coord=float(np.mean(R['coord'][reg])), repo=float(np.mean(R['reposicion'][reg])), invr=float(np.mean(R['inversion'][reg])))
    res[esc] = r
    print(esc, 'reg', round(r['regimen']), round(r['cob']*100, 1), 'etapas', [round(x/1000) for x in r['etapas']], 'total10', round(r['total10']), 'pico', round(r['pico']), r['anio_pico'], 'recupero', r['recupero'])
    print('   aporte', [round(x/1000) for x in r['aporte']]); print('   vacas', r['vacas'], 'compradas', comp, 'retenidas', ret)
    print('   pv', r['pv'], 'ventas', round(r['ventas']), 'evitado', round(r['evit']), 'jor', round(r['jor']), 'contratados', round(r['jorc']), 'maiz t', round(r['maiz']/1000), 'costos', round(r['costos']), 'mo', round(r['mo']), 'coord', round(r['coord']), 'repo', round(r['repo']))
    print('   ingresos (directa, mayor, evitado)', r['ing']); print('   prod', r['prod'])
    for c, v in r['cat'].items(): print('   ', c[:44], [round(x/1000) for x in v])
    print('    otros', round(r['otros']), 'estres', {q: round(v) for q, v in r['estres'].items()})
json.dump(res, open(sys.argv[1], 'w'), indent=1)
