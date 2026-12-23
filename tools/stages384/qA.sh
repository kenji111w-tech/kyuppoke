#!/bin/sh
# qA.sh 名前 コマンド... : 列Aで回す（出力は 名前.txt）
cd /home/claude/s84
n=$1; shift
(nohup flock q.lock sh -c "$* > $n.txt 2>&1; echo $n done \$(date +%T) >> qa.log" > /dev/null 2>&1 &)
