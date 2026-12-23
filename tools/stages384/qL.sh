#!/bin/sh
# qL.sh 列 名前 auto81の引数... : 列（B・D・E…）で auto81 を回す
cd /home/claude/s84
L=$1; n=$2; shift; shift
(nohup flock q.lock$L sh -c "python3 auto81.py $* > b$n.txt 2>&1; echo b$n done \$(date +%T) >> qa.log" > /dev/null 2>&1 &)
sleep 0.3
