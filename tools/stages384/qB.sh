#!/bin/sh
# qB.sh 名前 auto81の引数... : 列Bで auto81 を回す
cd /home/claude/s84
n=$1; shift
(nohup flock q.lockB sh -c "python3 auto81.py $* > b$n.txt 2>&1; echo b$n done \$(date +%T) >> qa.log" > /dev/null 2>&1 &)
