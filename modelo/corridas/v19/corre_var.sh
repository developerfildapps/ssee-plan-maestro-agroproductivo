#!/bin/bash
cd /home/claude/v19
for f in var/*.json; do n=$(basename $f .json); [ -f mv/$n.json ] || python3 metricas19.py /home/claude/v19/$f /home/claude/v19/mv/$n.json 2>&1 | tail -n 1 | cut -c1-200 >> mv/log.txt; done
