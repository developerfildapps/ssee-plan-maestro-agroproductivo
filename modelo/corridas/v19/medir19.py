# -*- coding: utf-8 -*-
"""Mide un plan con su propia especificación (medir13) y escribe la corrida completa. Uso: python3 medir19.py <plan.json> <salida.json>"""
import sys, json, os, copy
f_in, f_out = sys.argv[1], sys.argv[2]; sys.argv = ['x']; os.chdir('/home/claude/v6'); sys.path.insert(0, '/home/claude/v6')
src = json.load(open(f_in))
import v13
from v13 import *
import comercial17 as C17, com18
J0 = json.load(open('/home/claude/v13/avicola13.json')); J = J0['mod']; KC = 3*J0['pres']['canas']/J['ub_poc']
AVI = dict(guad=dict(J, canas_lote=KC), conv=dict(J, obra_m2=70.0, equipo_m2=30.0, jor_m2=1.5))
spec = src['spec']; esc = dict(spec.get('esc', {})); esc['comercial'] = True
escenario13(spec.get('tec', 'cen'), spec.get('precio', 'loc'), avi=AVI[spec.get('avi', 'conv')], **esc)
com18.P18.update(spec.get('p18', {})); C17.P.update(spec.get('c17', {})); C17.P['estructura'] = None
for k, v in spec.get('g', {}).items(): G[k] = v
r = medir13(src['plan'])
json.dump(dict(src, **r, plan=src['plan']), open(f_out, 'w'), default=float)
print(os.path.basename(f_out), round(r['ext']), round(r['van']), round(r['van_econ']))
