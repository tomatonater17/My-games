#!/bin/bash
cd /home/claude/ep4
echo "0 15 22 5 18 20 6 7 2 10 11 9 23 24 28 3 25 26 8 4 19 1 12 13 14 16 17 21 27" | tr ' ' '\n' | xargs -P 2 -I{} sh -c 'python3.11 shots.py {} > logs/S{}.log 2>&1; echo "shot {} exit $?" >> logs/done.txt'
