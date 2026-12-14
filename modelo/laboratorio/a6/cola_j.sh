#!/bin/bash
cd /home/claude/lab
while [ ! -f a6/cola_i.fin ] || [ ! -f a6/j_Cres.json ]; do sleep 20; done
F='"cal_real":true,"cap":[0],"margen_agua":1.1,"res":1,"nd":19,"ratio":1'
run(){ python3 a6/busca.py $2 "$3" $4 /home/claude/lab/a6/j_$1 $5 > a6/logj_$1.txt 2>&1; }
C=/home/claude/lab/a6/j_Cres.json
run BfromC /home/claude/lab/a6/C25f.json "{$F,\"p_canap\":7}" 200000 14 &
run B0res /home/claude/lab/a6/b_B22a0_cr.json "{$F,\"p_canap\":7}" 200000 10 &
wait
run C15 $C "{$F,\"p_canap\":7,\"orden\":[15]}" 300000 10 &
run Cprog $C "{$F,\"p_canap\":7,\"orden\":[7,7,7,10,13,16,19,22,25]}" 300000 10 &
wait
run CP7 $C "{$F,\"p_canap\":7,\"orden\":[7]}" 300000 12 &
run AfromC /home/claude/lab/a6/C25f.json "{$F,\"p_canap\":7}" 100000 16 &
wait
echo FIN > a6/cola_j.fin
