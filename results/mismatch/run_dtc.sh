#!/bin/bash
# run_dtc.sh -- complete DTC with mismatch (one chip, firstrun=1), 38 cycles
cd ~/cds_work/claude/mm
source ~/.bashrc >/dev/null 2>&1
sed "s/@RUN@/1/" mm_dtc.scs > run_dtc1.scs
rm -rf psf_dtc
spectre run_dtc1.scs +escchars -format psfbin -raw psf_dtc =log log_dtc.txt >/dev/null 2>&1
echo DTC_SIM_DONE >> log_dtc.txt
