import sys, time; sys.path.insert(0, '/home/claude/lab')
from motor import *
print(simular.__module__, caja_mensual.__module__)
spec, pl, r = cargar('/home/claude/v19b/r/B300.json'); preparar(spec)
for i in range(3):
    t=time.time(); d = simular(pl, detalle=(i==0)); print('sim', i, round(time.time()-t,2), round(d['R']['aporte'][17]) if 'R' in d else round(d['aporte'][17]) if 'aporte' in d else type(d))
pl2 = copy.deepcopy(pl); pl2['b']['POC'][5] += 0.5
t=time.time(); d = simular(pl2, detalle=True); print('sim mod', round(time.time()-t,2), round(d['R']['aporte'][17]))
t=time.time(); cm = caja_mensual(pl2, meses=300); print('caja', round(time.time()-t,2))
