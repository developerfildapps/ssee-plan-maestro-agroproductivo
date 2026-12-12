#!/bin/bash
# uso: pipeline19.sh [sin_estres]   Métricas, exportaciones, fichas, variantes constructivas y estrés de las tres propuestas de /home/claude/v19b/r.
set -e
B=${SSEE_BASE:-/home/claude/v19b}; mkdir -p $B/r $B/web $B/met $B/est
cd /home/claude/v6
AVIC='{"avi": {"m2_lote": 1.7846, "obra_m2": 70.0, "equipo_m2": 30.0, "jor_m2": 1.5, "agua_lote_mes": 0.185, "sit": 12000.0, "bod": 6200.0, "ub_poc": 1815.5}}'
for n in A200 B300 C400; do
  python3 /home/claude/v19/metricas19.py $B/r/$n.json $B/met/$n.json > /dev/null &
  SSEE_RUNS=$B/r SSEE_WEB=$B/web python3 exporta_impl.py $n conv > /dev/null &
  wait
  python3 analisis13.py $B/r/$n.json $B/web/fichas_$n.json "$AVIC" > /dev/null
done
for i in A B C; do
  case $i in A) n=A200;; B) n=B300;; C) n=C400;; esac
  VAR19=conv python3 /home/claude/v19/variantes19.py $B/r/$n.json $i $B/r &
  VAR19=guad python3 /home/claude/v19/variantes19.py $B/r/$n.json $i $B/r &
  wait
done
echo exportaciones listas
if [ "$1" != "sin_estres" ]; then
  for i in A B C; do
    case $i in A) n=A200;; B) n=B300;; C) n=C400;; esac
    python3 /home/claude/v19/estres19.py $B/r/$n.json $B/est/$i 2
  done
fi
echo pipeline listo
