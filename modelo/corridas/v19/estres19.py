# -*- coding: utf-8 -*-
"""Escenarios de estrés de la versión 19 sobre una propuesta: plan fijo (metricas19) y, para los adversos, política adaptativa (adapta19
y después metricas19 con el mismo estrés). Uso: python3 estres19.py <resultado.json> <prefijo salida> [paralelo] [solo_fijo]"""
import sys, json, subprocess, os
from concurrent.futures import ThreadPoolExecutor
F, PRE = sys.argv[1], sys.argv[2]; PAR = int(sys.argv[3]) if len(sys.argv) > 3 else 2; SOLO_FIJO = len(sys.argv) > 4
REG = {'demora_cerdos': 1, 'demora_fix': {'SALA': 1, 'LAC': 1}, 'demora': {'CHP': 1, 'CHL': 1, 'CHC': 1, 'QUE': 1}}
L = [('base', {}, False), ('p95', {'f_precio': 0.95}, True), ('p90', {'f_precio': 0.9}, True), ('p85', {'f_precio': 0.85}, True), ('p105', {'f_precio': 1.05}, False),
     ('p110', {'f_precio': 1.10}, False), ('costo115', {'f_costo': 1.15}, True), ('obra120', {'f_obra': 1.2}, True), ('rinde90', {'f_rinde': 0.9}, True),
     ('orden70', {'f_orden': 0.7}, True), ('orden50', {'f_orden': 0.5}, True), ('rampa', {'rampa_lenta': True, 'demora_locales': 1}, True),
     ('part75', {'f_part': 0.75}, True), ('incob3', {'incobrable': 3.0}, False), ('regulatoria', REG, True), ('sincana', {'cana': False}, True),
     ('sin_guadua', {'sin_guadua': True}, True), ('agua80', {'f_agua': 0.8}, False), ('ref', {'precio': 'ref'}, False), ('combinado', {'f_precio': 0.9, 'f_costo': 1.15, 'f_obra': 1.2}, True)]
def uno(t):
    n, st, adap = t
    out = f'{PRE}_{n}.json'
    if not os.path.exists(out):
        p = subprocess.run([sys.executable, '/home/claude/v19/metricas19.py', F, out, json.dumps(st)], capture_output=True, text=True, timeout=3000)
        lin = [l for l in p.stdout.splitlines() if l.strip()]; print(n, 'fijo', lin[-1] if lin else 'ERROR ' + p.stderr[-300:], flush=True)
    if adap and not SOLO_FIJO and n != 'base':
        pa = f'{PRE}_{n}_adapt_plan.json'; ma = f'{PRE}_{n}_adapt.json'
        if not os.path.exists(pa):
            p = subprocess.run([sys.executable, '/home/claude/v19/adapta19.py', F, pa, json.dumps(st)], capture_output=True, text=True, timeout=6000)
            lin = [l for l in p.stdout.splitlines() if l.strip()]; print(n, 'adapta', lin[-1] if lin else 'ERROR ' + p.stderr[-300:], flush=True)
        if os.path.exists(pa) and not os.path.exists(ma):
            sta = {k: v for k, v in st.items() if not k.startswith('demora')}      # el plan adaptado ya trae las demoras del escenario
            p = subprocess.run([sys.executable, '/home/claude/v19/metricas19.py', pa, ma, json.dumps(sta)], capture_output=True, text=True, timeout=3000)
            lin = [l for l in p.stdout.splitlines() if l.strip()]; print(n, 'adaptado', lin[-1] if lin else 'ERROR ' + p.stderr[-300:], flush=True)
with ThreadPoolExecutor(PAR) as ex: list(ex.map(uno, L))
