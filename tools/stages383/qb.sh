#!/bin/sh
cd /home/claude/s83
python3 fin81.py 29 > f29.txt 2>&1
for n in 49 55 98 19 12; do python3 pert.py $n 2 > p$n.txt 2>&1; echo "p$n done $(date +%T)" >> qa.log; done
