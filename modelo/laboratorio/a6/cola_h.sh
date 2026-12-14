#!/bin/bash
cd /home/claude/lab
while [ ! -f a6/cola_f.fin ]; do sleep 15; done
F='"cal_real":true,"cap":[0],"margen_agua":1.1,"res":1'
python3 a6/busca.py /home/claude/lab/a6/f_B7.json "{$F,\"p_canap\":7,\"solo_sh\":1}" 200000 /home/claude/lab/a6/f_BR 8 > a6/logf_BR.txt 2>&1 &
python3 a6/busca.py /home/claude/lab/a6/f_A7.json "{$F,\"p_canap\":7}" 100000 /home/claude/lab/a6/f_AR 8 > a6/logf_AR.txt 2>&1 &
wait
echo FIN > a6/cola_h.fin
