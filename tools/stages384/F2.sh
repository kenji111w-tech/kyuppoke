#!/bin/sh
# F2.sh 列 面 地図 置き方 a p [TOP] : finals に足して fin81 を その列で回す（置き方は r をぜんぶ）
cd /home/claude/s84
L=$1; n=$2; nm=$(python3 -c "import json,sys;print(json.load(open('cur.json'))['$2']['name'])")
echo "F[$n] = ($3, '$4', \"$nm\", ($5, $6))" >> finals81_data.py
(nohup flock q.lock$L sh -c "TOP=${7:-6} DA=3 python3 fin81.py $n > f$n.txt 2>&1; echo f$n done \$(date +%T) >> qa.log" > /dev/null 2>&1 &)
