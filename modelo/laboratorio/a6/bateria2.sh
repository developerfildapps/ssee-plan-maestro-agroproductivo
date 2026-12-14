#!/bin/bash
# uso: bateria2.sh plan salida   (reglas comunes: calendario constructivo, propagación corregida, margen hídrico 10 %, reserva de un mes)
P=$1; O=$2
python3 - "$P" "$O" <<'PY'
import sys, json, subprocess
K3=[0,0,0,0,.25,.5,.75,1]
E = {'base7':{'p_canap':7}, 'base5':{'p_canap':5}, 'p6':{'p_canap':6}, 'K3_7':{'p_canap':7,'ramp':K3}, 'Y80_7':{'p_canap':7,'fy':0.8}, 'Y70_7':{'p_canap':7,'fy':0.7},
     'P7':{'p_canap':7,'orden':[7]}, 'P15':{'p_canap':7,'orden':[15]}, 'P20':{'p_canap':7,'orden':[20]}, 'prog':{'p_canap':7,'orden':[7,7,7,10,13,16,19,22,25]},
     'inv120':{'p_canap':7,'st':{'f_inv_p':1.2}}, 'p95':{'p_canap':7,'st':{'f_precio':0.95}}, 'c110':{'p_canap':7,'st':{'f_costo':1.10}},
     'sincomp':{'p_canap':7,'nobuyer':1}, 'agua80':{'p_canap':7,'agua_f':0.8}}
for t, e in E.items():
    e2 = dict(e, tag=t, cal_real=True, margen_agua=1.1, cap=[0], res=1)
    subprocess.run(['python3', '/home/claude/lab/a6/guad.py', sys.argv[1], json.dumps(e2), sys.argv[2]], capture_output=True)
PY
