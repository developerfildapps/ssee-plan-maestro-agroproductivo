#!/bin/bash
cd /home/claude/lab
for P in A_A24 B_B22a0 B_B22a1 C_C23p C_C7r_v2 C_nc2_v2; do
 for C in "" 1; do for K in 0 1 2; do
  CALR=$C RES=$K python3 a6/transf2.py /home/claude/lab/archivo/$P.json central 1 /home/claude/lab/a6/res.jsonl > /dev/null 2>&1
 done; done; done
echo FIN > a6/res.fin
