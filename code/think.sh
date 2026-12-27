#!/usr/bin/env bash
cd ~/work
while pgrep -f hard.sh >/dev/null; do sleep 1; done
for p in 3 1 5; do ~/dk.sh think.py --passes $p > think_p$p.log 2>&1; done
echo ok > think.done
