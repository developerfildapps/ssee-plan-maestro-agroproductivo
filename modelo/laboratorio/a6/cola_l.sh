#!/bin/bash
cd /home/claude/lab
F='"cal_real":true,"cap":[0],"margen_agua":1.1,"res":1,"nd":19,"desde":1,"ratio":1'
run(){ python3 a6/busca.py /home/claude/lab/a6/C26.json "$2" 300000 /home/claude/lab/a6/l_$1 8 > a6/logl_$1.txt 2>&1; }
run p95 "{$F,\"p_canap\":7,\"st\":{\"f_precio\":0.95}}" &
run c110 "{$F,\"p_canap\":7,\"st\":{\"f_costo\":1.10}}" &
wait
run inv120 "{$F,\"p_canap\":7,\"st\":{\"f_inv_p\":1.2}}" &
run agua80 "{$F,\"p_canap\":7,\"agua_f\":0.8}" &
wait
echo FIN > a6/cola_l.fin
