#!/bin/bash
# gds_check.sh -- read DTC.gds back into a scratch library (own cds.lib) and run Assura DRC + LVS on it
G=/home/buet/cadence/gpdk090_v4.6
W=~/cds_work/claude/gdscheck
rm -rf $W && mkdir -p $W && cd $W
source ~/.bashrc >/dev/null 2>&1
echo "INCLUDE /home/buet/cds_work/cds.lib" > cds.lib
strmin -library DTC_gds -strmFile ~/cds_work/claude/gds/DTC.gds -attachTechFileOfLib gpdk090 \
  -layerMap $G/libs.oa22/gpdk090/gpdk090.layermap -logFile strmin.log > /dev/null 2>&1
grep -a "XSTRM-234\|Translation completed" strmin.log | head -2
cat > drc.rsf <<EOR
avParameters(
  ?inputLayout ( "df2" "DTC_gds" )
  ?cellName "DTC"
  ?viewName "layout"
  ?rulesFile "$G/assura/drc.rul"
  ?runName "DTC_gds_drc"
  ?workingDirectory "$W/drc"
  ?flagNon45 t
  ?flagOffGrid .005
  ?userUnits "micron"
  ?overwrite t
  ?avrpt t
)
EOR
mkdir -p drc lvs
assura drc.rsf > drc.log 2>&1
echo "DRC on streamed-in GDS: $(grep -a -c . drc/DTC_gds_drc.err 2>/dev/null) lines in .err"
cat > DTC.vlr <<EOR
avSimName = "auLvs"
avLibName = "DTC_lib"
avCellName = "DTC"
avViewName = "schematic"
avViewList = "auLvs schematic symbol"
avStopList = "auLvs"
avVldbFile = "$W/lvs/DTC.sdb"
EOR
cat > lvs.rsf <<EOR
avParameters(
  ?inputLayout ( "df2" "DTC_gds" )
  ?cellName "DTC"
  ?viewName "layout"
  ?rulesFile "$G/assura/extract.rul"
  ?runName "DTC"
  ?workingDirectory "$W/lvs"
  ?overwrite t
  ?avrpt t
  ?technology "gpdk090"
  ?techLib "$G/assura_tech.lib"
)
load( "$G/assura/compare.rul" )
load( "$G/assura/LVSinclude.rsf" )
avCompareRules( schematic( netlist( dfII "$W/DTC.vlr" ) ) )
avLVS()
EOR
assura lvs.rsf > lvs.log 2>&1
echo "LVS on streamed-in GDS:"; grep -a "DTC schematic\|layout DTC_gds" lvs/DTC.csm 2>/dev/null | tail -3
echo GDS_CHECK_DONE
