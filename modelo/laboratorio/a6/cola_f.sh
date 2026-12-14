#!/bin/bash
cd /home/claude/lab
while [ ! -f a6/cola_d.fin ]; do sleep 15; done
run(){ python3 a6/busca.py $2 "$3" $4 /home/claude/lab/a6/f_$1 8 > a6/logf_$1.txt 2>&1; }
F='"cal_real":true,"cap":[0],"margen_agua":1.1'
run A7 /home/claude/lab/a6/b_A24_cr.json "{$F,\"p_canap\":7}" 98000 &
run B7 /home/claude/lab/a6/B25.json "{$F,\"p_canap\":7,\"solo_sh\":1}" 183000 &
wait
run C7 /home/claude/lab/a6/C25.json "{$F,\"p_canap\":7,\"solo_sh\":1}" 300000 &
run A5 /home/claude/lab/a6/f_A7.json "{$F,\"p_canap\":5}" 98000 &
wait
run AK3 /home/claude/lab/a6/f_A7.json "{$F,\"p_canap\":7,\"ramp\":[0,0,0,0,0.25,0.5,0.75,1]}" 98000 &
run BK3 /home/claude/lab/a6/f_B7.json "{$F,\"p_canap\":7,\"ramp\":[0,0,0,0,0.25,0.5,0.75,1]}" 183000 &
wait
run B5 /home/claude/lab/a6/f_B7.json "{$F,\"p_canap\":5}" 183000 &
run CK3 /home/claude/lab/a6/f_C7.json "{$F,\"p_canap\":7,\"ramp\":[0,0,0,0,0.25,0.5,0.75,1],\"solo_sh\":1}" 300000 &
wait
echo FIN > a6/cola_f.fin
