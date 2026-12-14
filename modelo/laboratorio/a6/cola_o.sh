#!/bin/bash
cd /home/claude/lab
F='"cal_real":true,"cap":[0],"margen_agua":1.1,"res":1,"nd":19,"ratio":1'
run(){ python3 a6/busca.py $2 "$3" $4 /home/claude/lab/a6/o_$1 8 > a6/logo_$1.txt 2>&1; }
C=/home/claude/lab/a6/C27.json; B=/home/claude/lab/a6/B26.json
run Cp95 $C "{$F,\"desde\":1,\"p_canap\":7,\"st\":{\"f_precio\":0.95}}" 300000 &
run Cc110 $C "{$F,\"desde\":1,\"p_canap\":7,\"st\":{\"f_costo\":1.10}}" 300000 &
wait
run Cinv120 $C "{$F,\"desde\":1,\"p_canap\":7,\"st\":{\"f_inv_p\":1.2}}" 300000 &
run Cp5 $C "{$F,\"desde\":4,\"p_canap\":5}" 300000 &
wait
run CK3 $C "{$F,\"desde\":4,\"p_canap\":7,\"ramp\":[0,0,0,0,0.25,0.5,0.75,1]}" 300000 &
run Bp5 $B "{$F,\"desde\":4,\"p_canap\":5}" 200000 &
wait
run BK3 $B "{$F,\"desde\":4,\"p_canap\":7,\"ramp\":[0,0,0,0,0.25,0.5,0.75,1]}" 200000 &
run Cagua $C "{$F,\"desde\":1,\"p_canap\":7,\"agua_f\":0.8}" 300000 &
wait
echo FIN > a6/cola_o.fin
