#!/bin/bash
while pgrep -f "adapt.py" > /dev/null; do sleep 20; done
for n in C21nc C21sb C21f05 C21ap; do
  HIGHS_THREADS=1 timeout 2000 python3 /home/claude/lab/run21.py "$(cat /home/claude/lab/r21/spec_$n.json)" /home/claude/lab/r21 > /home/claude/lab/r21/$n.log 2>&1
done
