import sys; sys.path.insert(0, '/home/claude/lab')
from motor import *
r = json.load(open(sys.argv[1])); spec = r['spec']; preparar(spec); pl = r['plan']
d = simular(pl, detalle=True); R = d['R']; cm = caja_mensual(pl, meses=300); un = np.array(cm['unidad']); ac = np.cumsum(un)
mm = int(np.argmin(ac)); print('mínimo de caja acumulada', round(float(ac[mm])), 'en el mes', mm, '(año', 2027 + mm // 12, ')')
print('caja anual acumulada', [round(float(ac[min(11 + 12*k, 299)])/1000) for k in range(10)])
print('inversión por año', [round(x/1000, 1) for x in R['inversion'][:9]])
print('aporte por año', [round(x/1000, 1) for x in R['aporte'][:9]])
inv = {}
for a, v in pl['b'].items():
    if a in A:
        for y in range(4): inv.setdefault(y, []).append((a, round(v[y] * A[a]['inv'])))
for y in range(4): print(2027 + y, sorted([x for x in inv[y] if x[1] > 500], key=lambda x: -x[1])[:8], 'fijas', [(k, FIX[k]['c']) for k, yy in pl['fix'].items() if yy == y])
