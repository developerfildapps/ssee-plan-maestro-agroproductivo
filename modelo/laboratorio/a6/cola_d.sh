#!/bin/bash
cd /home/claude/lab
run(){ python3 a6/busca.py $2 "$3" $4 /home/claude/lab/a6/b_$1 8 > a6/logb_$1.txt 2>&1; }
AR=/home/claude/lab/archivo; C=/home/claude/lab/cand23
run C7r_cr $AR/C_C7r_v2.json '{"tag":"cal_real","cal_real":true,"p_canap":7,"solo_sh":1}' 279000 &
run C23p_cr $AR/C_C23p.json '{"tag":"cal_real","cal_real":true,"p_canap":7,"solo_sh":1}' 280000 &
wait
run A24_prud $AR/A_A24.json '{"tag":"K3+PR1_cal_real","cal_real":true,"p_canap":7,"ramp":[0,0,0,0,0.25,0.5,0.75,1],"cap":[0]}' 98000 &
run B22a1_rob /home/claude/lab/a6/b_B22a1_cr.json '{"tag":"c5_inv120_cal_real","cal_real":true,"p_canap":5,"st":{"f_inv_p":1.2}}' 183000 &
wait
run A24sb_cr $C/A24_sb.json '{"tag":"sb_cal_real","cal_real":true,"p_canap":7}' 98000 &
run B22a1sb_cr $C/B22a1_sb.json '{"tag":"sb_cal_real","cal_real":true,"p_canap":7,"solo_sh":1}' 183000 &
wait
run C7rsb_cr $C/C7r_sb.json '{"tag":"sb_cal_real","cal_real":true,"p_canap":7,"solo_sh":1}' 279000 &
run A24_cr $C/A24.json '{"tag":"cal_real_PR1","cal_real":true,"p_canap":7,"cap":[0]}' 98000 &
wait
echo FIN > a6/cola_d.fin
