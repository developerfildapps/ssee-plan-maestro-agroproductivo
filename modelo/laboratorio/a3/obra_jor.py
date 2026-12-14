import sys, json; sys.path.insert(0, '/home/claude/lab')
from motor import *
spec, pl, r = cargar('/home/claude/lab/cand/C7r.json'); preparar(spec)
nd = len(pl['b']['GUR']); out = []
ps_ = G.get('poc_sec'); bsec = secciones_poc(pl['b']['POC']) if ps_ else None
for y in range(12):
    j = sum(pl['b'][a][y] * A[a].get('invj', 0.0) for a in pl['b'] if a in A and y < nd)
    if bsec is not None and y < nd: j += (bsec[y] - pl['b']['POC'][y]) * ps_['m2_lote'] * ps_['jor_m2']
    out.append(round(j))
print('jornales de inversión por año', out)
