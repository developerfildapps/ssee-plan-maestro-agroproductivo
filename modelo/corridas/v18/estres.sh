#!/bin/bash
# uso: estres.sh <resultado.json> <prefijo salida>   (corre las pruebas de estrés de una propuesta, 2 en paralelo)
F=$1; PRE=$2
python3 - "$F" "$PRE" "${3:-2}" <<'PY'
import sys, json, subprocess
from concurrent.futures import ThreadPoolExecutor
F, PRE = sys.argv[1], sys.argv[2]
L = [('base', {}), ('p90', {'f_precio': 0.9}), ('p85', {'f_precio': 0.85}), ('p80', {'f_precio': 0.8}), ('p105', {'f_precio': 1.05}),
     ('costo115', {'f_costo': 1.15}), ('obra120', {'f_obra': 1.2}), ('rinde90', {'f_rinde': 0.9}), ('con', {'tec': 'con'}),
     ('part75', {'f_part': 0.75}), ('part50', {'f_part': 0.5}), ('rampa', {'rampa_lenta': True}), ('incob3', {'incobrable': 3.0}),
     ('cerdos2', {'demora_cerdos': 2}), ('agua80', {'f_agua': 0.8}), ('orden70', {'f_orden': 0.7}), ('repro1', {'demora_repro': 1}),
     ('vegetal1', {'demora_vegetal': 1}), ('ref', {'precio': 'ref'})]
def uno(t):
    n, st = t
    out = f'{PRE}_{n}.json'
    import os
    if os.path.exists(out): return
    p = subprocess.run([sys.executable, '/home/claude/v18/metricas18.py', F, out, json.dumps(st)], capture_output=True, text=True, timeout=3000)
    lin = [l for l in p.stdout.splitlines() if l.strip()]
    print(n, lin[-1] if lin else 'ERROR ' + p.stderr[-300:], flush=True)
with ThreadPoolExecutor(int(sys.argv[3]) if len(sys.argv) > 3 else 2) as ex: list(ex.map(uno, L))
PY
