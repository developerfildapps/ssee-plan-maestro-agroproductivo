# -*- coding: utf-8 -*-
"""Ejecuta una lista de corridas, cada una en un proceso nuevo (estado limpio), con dos procesos a la vez."""
import sys, os, json, subprocess
from concurrent.futures import ThreadPoolExecutor
lista, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
specs = [json.loads(l) for l in open(lista) if l.strip()]
def uno(sp):
    if os.path.exists(os.path.join(out, sp['nombre'] + '.json')): return
    p = subprocess.run([sys.executable, 'v13.py', json.dumps(sp), out], capture_output=True, text=True, timeout=sp.get('tl', 60)*4 + 240)
    lin = [l for l in (p.stdout + p.stderr).splitlines() if l.startswith(sp['nombre'])]
    open(os.path.join(out, 'log.txt'), 'a').write((lin[-1] if lin else sp['nombre'] + ' ERROR ' + (p.stderr[-300:].replace('\n', ' | '))) + '\n')
with ThreadPoolExecutor(2) as ex: list(ex.map(uno, specs))
