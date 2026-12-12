#!/bin/bash
# uso: lanza.sh <archivo de specs jsonl> <dir salida> [paralelo]   (cada corrida escribe su registro en <dir>/<nombre>.log mientras avanza)
cd /home/claude/v6
LISTA=$1; OUT=$2; PAR=${3:-2}; mkdir -p $OUT
python3 - "$LISTA" "$OUT" "$PAR" <<'PY'
import sys, json, subprocess, os
from concurrent.futures import ThreadPoolExecutor
lista, out, par = sys.argv[1], sys.argv[2], int(sys.argv[3])
specs = [json.loads(l) for l in open(lista) if l.strip()]
def uno(sp):
    if os.path.exists(os.path.join(out, sp['nombre'] + '.json')): return
    with open(os.path.join(out, sp['nombre'] + '.log'), 'w') as fh:
        subprocess.run([sys.executable, '-u', 'run19.py', json.dumps(sp), out], stdout=fh, stderr=subprocess.STDOUT, timeout=9000)
    lin = [l for l in open(os.path.join(out, sp['nombre'] + '.log')).read().splitlines() if l.startswith(sp['nombre'])]
    open(os.path.join(out, 'log.txt'), 'a').write(('\n'.join(lin[-8:]) if lin else sp['nombre'] + ' ERROR') + '\n')
with ThreadPoolExecutor(par) as ex: list(ex.map(uno, specs))
PY
