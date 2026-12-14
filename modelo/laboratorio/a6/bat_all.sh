#!/bin/bash
cd /home/claude/lab
for P in /home/claude/lab/archivo/A_A24.json /home/claude/lab/a6/B25.json /home/claude/lab/a6/C25.json /home/claude/lab/a6/b_B22a0_cr.json /home/claude/lab/archivo/C_C7r_v2.json /home/claude/lab/archivo/C_C23p.json /home/claude/lab/archivo/C_nc2_v2.json; do
 ./a6/bateria.sh $P /home/claude/lab/a6/bat.jsonl
done
echo FIN > a6/bat.fin
