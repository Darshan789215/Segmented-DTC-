#!/bin/bash
# retune.sh WCC_nm LCC_nm WF_nm LF_nm -- set sizes in schematic + layout, DRC/LVS/RCX, measure post-layout
cd ~/cds_work; source ~/.bashrc >/dev/null 2>&1
W=$1; L=$2; F=$3; G=$4
WCC=${W}n LCC=${L}n WF=${F}n LF=${G}n timeout 200 virtuoso -nograph -replay claude/layout/upd_sizes.il -log claude/layout/upd.log >/dev/null 2>&1
grep -a "^.o UPD" claude/layout/upd.log
WCC_UM=$(echo "$W/1000" | bc -l) LCC_UM=$(echo "$L/1000" | bc -l) WF_UM=$(echo "$F/1000" | bc -l) LF_UM=$(echo "$G/1000" | bc -l) \
  LAY_CELLS="DEL CUNIT FUNIT" timeout 240 virtuoso -nograph -replay claude/layout/lay_cells.il -log claude/layout/lay.log >/dev/null 2>&1
grep -a "^.e" claude/layout/lay.log | head -3
cd claude/layout
for c in DEL CUNIT FUNIT; do ./run_av.sh $c drc | head -3; done
for c in CUNIT FUNIT; do ./run_av.sh $c rcx >/dev/null 2>&1; grep -a "layout DTC_lib" ~/cds_work/claude/assura/${c}_lvs/$c.csm | head -1; grep -a -c "extracted view creation completed" ~/cds_work/claude/assura/rcx_$c.log; done
cd ~/cds_work
timeout 300 ocean -nograph < claude/layout/sim_postQ.ocn > claude/layout/sim_postQ.log 2>&1
grep -a -E "^Q " claude/layout/sim_postQ.log
