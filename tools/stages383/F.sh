#!/bin/sh
# F.sh 面 地図 置き方 a p [名前] : finals に足して fin81 を列に入れる
cd /home/claude/s83
n=$1; nm=$(python3 -c "import json,sys;print(json.load(open('cur.json'))['$1']['name'])"); [ -n "$6" ] && nm="$6"
echo "F[$n] = ($2, '$3', \"$nm\", ($4, $5))" >> finals81_data.py
(nohup flock q.lockB sh -c "DA=3 python3 fin81.py $n > f$n.txt 2>&1; echo f$n done \$(date +%T) >> qa.log" > /dev/null 2>&1 &)
