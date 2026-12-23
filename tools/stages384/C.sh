#!/bin/sh
cd /home/claude/s84
n=$1; shift
(nohup flock q.lockB sh -c "python3 cand81.py $n $* > c$n.txt 2>&1; echo c$n done \$(date +%T) >> qa.log" > /dev/null 2>&1 &)
