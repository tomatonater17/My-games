#!/bin/bash
# render shots longest-first, 2 workers
cd /home/claude/ep1v3
echo "12 10 11 6 2 1 7 9 3 5 0 4 8" | tr ' ' '\n' | xargs -P 2 -I{} sh -c 'python3.11 shots.py {} > logs/S{}.log 2>&1; echo "shot {} exit $?" >> logs/done.txt'
