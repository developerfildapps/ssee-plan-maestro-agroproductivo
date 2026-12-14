#!/bin/bash
for n in B23r AdAc5i C23p AdAvol6 AdAdem A23sb B23sb A23nc B23nc E20 E15; do
  while [ $(pgrep -f "run21.py" | wc -l) -ge 4 ]; do sleep 20; done
  (HIGHS_THREADS=1 timeout 4000 python3 /home/claude/lab/run21.py "$(cat /home/claude/lab/r21/spec_$n.json)" /home/claude/lab/r23 > /home/claude/lab/r23/$n.log 2>&1 &)
  sleep 30
done
