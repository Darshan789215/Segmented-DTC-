#!/bin/bash
# run_av.sh CELL [drc|lvs|rcx|all] -- Assura DRC / LVS / RCX on DTC_lib/CELL (layout vs schematic)
# Run files are written from the templates proven on INV; results in ~/cds_work/claude/assura/CELL_*
CELL=$1; WHAT=${2:-all}
A=~/cds_work/claude/assura; mkdir -p $A; cd $A
source ~/.bashrc >/dev/null 2>&1
G=/home/buet/cadence/gpdk090_v4.6
if [ $WHAT = drc -o $WHAT = all ]; then
cat > drc_$CELL.rsf <<EOF
avParameters(
  ?inputLayout ( "df2" "DTC_lib" )
  ?cellName "$CELL"
  ?viewName "layout"
  ?rulesFile "$G/assura/drc.rul"
  ?runName "${CELL}_drc"
  ?workingDirectory "$A/${CELL}_drc"
  ?flagNon45 t
  ?flagOffGrid .005
  ?userUnits "micron"
  ?overwrite t
  ?avrpt t
)
EOF
mkdir -p ${CELL}_drc
(cd ~/cds_work && assura $A/drc_$CELL.rsf) > drc_$CELL.log 2>&1
echo "DRC $CELL: $(grep -a -c . ${CELL}_drc/${CELL}_drc.err 2>/dev/null) lines in .err"
grep -a -E "^Rule No|Real Error Count" ${CELL}_drc/${CELL}_drc.err 2>/dev/null | paste - - | sed "s/ *Real Error Count : / => /; s/; Flat.*//" | head -30
fi
if [ $WHAT = lvs -o $WHAT = all -o $WHAT = rcx ]; then
cat > $CELL.vlr <<EOF
avSimName = "auLvs"
avLibName = "DTC_lib"
avCellName = "$CELL"
avViewName = "schematic"
avViewList = "auLvs schematic symbol"
avStopList = "auLvs"
avVldbFile = "$A/${CELL}_lvs/$CELL.sdb"
EOF
cat > lvs_$CELL.rsf <<EOF
avParameters(
  ?inputLayout ( "df2" "DTC_lib" )
  ?cellName "$CELL"
  ?viewName "layout"
  ?rulesFile "$G/assura/extract.rul"
  ?runName "$CELL"
  ?workingDirectory "$A/${CELL}_lvs"
  ?overwrite t
  ?avrpt t
  ?technology "gpdk090"
  ?techLib "$G/assura_tech.lib"
)
load( "$G/assura/compare.rul" )
load( "$G/assura/LVSinclude.rsf" )
avCompareRules(
  schematic(
   netlist( dfII "$A/$CELL.vlr" )
  )
)
avLVS()
EOF
mkdir -p ${CELL}_lvs
(cd ~/cds_work && assura $A/lvs_$CELL.rsf) > lvs_$CELL.log 2>&1
echo "LVS $CELL:"; grep -a -i -E "schematic and layout match|do not match|mismatch|error" lvs_$CELL.log | head -10
fi
if [ $WHAT = rcx -o $WHAT = all ]; then
sed "s/\"INV\"/\"$CELL\"/g; s#/INV_lvs#/${CELL}_lvs#g" $A/rcx_INV.rsf > rcx_$CELL.rsf
(cd ~/cds_work && assura $A/rcx_$CELL.rsf -cdslib /home/buet/cds_work/cds.lib) > rcx_$CELL.log 2>&1
echo "RCX $CELL:"; grep -a -i -E "error|completed|av_extracted" rcx_$CELL.log | tail -5
fi
