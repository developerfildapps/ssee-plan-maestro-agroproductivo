#!/bin/bash
# uso: bateria.sh plan salida   (calendario constructivo real en todos los escenarios)
P=$1; O=$2
python3 - "$P" "$O" <<'PY'
import sys, json, subprocess, os
K1=[0,0,0,0,0,.5,1]; K3=[0,0,0,0,.25,.5,.75,1]
E = {'base7':{'p_canap':7}, 'base5':{'p_canap':5}, 'PR1_7':{'p_canap':7,'cap':[0]}, 'K1_7':{'p_canap':7,'ramp':K1}, 'K1_5':{'p_canap':5,'ramp':K1},
     'PR2_7':{'p_canap':7,'cap':[0,3,8]}, 'K3PR1_7':{'p_canap':7,'ramp':K3,'cap':[0]}, 'Y70_7':{'p_canap':7,'fy':0.7}, 'agua80_7':{'p_canap':7,'agua_f':0.8},
     'sincomp':{'p_canap':7,'nobuyer':1}, 'inv120_7':{'p_canap':7,'st':{'f_inv_p':1.2}}, 'p95_7':{'p_canap':7,'st':{'f_precio':0.95}}, 'c110_7':{'p_canap':7,'st':{'f_costo':1.10}}}
for t, e in E.items():
    e2 = dict(e, tag=t, cal_real=True, margen_agua=1.1, cap=e.get('cap', [0]), res=float(os.environ.get('RESB', '0')))
    subprocess.run(['python3', '/home/claude/lab/a6/guad.py', sys.argv[1], json.dumps(e2), sys.argv[2]], capture_output=True)
PY
