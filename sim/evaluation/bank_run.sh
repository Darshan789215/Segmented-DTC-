#!/bin/bash
cd ~/cds_work/claude/eval; source ~/.bashrc >/dev/null 2>&1
for c in 0_0 8_0 15_63; do
  rm -rf psf_b$c; spectre bank_$c.scs +escchars -format psfbin -raw psf_b$c =log bank_$c.log >/dev/null 2>&1
  cat > m_$c.ocn <<EOT
openResults("/home/buet/cds_work/claude/eval/psf_b$c")
selectResult('tran)
procedure( one(x) if( drIsWaveform(x) drGetElem(drGetWaveformYVec(x) 0) x))
printf("BANK $c %.3f\n" (one(cross(v("out") 0.5 1 "rising")) - one(cross(v("in") 0.5 1 "rising")))*1e12)
exit()
EOT
  ocean -nograph < m_$c.ocn 2>&1 | grep -a "^BANK\|BANK $c" >> bank_tight.txt
done
echo BANK_DONE >> bank_tight.txt
