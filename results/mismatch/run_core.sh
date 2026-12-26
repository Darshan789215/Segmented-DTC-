#!/bin/bash
# run_core.sh -- 30 mismatch chips of the delay banks; keeps only the extracted delays
cd ~/cds_work/claude/mm
source ~/.bashrc >/dev/null 2>&1
: > core_rows.txt
for k in $(seq 1 30); do
  sed "s/@RUN@/$k/" mm_core.scs > run_k.scs
  rm -rf psf_k
  spectre run_k.scs +escchars -format psfbin -raw psf_k =log log_k.txt >/dev/null 2>&1
  grep -a "completes" log_k.txt | sed "s/^/CHIP $k /" >> core_status.txt
  MMDIR=$PWD/psf_k MMRUN=$k ocean -nograph < ext_core.ocn 2>&1 | grep -a "^>  [0-9]" | sed "s/^>  /ROW $k /; s/t$//" >> core_rows.txt
  rm -rf psf_k
done
echo CORE_ALL_DONE >> core_rows.txt
