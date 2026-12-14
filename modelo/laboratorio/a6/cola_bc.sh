#!/bin/bash
cd /home/claude/lab
while [ ! -f a6/cola_a.fin ]; do sleep 20; done
run(){ python3 a6/busca.py $2 "$3" $4 /home/claude/lab/a6/b_$1 8 > a6/logb_$1.txt 2>&1; }
AR=/home/claude/lab/archivo
run B22a1_cr $AR/B_B22a1.json '{"tag":"cal_real","cal_real":true,"p_canap":7}' 182000 &
run B22a0_cr $AR/B_B22a0.json '{"tag":"cal_real","cal_real":true,"p_canap":7}' 200000 &
wait
run C23p_cr $AR/C_C23p.json '{"tag":"cal_real","cal_real":true,"p_canap":7}' 280000 &
run C7r_cr $AR/C_C7r_v2.json '{"tag":"cal_real","cal_real":true,"p_canap":7}' 280000 &
wait
run B22a1_rob $AR/B_B22a1.json '{"tag":"c5_inv120_cal_real","cal_real":true,"p_canap":5,"st":{"f_inv_p":1.2}}' 200000 &
run A24_prud $AR/A_A24.json '{"tag":"K3+PR1_cal_real","cal_real":true,"p_canap":7,"ramp":[0,0,0,0,0.25,0.5,0.75,1],"cap":[0]}' 100000 &
wait
run C7r_p95 $AR/C_C7r_v2.json '{"tag":"precio95_cal_real","cal_real":true,"p_canap":7,"st":{"f_precio":0.95}}' 300000 &
run C7r_c110 $AR/C_C7r_v2.json '{"tag":"costos110_cal_real","cal_real":true,"p_canap":7,"st":{"f_costo":1.10}}' 300000 &
wait
echo FIN > a6/cola_bc.fin
