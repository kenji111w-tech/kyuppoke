#!/bin/sh
cd /home/claude/s84
tail --pid=$1 -f /dev/null
r() { n=$1; shift; python3 auto81.py "$@" > b$n.txt 2>&1; echo "$n done $(date +%T)" >> qa.log; }
r 21b "21:roll:2:::5" --need=lawn --m=8 --plain
r 45b "45:roll:2:::::3-7,2-5" --min=2 --m=6
r 59b "59:roll:2:::4" --min=2 --m=6
r 82b "82:roll:2:::3" --bent --m=3
r 30b "30:roll:2:::::6-9,1-7" --min=2 --m=6 --plain
r 21c "21:roll:2:::5:1-7,7-10" --need=lawn --m=6
