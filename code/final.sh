#!/usr/bin/env bash
# full evaluation: every pass count answers the same held-out questions
cd ~/work
~/dk.sh run.py prep --split final --plan final > prep_final.log 2>&1 || exit 1
v() { ~/dk.sh run.py verify --passes $1 > verify_p$1.log 2>&1; }
e() { ~/dk.sh run.py eval --split final --passes $1 > eval_final_p$1.log 2>&1; IOT_DIR=~/work python3 analyze.py --split final > analyze_final.log 2>&1; }
e 3; e 1; v 3; e 10; v 10; e 5; e 2; e 8; e 4; e 6; v 1; v 5; e 16
cp /proc/driver/nvidia/version driver.txt
echo ok > final.done
