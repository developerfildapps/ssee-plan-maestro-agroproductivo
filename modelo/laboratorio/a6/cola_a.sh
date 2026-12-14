#!/bin/bash
cd /home/claude/lab
B=/home/claude/lab/cand23/A24.json
run(){ python3 a6/busca.py $B "$2" 100000 /home/claude/lab/a6/bA_$1 8 > a6/log_$1.txt 2>&1; }
run K1_5 '{"tag":"K1","ramp":[0,0,0,0,0,0.5,1],"p_canap":5,"nd":19}' &
run Y70_7 '{"tag":"Y70","fy":0.7,"p_canap":7,"nd":19}' &
wait
run K2_7 '{"tag":"K2","ramp":[0,0,0,0,0,0,0.5,1],"p_canap":7,"nd":19}' &
run K3_5 '{"tag":"K3","ramp":[0,0,0,0,0.25,0.5,0.75,1],"p_canap":5,"nd":19}' &
wait
run K1PR1_5 '{"tag":"K1+PR1","ramp":[0,0,0,0,0,0.5,1],"cap":[0],"p_canap":5,"nd":19}' &
run Y70_5 '{"tag":"Y70","fy":0.7,"p_canap":5,"nd":19}' &
wait
run K1Y70_7 '{"tag":"K1+Y70","ramp":[0,0,0,0,0,0.5,1],"fy":0.7,"p_canap":7,"nd":19}' &
run K0_5n '{"tag":"K0","p_canap":5,"nd":19}' &
wait
echo FIN > a6/cola_a.fin
