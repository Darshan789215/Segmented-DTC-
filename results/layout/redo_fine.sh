#!/bin/bash
# redo_fine.sh WF_nm LF_nm -- new varactor size in FUNIT schematic + FUNIT/FBANK/DTC_CORE layouts, verify, extract
cd ~/cds_work; source ~/.bashrc >/dev/null 2>&1
F=$1; G=$2
WCC=245n LCC=500n WF=${F}n LF=${G}n timeout 200 virtuoso -nograph -replay claude/layout/upd_sizes.il -log claude/layout/upd.log >/dev/null 2>&1
grep -a "^.o UPD" claude/layout/upd.log
export WCC_UM=0.245 LCC_UM=0.500 WF_UM=$(echo "$F/1000" | bc -l) LF_UM=$(echo "$G/1000" | bc -l)
LAY_CELLS="FUNIT" timeout 200 virtuoso -nograph -replay claude/layout/lay_cells.il -log claude/layout/lay.log >/dev/null 2>&1
LAY_CELLS="FBANK DTC_CORE" timeout 300 virtuoso -nograph -replay claude/layout/lay_top.il -log claude/layout/lay_top.log >/dev/null 2>&1
grep -a "^.e" claude/layout/lay.log claude/layout/lay_top.log | head -3
cd claude/layout
for c in FUNIT FBANK DTC_CORE; do ./run_av.sh $c drc | head -2; ./run_av.sh $c lvs >/dev/null 2>&1; grep -a "$c layout" ~/cds_work/claude/assura/${c}_lvs/$c.csm | head -1; done
./run_av.sh DTC_CORE rcx >/dev/null 2>&1; grep -a -c "extracted view creation completed" ~/cds_work/claude/assura/rcx_DTC_CORE.log
echo REDO_DONE
