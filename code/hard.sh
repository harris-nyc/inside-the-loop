#!/usr/bin/env bash
cd ~/work
~/dl/bin/python hard.py > hard.log 2>&1 || exit 1
~/dk.sh run.py prep --split hard --plan hard > prep_hard.log 2>&1 || exit 1
for p in 1 3 5 10 2; do ~/dk.sh run.py eval --split hard --passes $p > eval_hard_p$p.log 2>&1; IOT_DIR=~/work python3 analyze.py --split hard > analyze_hard.log 2>&1; done
echo ok > hard.done
