#!/bin/bash
cd /home/claude/lab
while [ ! -f a6/cola_bc.fin ]; do sleep 20; done
run(){ python3 a6/busca.py $2 "$3" $4 /home/claude/lab/a6/b_$1 8 > a6/logb_$1.txt 2>&1; }
C=/home/claude/lab/cand23
run A24sb_cr $C/A24_sb.json '{"tag":"sb_cal_real","cal_real":true,"p_canap":7}' 98000 &
run B22a1sb_cr $C/B22a1_sb.json '{"tag":"sb_cal_real","cal_real":true,"p_canap":7}' 183000 &
wait
run C7rsb_cr $C/C7r_sb.json '{"tag":"sb_cal_real","cal_real":true,"p_canap":7}' 280000 &
run A24_cr $C/A24.json '{"tag":"cal_real_PR1","cal_real":true,"p_canap":7,"cap":[0]}' 98000 &
wait
echo FIN > a6/cola_c.fin
