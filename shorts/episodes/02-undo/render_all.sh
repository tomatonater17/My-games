#!/bin/bash
cd /home/claude/ep2
echo "9 6 5 11 12 2 8 10 4 3 0 1 7" | tr ' ' '\n' | xargs -P 2 -I{} sh -c 'python3.11 shots.py {} > logs/S{}.log 2>&1; echo "shot {} exit $?" >> logs/done.txt'
