#!/bin/sh
cd /home/claude/s84
r() { n=$1; shift; python3 auto81.py "$@" --m=3 > b$n.txt 2>&1; echo "$n done $(date +%T)" >> qa.log; }
r 59 "59:roll:2:::::1-9,1-4" --bent
r 28 "28:roll:2:::::3-5,2-4" --bent
r 45 "45:roll:2:::::4-6,3-4" --bent --min=2
r 21 "21:roll:2:::5" --need=lawn
r 79 "79:roll:2:::::6-8,1-3" --bent
r 22 "22:roll:2:::3" --bent
r 39 39 --bent
r 30 "30:roll:2:::::6-9,1-7" --bent
r 92 92 --need=turn
r 82 82 --bent
r 88 "88:roll:3" --bent
r 35 35 --need=dash
r 48 "48:roll:2:::4" --need=dash
r 36 "36:roll:2:::3" --bent
r 51 51 --need=turn
r 56 "56:roll:2:::::3-7,3-5"
r 42 "42:roll:2:::3" --bent
r 44 "44:roll:2:::3" --need=conv
r 52 52 --need=dash
r 86 86 --need=dash
r 73 73 --bent
