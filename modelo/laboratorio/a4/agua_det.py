import sys, json; sys.path.insert(0, '/home/claude/lab')
from motor import *
for f in sys.argv[1:]:
    spec, pl, r = cargar(f); preparar(spec); d = simular(pl, detalle=True); R = d['R']; L = d['L']
    ds = disp_seca(pl, 8); dem = np.array(R['agua_dem'][:8]); dn = np.array(R['agua_disp'][:8])
    print(f.split('/')[-1], 'demanda', [round(x) for x in dem], 'disp normal', [round(x) for x in dn], 'disp seca', [round(x) for x in ds])
    y = 0; print('  usos 2027:', {a: round(float(L[a][y]) * A[a]['agua'], 1) for a in L if float(L[a][y]) * A[a].get('agua', 0) > 1})
    print('  obras', pl['wat'], {k: (WAT[k]['c'], WAT[k]['m3mes'], WAT[k].get('desde')) for k in WAT}, 'f_seco', G['f_seco_alb'], G['f_seco_pozo2'])
