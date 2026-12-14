#!/bin/bash
cd /home/claude/lab
while [ ! -f a6/cola_l.fin ]; do sleep 15; done
F='"cal_real":true,"cap":[0],"margen_agua":1.1,"res":1,"nd":19,"desde":4,"ratio":1'
python3 a6/busca.py /home/claude/lab/a6/C26.json "{$F,\"p_canap\":5}" 300000 /home/claude/lab/a6/n_C26p5 8 > a6/logn_C26p5.txt 2>&1 &
python3 a6/busca.py /home/claude/lab/a6/C26.json "{$F,\"p_canap\":7,\"ramp\":[0,0,0,0,0.25,0.5,0.75,1]}" 300000 /home/claude/lab/a6/n_C26K3 8 > a6/logn_C26K3.txt 2>&1 &
wait
echo FIN > a6/cola_n.fin
