#!/bin/bash
# uso: pipeline18.sh <dir de corridas principales>   Copia A200/B300/C400, métricas, exportaciones, fichas, corridas auxiliares y estrés.
set -e
SRC=$1; B=/home/claude/v18b; mkdir -p $B/r $B/web $B/met $B/est
[ -n "$SRC" ] && for n in A200 B300 C400; do cp $SRC/$n.json $B/r/$n.json; done
cd /home/claude/v6
AVIC='{"avi": {"m2_lote": 1.7846, "obra_m2": 70.0, "equipo_m2": 30.0, "jor_m2": 1.5, "agua_lote_mes": 0.185, "sit": 12000.0, "bod": 6200.0, "ub_poc": 1815.5}}'
for n in A200 B300 C400; do
  python3 /home/claude/v18/metricas18.py $B/r/$n.json $B/met/$n.json > /dev/null &
  SSEE_RUNS=$B/r SSEE_WEB=$B/web python3 exporta_impl.py $n conv &
  wait
  python3 analisis13.py $B/r/$n.json $B/web/fichas_$n.json "$AVIC" > /dev/null
done
echo exportaciones listas
