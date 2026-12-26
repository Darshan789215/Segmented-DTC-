# gen_mm_core.py -- builds mm_core.scs: delay banks (DTC_CORE) with transistor mismatch.
# Each 6 ns reference period enables a different set of coarse cells, so one run gives
# the delay of every coarse unit cell of one "chip" (one mismatch sample):
#   period 0      : no cell  (base delay)
#   period 1..15  : only cell p-1
#   period 16     : all 15 cells       (checks that cell delays add up)
#   period 17     : cells 0..6         (checks that cell delays add up)
# The mismatch sample is chosen by firstrun=@RUN@ (replaced per chip by the run script).
import re, sys
src = open(sys.argv[1]).read().splitlines()
out = []
for l in src:
    if l.startswith('VB5 '):
        break
    out.append(l)
txt = '\n'.join(out)
# section NN already includes the PDK's mismatch statistics (stat_mis), so nothing is added

# reference rising edges: periods 0..15 every 6 ns (width 3 ns, longest delay ~2.2 ns);
# periods 16 and 17 get 30 ns (width 13 ns) because 15 cells on delay the edge by ~11 ns
RISE = [1.0 + 6.0 * p for p in range(16)] + [97.0, 127.0]
WID = [3.0] * 16 + [13.0, 13.0]
STOP = 150.0
NP = 18
def cells_on(p):
    if p == 0: return set()
    if 1 <= p <= 15: return {p - 1}
    if p == 16: return set(range(15))
    return set(range(7))

top = []
for b in range(6):
    top.append('VB%d (f\<%d\> 0) vsource dc=0 type=dc' % (b, b))
for i in range(15):
    pts = ['0', '0']
    lvl = 0
    for p in range(NP):
        want = 1 if i in cells_on(p) else 0
        if want != lvl:
            t0 = RISE[p] - 0.6          # controls change while the line is empty
            pts += ['%.3fn' % t0, '%g' % lvl, '%.3fn' % (t0 + 0.05), '%g' % want]
            lvl = want
    top.append('VS%d (sel\<%d\> 0) vsource type=pwl wave=[ %s ]' % (i, i, ' '.join(pts)))
top.append('V0 (vdd 0) vsource dc=VDD type=dc')
rp = ['0', '0']
for r, w in zip(RISE, WID):
    rp += ['%.3fn' % r, '0', '%.3fn' % (r + 0.05), 'VDD', '%.3fn' % (r + w), 'VDD', '%.3fn' % (r + w + 0.05), '0']
top.append('VIN (in 0) vsource type=pwl wave=[ %s ]' % ' '.join(rp))
top.append('XD (f\\<5\\> f\\<4\\> f\\<3\\> f\\<2\\> f\\<1\\> f\\<0\\> in out sel\\<14\\> sel\\<13\\> \\\n'
           '        sel\\<12\\> sel\\<11\\> sel\\<10\\> sel\\<9\\> sel\\<8\\> sel\\<7\\> sel\\<6\\> \\\n'
           '        sel\\<5\\> sel\\<4\\> sel\\<3\\> sel\\<2\\> sel\\<1\\> sel\\<0\\> vdd 0) DTC_CORE')
top.append('CL (out 0) capacitor c=5f')
top.append('simulatorOptions options reltol=1e-3 vabstol=1e-6 iabstol=1e-12 temp=27 tnom=27 gmin=1e-12 maxnotes=5 maxwarns=5')
top.append('mc montecarlo numruns=1 firstrun=@RUN@ seed=20261127 variations=mismatch donominal=no savefamilyplots=yes {')
top.append('  tr tran stop=%gn errpreset=conservative' % STOP)
top.append('}')
top.append('save out in')
top.append('saveOptions options save=selected')
open(sys.argv[2], 'w', newline='\n').write(txt + '\n' + '\n'.join(top) + '\n')
print('wrote', sys.argv[2])
