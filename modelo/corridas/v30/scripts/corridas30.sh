#!/bin/bash
# Versión 30: variantes constructivas y grilla de precios de las tres propuestas definitivas (plan fijo, escenario del laboratorio).
B=/home/claude/v30b
for i in A B C; do
  n=${i}30
  python3 /home/claude/v30/medir30.py $B/alt/var_conv_$i.json $B/r/convencional_$i.json convencional_$i &
  python3 /home/claude/v30/medir30.py $B/alt/var_guad_$i.json $B/r/guad_$i.json guad_$i; wait
  for p in 85 90 95 105; do
    f=$(python3 -c "print($p/100)")
    python3 /home/claude/v30/medir30.py $B/r/$n.json $B/r/S_p${p}_$i.json S_p${p}_$i "{\"st\": {\"f_precio\": $f}}" &
    [ $p = 90 ] && wait
  done; wait
done
echo corridas listas
