#!/bin/bash
while pgrep -f "C21x" > /dev/null; do sleep 20; done
HIGHS_THREADS=1 timeout 2600 python3 /home/claude/lab/run21.py "$(cat /home/claude/lab/r21/spec_A21c.json)" /home/claude/lab/r21 > /home/claude/lab/r21/A21c.log 2>&1
