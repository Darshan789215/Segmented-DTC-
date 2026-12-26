# mk_ana.py -- write ana_post_dtc.ocn: the sim_dtc.ocn checker with the post-layout delay table
import re
base = 'D:/DVD_pbl/results/cadence/'
src = open(base + 'results/dtc/sim_dtc.ocn').read()
c = {}; f = {}
for l in open(base + 'results/layout/post_layout_core_delays.txt'):
    p = l.split()
    if p[0] == 'COARSE': c[int(p[1])] = float(p[2])
    elif p[0] == 'FINE': f[int(p[1])] = float(p[2])
f[0] = c[0]
head = ''';; ana_post_dtc.ocn -- post-layout complete DTC (whole DTC extracted): per-cycle delay vs the
;; post-layout DTC_CORE delay table (results/layout/post_layout_core_delays.txt), offset removed
openResults("/home/buet/simulation/tb_DTC/spectre/schematic")
selectResult( 'tran )
'''
body = src[src.index(';; delay table'):]
body = re.sub(r'tc = list\([^)]*\)', 'tc = list(%s)' % ' '.join('%.3f' % c[k] for k in range(16)), body)
body = re.sub(r'tf = list\([^)]*\)', 'tf = list(%s)' % ' '.join('%.3f' % f[k] for k in range(64)), body)
open(base + 'layout/ana_post_dtc.ocn', 'w', newline='\n').write(head + body)
print('written')
