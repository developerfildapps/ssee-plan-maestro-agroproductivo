import json, numpy as np, v7
from v7 import *
out = json.load(open('res_v7.json')); res = {}
CAT = {'Granjas de cerdos, pollos y gallinas, balanceado y sala de despiece': (['CEC', 'POC', 'GAC', 'CER', 'POL', 'GAL'], ['MOL2', 'BOD', 'MOL', 'FAE', 'SALA']),
       'Puntos de venta, camioneta con frío, chacinados y maní': (['PV', 'CHA', 'MAN'], ['FRIO', 'TOS']),
       'Lechería y quesería': (['VAB', 'VAK', 'VAS', 'VAF', 'QUE'], ['LAC']),
       'Bambú y planta de preservado': (['GUR', 'GUL', 'GUB', 'GUF', 'PRE'], ['PRES']),
       'Estanques de tilapia': (['TIL'], []),
       'Cultivos, colmenas, riego, pozos y teca': ([a for a in AK if a not in ('CEC', 'POC', 'GAC', 'CER', 'POL', 'GAL', 'PV', 'CHA', 'MAN', 'VAB', 'VAK', 'VAS', 'VAF', 'QUE', 'GUR', 'GUL', 'GUB', 'GUF', 'PRE', 'TIL')], ['BEN', 'EXT', 'VIV', 'RIE'])}
ET = [(0, 1), (1, 2), (2, 5), (5, 10)]
for esc in ('prudente_sin', 'central_sin', 'favorable_sin', 'prudente_bosque', 'central_bosque', 'favorable_bosque'):
    e, bq = esc.split('_'); escenario(e, bq == 'bosque'); o = out[esc]; pl = o['plan']; d = simular(pl, detalle=True); R = d['R']
    inv = R['inversion'] + R['reposicion']; ac = np.cumsum(R['aporte'])
    cat = {}
    for c, (acts, fx) in CAT.items():
        v = np.zeros(ND)
        for a in acts: v += np.array(pl['b'][a]) * A[a]['inv']
        for k in fx:
            if pl['fix'].get(k) is not None: v[pl['fix'][k]] += FIX[k]['c']
        if c.startswith('Cultivos'):
            for k in WK:
                if pl['wat'].get(k) is not None: v[pl['wat'][k]] += WAT[k]['c']
        cat[c] = v
    tot_cat = sum(cat.values())
    r = dict(etapas=[float(inv[a:b].sum()) for a, b in ET], total10=float(inv[:10].sum()), pico=float(-ac.min()), anio_pico=int(2027 + ac.argmin()), recupero=int(2027 + next(i for i in range(NY) if ac[i] > 0 and i > ac.argmin())),
             aporte_et=[float(R['aporte'][a:b].sum()) for a, b in ET], regimen=o['regimen'], cat={c: [float(v[a:b].sum()) for a, b in ET] + [float(v.sum())] for c, v in cat.items()}, otros=float(inv[:10].sum() - tot_cat.sum()),
             acum=[round(float(x)) for x in ac[:10]])
    res[esc] = r
    print(esc, 'etapas', [round(x/1000) for x in r['etapas']], 'total10', round(r['total10']), 'pico', round(r['pico']), r['anio_pico'], 'recupero', r['recupero'], 'reg', round(r['regimen']))
    print('   aporte por etapa', [round(x/1000) for x in r['aporte_et']], 'acum', [round(x/1000) for x in r['acum']])
    for c, v in r['cat'].items(): print('   ', c[:40], [round(x/1000) for x in v])
    print('    otros (teca, reposiciones)', round(r['otros']))
json.dump(res, open('res_inv7.json', 'w'), indent=1)
