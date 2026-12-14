#!/bin/bash
cd /home/claude/lab
while [ ! -f a6/cola_o.fin ]; do sleep 15; done
F='"cal_real":true,"cap":[0],"margen_agua":1.1,"res":1,"nd":19,"ratio":1,"orden":[7,7,7,10,13,16,19,22,25]'
python3 a6/busca.py /home/claude/lab/a6/B26.json "{$F,\"p_canap\":7}" 200000 /home/claude/lab/a6/p_Bprog 8 > a6/logp_Bprog.txt 2>&1 &
python3 a6/busca.py /home/claude/lab/a6/C27.json "{$F,\"p_canap\":7}" 300000 /home/claude/lab/a6/p_Cprog 8 > a6/logp_Cprog.txt 2>&1 &
wait
python3 a6/busca.py /home/claude/lab/a6/A25.json "{$F,\"p_canap\":7}" 100000 /home/claude/lab/a6/p_Aprog 6 > a6/logp_Aprog.txt 2>&1
echo FIN > a6/cola_p.fin
