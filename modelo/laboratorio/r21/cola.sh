#!/bin/bash
# espera a que termine la política adaptativa y corre los vecindarios por bloques de C uno por uno
while pgrep -f "adapt.py" > /dev/null; do sleep 20; done
for n in C21nc C21sb C21ap C21tl C21f05 C21f10; do
  HIGHS_THREADS=1 timeout 2400 python3 /home/claude/lab/run21.py "$(cat /home/claude/lab/r21/spec_$n.json)" /home/claude/lab/r21 > /home/claude/lab/r21/$n.log 2>&1
done
