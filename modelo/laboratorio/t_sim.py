import sys, time; sys.path.insert(0, '/home/claude/lab')
from motor import *
spec, pl, r = cargar('/home/claude/v19b/r/B300.json')
t=time.time(); preparar(spec); print('prep', round(time.time()-t,1))
t=time.time(); d = simular(pl, detalle=True); print('sim', round(time.time()-t,1))
t=time.time(); d = simular(pl); print('sim sin detalle', round(time.time()-t,1))
t=time.time(); cm = caja_mensual(pl, meses=300); print('caja', round(time.time()-t,1))
