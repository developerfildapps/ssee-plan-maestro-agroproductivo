#!/bin/bash
for n in C21nc2 C21sb2 C21f05b; do
  HIGHS_THREADS=1 timeout 2600 python3 /home/claude/lab/run21.py "$(cat /home/claude/lab/r21/spec_$n.json)" /home/claude/lab/r21 > /home/claude/lab/r21/$n.log 2>&1
done
