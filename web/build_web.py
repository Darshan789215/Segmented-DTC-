# build_web.py -- put the simulated delay tables into template.html -> DTC_Explorer.html
import json
base = 'D:/DVD_pbl/results/cadence/'
def table(path):
    c, f = {}, {}
    for l in open(path):
        p = l.split()
        if p[0] == 'COARSE': c[int(p[1])] = float(p[2])
        elif p[0] == 'FINE': f[int(p[1])] = float(p[2])
    f[0] = c[0]
    return [c[i] for i in range(16)], [f[i] for i in range(64)]
tc, tf = table(base + 'results/bank/simulated_delays.txt')
pc, pf = table(base + 'results/layout/post_layout_core_delays.txt')
data = {'sch':  {'tc': tc, 'tf': tf, 'off': 6.49, 'fall': [1218.6, 86.0, 1.0]},
        'post': {'tc': pc, 'tf': pf, 'off': 105.67, 'fall': [1749.7, 81.63, 0.85]}}
html = open(base + 'web/template.html', encoding='utf-8').read().replace('__DATA__', json.dumps(data, separators=(',', ':')))
open('D:/DVD_pbl/results/DTC_Explorer.html', 'w', encoding='utf-8', newline='\n').write(html)
print('written', len(html), 'bytes')
s = open(base + 'web/simple_template.html', encoding='utf-8').read().replace('__DATA__', json.dumps(data, separators=(',', ':')))
for out in ('D:/DVD_pbl/results/DTC_Delay_Simple.html', base + 'web/DTC_Delay_Simple.html'):
    open(out, 'w', encoding='utf-8', newline='\n').write(s)
print('simple page written')
