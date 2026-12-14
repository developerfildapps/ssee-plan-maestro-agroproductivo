#!/bin/bash
# uso: corre_guad.sh plan salida
P=$1; O=$2
python3 - "$P" "$O" <<'PY'
import sys, json, subprocess
sys.path.insert(0,'/home/claude/lab/a6'); from esc_guad import E
for t, e in E.items():
    for p in (7, 5):
        e2 = dict(e, tag=t, p_canap=p)
        subprocess.run(['python3', '/home/claude/lab/a6/guad.py', sys.argv[1], json.dumps(e2), sys.argv[2]], capture_output=True)
PY
