#!/bin/bash
cd /home/claude/lab
F='"cal_real":true,"cap":[0],"margen_agua":1.1,"res":1,"nd":19'
run(){ python3 a6/busca.py $2 "$3" $4 /home/claude/lab/a6/i_$1 $5 > a6/logi_$1.txt 2>&1; }
A=/home/claude/lab/a6/A25.json; B=/home/claude/lab/a6/B25f.json; C=/home/claude/lab/a6/C25f.json; N=/home/claude/lab/a6/f_NC.json
run Cres $C "{$F,\"p_canap\":7}" 300000 10 &
run Ap5 $A "{$F,\"p_canap\":5}" 100000 8 &
wait
run Ay70 $A "{$F,\"p_canap\":7,\"fy\":0.7}" 100000 8 &
run Bp5 $B "{$F,\"p_canap\":5}" 200000 8 &
wait
run By70 $B "{$F,\"p_canap\":7,\"fy\":0.7}" 200000 8 &
run C15 /home/claude/lab/a6/i_Cres.json "{$F,\"p_canap\":7,\"orden\":[15]}" 300000 8 &
wait
run AP7 $A "{$F,\"p_canap\":7,\"orden\":[7]}" 100000 8 &
run BP7 $B "{$F,\"p_canap\":7,\"orden\":[7]}" 200000 8 &
wait
run CP7 /home/claude/lab/a6/i_Cres.json "{$F,\"p_canap\":7,\"orden\":[7]}" 300000 8 &
run NCA $N "{$F,\"p_canap\":7}" 100000 8 &
wait
run NCB $N "{$F,\"p_canap\":7}" 200000 8 &
run Cprog /home/claude/lab/a6/i_Cres.json "{$F,\"p_canap\":7,\"orden\":[7,7,7,10,13,16,19,22,25]}" 300000 8 &
wait
echo FIN > a6/cola_i.fin
