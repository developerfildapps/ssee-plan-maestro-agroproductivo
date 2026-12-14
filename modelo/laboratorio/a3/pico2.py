import sys, json; sys.path.insert(0, '/home/claude/lab')
from motor import *
spec, pl, r = cargar(sys.argv[1]); preparar(spec)
cm = caja_mensual(pl, meses=300); ac = np.cumsum(np.array(cm['unidad'])); i = int(np.argmin(ac[:180]))
print('mínimo', round(float(ac[i])), 'mes', i, 'año', 2027 + i // 12)
print('acumulado a fin de año', [round(float(ac[12*y+11])) for y in range(10)])
d = simular(pl, detalle=True); R = d['R']
print('inversión por año', [round(float(x)) for x in R['inversion'][:10]])
print('aporte por año', [round(float(x)) for x in R['aporte'][:10]])
print('obras', {k: (2027 + v, round(FIX[k]['c'])) for k, v in pl['fix'].items() if v is not None and v <= 6}, {k: 2027 + v for k, v in pl['wat'].items() if v is not None and v <= 6})
