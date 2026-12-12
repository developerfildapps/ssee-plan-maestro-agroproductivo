#!/bin/bash
# uso: lanza_fijo.sh <lista jsonl> <dir salida>   (fijo18, 2 en paralelo)
cd /home/claude/v6
python3 - "$1" "$2" <<'PY'
import sys, json, subprocess, os
from concurrent.futures import ThreadPoolExecutor
lista, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
specs = [json.loads(l) for l in open(lista) if l.strip()]
def uno(sp):
    if os.path.exists(os.path.join(out, sp['nombre'] + '.json')): return
    p = subprocess.run([sys.executable, 'fijo18.py', json.dumps(sp), out], capture_output=True, text=True, timeout=3000)
    lin = [l for l in (p.stdout + p.stderr).splitlines() if l.startswith(sp['nombre'])]
    open(os.path.join(out, 'log.txt'), 'a').write((lin[-1] if lin else sp['nombre'] + ' ERROR ' + p.stderr[-500:].replace('\n', ' | ')) + '\n')
with ThreadPoolExecutor(int(os.environ.get("PAR", "2"))) as ex: list(ex.map(uno, specs))
PY
