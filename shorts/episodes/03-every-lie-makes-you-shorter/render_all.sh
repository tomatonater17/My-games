#!/bin/bash
cd /home/claude/ep3
echo "22 24 19 2 15 14 11 10 0 1 12 6 8 5 18 23 4 13 21 3 7 16 9 20 17" | tr ' ' '\n' | xargs -P 2 -I{} sh -c 'python3.11 shots.py {} > logs/S{}.log 2>&1; echo "shot {} exit $?" >> logs/done.txt'
