# make_3codes.py -- three-code test of the final (extracted) DTC, built from the netlist Cadence wrote for tb_DTC
# Code A applies from the REF edge after t = 6 ns, B after 131 ns, C after 256 ns (5 cycles each), DEM on.
import re, sys
CODES = [200, 600, 1000]
TIMES = [6, 131, 256]                       # ns, the input changes 6 ns after a reference rising edge
base = open('D:/DVD_pbl/results/cadence/eval3/base.scs', encoding='utf-8').read().split('\n')
out, i = [], 0
while i < len(base):
    l = base[i]
    m = re.match(r'VD(\d) \(d\\<\d\\> 0\) vsource type=pulse', l)
    if m:
        b = int(m.group(1))
        lv = [(c >> b) & 1 for c in CODES]
        pts = ['0 0']
        prev = 0
        for t, v in zip(TIMES, lv):
            if v != prev:
                pts += ['%.3fn %d' % (t, prev), '%.3fn %d' % (t + 0.05, v)]
                prev = v
        out.append('VD%d (d\\<%d\\> 0) vsource type=pwl wave=[ %s ]' % (b, b, ' '.join(pts).replace(' 1 ', ' VDD ') if False else ' '.join(pts)))
        i += 2                              # the pulse source spans two lines
        continue
    out.append(l); i += 1
s = '\n'.join(out)
s = s.replace('stop=1005n', 'stop=410n')
assert s.count('type=pwl') == 10 and 'stop=410n' in s
open('D:/DVD_pbl/results/cadence/eval3/three.scs', 'w', newline='\n').write(s)
for c in CODES: print('code', c, format(c, '010b'), 'coarse', c >> 6, 'fine', c & 63)
