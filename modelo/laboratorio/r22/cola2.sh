#!/bin/bash
while kill -0 1236 2>/dev/null; do sleep 15; done
HIGHS_THREADS=1 timeout 3000 python3 /home/claude/lab/run21.py "$(cat /home/claude/lab/r21/spec_A22m.json)" /home/claude/lab/r22 > /home/claude/lab/r22/A22m.log 2>&1
