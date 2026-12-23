#!/bin/sh
# q.sh name cmd... : run serially using a lock
exec flock /home/claude/s84/q.lock "$@"
