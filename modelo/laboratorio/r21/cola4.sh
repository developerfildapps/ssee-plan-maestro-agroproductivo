#!/bin/bash
while pgrep -f "B21v" > /dev/null; do sleep 20; done
HIGHS_THREADS=1 timeout 2600 python3 /home/claude/lab/run21.py "$(cat /home/claude/lab/r21/spec_C21x.json)" /home/claude/lab/r21 > /home/claude/lab/r21/C21x.log 2>&1
