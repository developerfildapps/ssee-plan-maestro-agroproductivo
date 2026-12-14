#!/bin/bash
OUT=$1; shift
rm -f $OUT
for f in "$@"; do for e in central cana5 sin_comprador precio95 costos110 inversion120 cana5_inv120; do timeout 300 python3 /home/claude/lab/a4/escenarios1.py $OUT $f $e > /dev/null 2>&1; done; done
