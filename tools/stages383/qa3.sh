#!/bin/sh
cd /home/claude/s83
tail --pid=$1 -f /dev/null
for n in 80 100 79; do python3 pert.py $n 1 > p$n.txt 2>&1; echo "p$n done $(date +%T)" >> qa.log; done
python3 auto81.py "22:roll:2:::3" --min=2 --m=6 > b22b.txt 2>&1; echo "22b done $(date +%T)" >> qa.log
python3 auto81.py "591:roll:2:::::1-9,1-4" --bent --m=3 > b591.txt 2>&1; echo "591 done $(date +%T)" >> qa.log
python3 auto81.py "451:roll:2:::::3-7,2-5" --min=2 --m=4 > b451.txt 2>&1; echo "451 done $(date +%T)" >> qa.log
python3 auto81.py "481:roll:2:::4" --need=dash --m=3 > b481.txt 2>&1; echo "481 done $(date +%T)" >> qa.log
for n in 82 22 45 48; do python3 pert.py $n 2 > p$n.txt 2>&1; echo "p$n done $(date +%T)" >> qa.log; done
python3 auto81.py "30:roll:2::::1-6,1-7+9-9,1-7" --min=2 --m=5 > b30c.txt 2>&1; echo "30c done $(date +%T)" >> qa.log
