#!/bin/bash
# run_wr.sh "<cells>" [scale] -- restore those cells from the backup, rewire them, screenshot them
cd ~/cds_work
source ~/.bashrc >/dev/null 2>&1
CELLS="$1"; SCALE="${2:-2.0}"
for c in $CELLS; do rm -rf DTC_lib/$c; tar xzf claude/backup/DTC_lib_before_wires.tgz DTC_lib/$c; done
WR_CELLS="$CELLS" WR_SCALE="$SCALE" timeout 1500 virtuoso -nograph -replay claude/wires/rewire.il -log claude/wires/wr.log >/dev/null 2>&1
grep -a "^.o WR " claude/wires/wr.log
rm -f claude/wires/shots/*.png
WR_CELLS="$CELLS" WR_SHOTS=$HOME/cds_work/claude/wires/shots DISPLAY=:0 timeout 600 virtuoso -replay claude/wires/shot_sch.il -log claude/wires/shot.log >/dev/null 2>&1
grep -a "^.o SHOT" claude/wires/shot.log | grep -v "(t)"
