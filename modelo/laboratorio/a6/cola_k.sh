#!/bin/bash
cd /home/claude/lab
F='"cal_real":true,"cap":[0],"margen_agua":1.1,"res":1,"nd":19'
run(){ python3 a6/busca.py $2 "$3" $4 /home/claude/lab/a6/k_$1 $5 > a6/logk_$1.txt 2>&1; }
run CfromB /home/claude/lab/a6/B25f.json "{$F,\"p_canap\":7}" 300000 12 &
run B0res /home/claude/lab/a6/b_B22a0_cr.json "{$F,\"p_canap\":7,\"ratio\":1}" 200000 10 &
wait
run CfromA /home/claude/lab/a6/A25.json "{$F,\"p_canap\":7}" 300000 12 &
run BfromC /home/claude/lab/a6/C25f.json "{$F,\"p_canap\":7,\"ratio\":1}" 200000 14 &
wait
echo FIN > a6/cola_k.fin
