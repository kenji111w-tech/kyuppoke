#!/bin/sh
cd /home/claude/s83
tail --pid=$1 -f /dev/null
r() { n=$1; shift; python3 auto81.py "$@" > b$n.txt 2>&1; echo "$n done $(date +%T)" >> qa.log; }
r 2004 "2004:roll:2:::3" --bent --m=4
r 2008 "2008:roll:1:::2" --bent --m=4
r 2009 "2009:roll:1:::3" --bent --m=4
