# -*- coding: utf-8 -*-
"""Variantes constructivas de una propuesta final de la versión 19 con el mismo plan: todo convencional y todo de guadua (caña comprada
hasta la primera cosecha propia). Escribe <dir>/conv_<id>.json y <dir>/guad_<id>.json con la forma de una corrida (medir13).
Uso: python3 variantes19.py <final.json> <id> <dir>"""
import sys, json, os, copy
f_in, IID, OUT = sys.argv[1], sys.argv[2], sys.argv[3]; sys.argv = ['x']; os.chdir('/home/claude/v6'); sys.path.insert(0, '/home/claude/v6')
src = json.load(open(f_in)); TIPO = os.environ.get('VAR19', 'conv')
import v13
from v13 import *
import comercial17 as C17, com18
J0 = json.load(open('/home/claude/v13/avicola13.json')); J = J0['mod']; KC = 3*J0['pres']['canas']/J['ub_poc']
AVI = dict(guad=dict(J, canas_lote=KC), conv=dict(J, obra_m2=70.0, equipo_m2=30.0, jor_m2=1.5))
spec = copy.deepcopy(src['spec']); g = dict(spec.get('g', {})); g.pop('poc_mixto', None)
if TIPO == 'guad': spec['avi'] = 'guad'; g['cana_previa_comprada'] = True
else: spec['avi'] = 'conv'
spec['g'] = g
esc = dict(spec.get('esc', {})); esc['comercial'] = True
escenario13(spec.get('tec', 'cen'), spec.get('precio', 'loc'), avi=AVI[spec['avi']], **esc)
com18.P18.update(spec.get('p18', {})); C17.P.update(spec.get('c17', {})); C17.P['estructura'] = None
for k, v in g.items(): G[k] = v
r = medir13(src['plan'])
n = ('convencional' if TIPO == 'conv' else 'guad') + '_' + IID; spec['nombre'] = n
json.dump(dict(r, plan=src['plan'], nombre=n, spec=spec), open(os.path.join(OUT, n + '.json'), 'w'), default=float)
print(n, round(r['ext']), round(r['van']), round(r['aporte']))
