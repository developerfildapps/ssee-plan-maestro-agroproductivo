#!/bin/bash
cd /home/claude/lab
while [ ! -f a6/cola_f.fin ]; do sleep 15; done
python3 a6/busca.py /home/claude/lab/archivo/C_nc2_v2.json '{"cal_real":true,"margen_agua":1.1,"p_canap":7,"solo_sh":1}' 300000 /home/claude/lab/a6/f_NC 8 > a6/logf_NC.txt 2>&1 &
python3 a6/busca.py /home/claude/lab/a6/b_A24sb_cr.json '{"cal_real":true,"margen_agua":1.1,"p_canap":7}' 98000 /home/claude/lab/a6/f_ASB 8 > a6/logf_ASB.txt 2>&1 &
wait
echo FIN > a6/cola_g.fin
