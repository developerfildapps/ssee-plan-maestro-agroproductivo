#!/bin/bash
P=/home/claude/lab/cand23/A24.json; O=/home/claude/lab/a5/adapt_a.jsonl
for e in central cana5 vol6 demora_cana inversion120 costos110 precio95 cana5_inv120 sin_comprador; do
  x=$(timeout 600 python3 /home/claude/lab/a5/adapt_a.py $P $e 0 0 $O | tail -1 | python3 -c "import sys,ast; print(ast.literal_eval(sys.stdin.read())['ext'])")
  if [ "${x:-999999}" -gt 95000 ]; then
    for o in "0 1" "1 0" "1 1"; do timeout 600 python3 /home/claude/lab/a5/adapt_a.py $P $e $o $O > /dev/null; done
  fi
done
