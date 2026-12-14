#!/bin/bash
cd /home/claude/lab
for P in $PLANES; do
python3 - "/home/claude/lab/a6/$P.json" <<'PY'
import sys, json, subprocess
E = {'base':{}, 'S1_3ha_2028':{'cap':[0,3]}, 'S2_3ha_hasta_2029':{'cap':[0,3,3]}, 'S3_1ha_hasta_2029':{'cap':[0,1,1]},
     'sin_comprador_plantado':{'sin_planta':1}, 'sin_comprador_por_etapas':{'nobuyer':1},
     'S2_sin_comprador_plantado':{'cap':[0,3,3],'sin_planta':1}}
for t, e in E.items():
    e2 = dict({'cap':[0]}, **e); e2.update(tag=t, cal_real=True, margen_agua=1.1, res=1, p_canap=7)
    subprocess.run(['python3', '/home/claude/lab/a6/guad.py', sys.argv[1], json.dumps(e2), '/home/claude/lab/a6/etapas.jsonl'], capture_output=True)
PY
done
