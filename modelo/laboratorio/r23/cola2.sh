#!/bin/bash
while pgrep -f "r23/cola.sh" > /dev/null; do sleep 30; done
for n in C23a; do
  while [ $(pgrep -f "run21.py" | wc -l) -ge 4 ]; do sleep 20; done
  (HIGHS_THREADS=1 timeout 4000 python3 /home/claude/lab/run21.py "$(cat /home/claude/lab/r21/spec_$n.json)" /home/claude/lab/r23 > /home/claude/lab/r23/$n.log 2>&1 &)
  sleep 30
done
