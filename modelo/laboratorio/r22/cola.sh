#!/bin/bash
while pgrep -f '"nombre": "B22' > /dev/null; do sleep 15; done
for n in A22m C22sb; do HIGHS_THREADS=1 timeout 3000 python3 /home/claude/lab/run21.py "$(cat /home/claude/lab/r21/spec_$n.json)" /home/claude/lab/r22 > /home/claude/lab/r22/$n.log 2>&1 & done
wait
