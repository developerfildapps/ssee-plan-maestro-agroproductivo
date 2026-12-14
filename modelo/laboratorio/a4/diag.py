# Diagnóstico de infactibilidad: plan fijado en el optimizador, holguras elásticas por fila.
import sys, json, copy, os
os.chdir('/home/claude/v6'); sys.path.insert(0, '/home/claude/v6'); sys.path.insert(0, '/home/claude/lab'); sys.path.insert(0, '/home/claude/v19')
import numpy as np
from v13 import *
import comercial17 as C17, com18, motor as MO
spec = json.load(open(sys.argv[1])); plan = json.load(open(sys.argv[2]))['plan']; modo = sys.argv[3]; out = sys.argv[4]
for k, v in json.loads(sys.argv[5] if len(sys.argv) > 5 else '{}').items(): spec[k] = v
MO.preparar(spec, spec.get('estres'))
capa = com18.Capa(S6.COM17['M'], S6.COM17['pc'], S6.COM17.get('fy27', 5/12))
lb = dict(TIL=2.0); mod = dict(spec.get('mod', {})); obj_m = mod.pop('obj', None)
K = spec['tope'] * spec.get('margen', 0.95)
m = modelo13(K, tlim=600, obj=spec.get('obj', 'van'), lb_final=lb, anio_lb=spec.get('anio_lb'), **mod)
if obj_m: m['obj'] = obj_m
m['com_hook'] = capa; m['diag'] = True
fj = dict(fix=plan['fix'], wat=plan['wat'])
if modo == 'todo': fj['b'] = {(a, y): v for a, vv in plan['b'].items() if a in AK for y, v in enumerate(vv)}
m['fijar'] = fj
r = optimizar(m)['diag']
json.dump(r, open(out, 'w'), indent=0, default=float)
print('estado', r['estado'], 'violación total', round(r.get('total', 0), 3), 'filas', len(r['filas']))
for f in r['filas'][:25]: print(round(f['holgura'], 3), f['lo'], f['hi'], f['nvars'], f['terminos'][:6])
