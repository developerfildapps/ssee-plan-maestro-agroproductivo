#!/bin/bash
# uso: transf_esc.sh plan tope
P=$1; T=$2; n=$(basename $P .json)
for e in cana5 sin_comprador inversion120 precio95 costos110 cana5_inv120; do timeout 600 python3 /home/claude/lab/a5/transf.py $P $e $T /home/claude/lab/a5/transf_esc.jsonl > /dev/null 2>&1; done
