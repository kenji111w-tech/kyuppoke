#!/bin/sh
cd /home/claude/s84
(nohup flock q.lockB sh -c "python3 pert.py $1 ${2:-2} > p$1.txt 2>&1; echo p$1 done \$(date +%T) >> qa.log" > /dev/null 2>&1 &)
