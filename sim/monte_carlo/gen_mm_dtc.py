# gen_mm_dtc.py -- builds mm_dtc.scs: the complete DTC (encoder + banks) with transistor mismatch,
# one fixed mismatch sample (one "chip"), 40 MHz reference, code pattern chosen to show DEM:
#   cycle 0        reset code 0
#   cycle 1        code 0                       -> base delay
#   cycles 2..16   code 64  (coarse 1), DEM on  -> pointer steps 1 per cycle, so each cycle
#                                                  uses ONE different unit cell: per-cell delay
#   cycles 17..20  code 448 (coarse 7), DEM off -> always cells 0..6: fixed (static) error
#   cycles 21..35  code 448 (coarse 7), DEM on  -> window of 7 cells rotates by 7 each cycle,
#                                                  visits all 15 start positions
#   cycle 36       code 960 (coarse 15)         -> all cells (endpoint)
#   cycle 37       code 0                       -> base again
# The code register is clocked by OUT's falling edge, so inputs present during cycle k are
# applied in cycle k+1. Inputs change 6 ns after each reference rising edge.
import sys
A = [0, 0] + [64] * 15 + [448] * 4 + [448] * 15 + [960, 0]
D = [1, 1] + [1] * 15 + [0] * 4 + [1] * 15 + [1, 1]
NC = len(A)
src = open(sys.argv[1]).read().splitlines()
keep = []
for l in src:
    if l.startswith('V0 (vdd 0)'):
        break
    keep.append(l)
txt = '\n'.join(keep)

def pwl(vals):
    # vals[k] = level wanted during cycle k (from 25k+6 ns); value before 6 ns = vals[0]
    pts = ['0', '%g' % vals[0]]
    lvl = vals[0]
    for k in range(1, len(vals)):
        if vals[k] != lvl:
            t0 = 25.0 * k + 6.0
            pts += ['%.3fn' % t0, '%g' % lvl, '%.3fn' % (t0 + 0.05), '%g' % vals[k]]
            lvl = vals[k]
    return ' '.join(pts)

# inputs during cycle k = applied code of cycle k+1
inA = [A[k + 1] for k in range(NC - 1)] + [0]
inD = [D[k + 1] for k in range(NC - 1)] + [1]
top = ['V0 (vdd 0) vsource dc=VDD type=dc']
for b in range(10):
    bits = [(c >> b) & 1 for c in inA]
    # levels 0/1 V (VDD = 1.0 V in this run)
    top.append('VD%d (d\\<%d\\> 0) vsource type=pwl wave=[ %s ]' % (b, b, pwl(bits) if any(bits) else '0 0'))
top.append('VDEM (dem 0) vsource type=pwl wave=[ %s ]' % pwl(inD))
top.append('VRN (rn 0) vsource type=pulse val0=0 val1=VDD period=2 delay=0.5n rise=50p fall=50p width=1')
top.append('VREF (ref 0) vsource type=pulse val0=0 val1=VDD period=25n delay=1n rise=50p fall=50p width=12.5n')
top.append('XDTC (d\\<9\\> d\\<8\\> d\\<7\\> d\\<6\\> d\\<5\\> d\\<4\\> d\\<3\\> d\\<2\\> d\\<1\\> \\\n'
           '        d\\<0\\> dem out p\\<3\\> p\\<2\\> p\\<1\\> p\\<0\\> ref rn vdd 0) DTC')
top.append('CL (out 0) capacitor c=5f')
top.append('simulatorOptions options reltol=1e-3 vabstol=1e-6 iabstol=1e-12 temp=27 tnom=27 gmin=1e-12 maxnotes=5 maxwarns=5')
top.append('mc montecarlo numruns=1 firstrun=@RUN@ seed=20261127 variations=mismatch donominal=no savefamilyplots=yes {')
top.append('  tr tran stop=%gn errpreset=conservative' % (25.0 * NC + 3))
top.append('}')
top.append('save out ref dem p\\<0\\> p\\<1\\> p\\<2\\> p\\<3\\>')
top.append('saveOptions options save=selected')
open(sys.argv[2], 'w', newline='\n').write(txt + '\n' + '\n'.join(top) + '\n')
print('wrote', sys.argv[2], 'cycles', NC)
