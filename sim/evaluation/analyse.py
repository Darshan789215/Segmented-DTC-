# analyse.py -- evaluation of the DTC results from the saved raw data (no simulation, no invented numbers)
import re, math, csv
R = 'D:/DVD_pbl/results/cadence/results/'
OUT = R + 'evaluation/'
PER, T0, WREF = 25000.0, 1025.0, 12550.0          # reference: rising 50 % point at 1.025 ns + k*25 ns, 50 % width 12.55 ns

# ---------- 40-cycle full-DTC test (tb_DTC, schematic, original sizes)
rows = []
for l in open(R + 'dtc/measurements.txt', encoding='utf-8'):
    m = re.match(r'CYC +(\d+) code= *(\d+) coarse= *(\d+) fine= *(\d+) dem=(\d) ptr= *(\d+) table= *([\d.]+) measured= *([\d.]+) err= *(-?[\d.]+)', l)
    if m:
        k, code, C, F, dem, ptr, tab, meas, err = m.groups()
        k = int(k); rows.append(dict(k=k, code=int(code), C=int(C), F=int(F), dem=int(dem), ref_ns=(T0 + PER * k) / 1000,
             meas=float(meas), table=float(tab), err_table=float(err)))
# bank sweep (all 16 coarse, all 64 fine, 5 mixed)
tc, tf, mixed = {}, {}, []
for l in open(R + 'bank/simulated_delays.txt'):
    p = l.split()
    if p[0] == 'COARSE': tc[int(p[1])] = float(p[2])
    elif p[0] == 'FINE': tf[int(p[1])] = float(p[2])
    elif p[0] == 'CROSS': mixed.append((int(p[1]), int(p[2]), float(p[3])))
T = [tc[k >> 6] + tf[k & 63] - tf[0] for k in range(1024)]
lsb = (T[-1] - T[0]) / 1023
# offset of the full DTC relative to the bank-only table: the cycle-0 code-0 point is a start-up cycle, so use all cycles
off = sum(r['meas'] - r['table'] for r in rows) / len(rows)
for r in rows:
    r['out_ns'] = r['ref_ns'] + r['meas'] / 1000
    r['ideal'] = T[0] + 10.0 * r['code']                  # ideal line through bank code 0, exactly 10 ps per code
    r['err_ideal'] = r['meas'] - off - r['ideal']          # error against the ideal 10 ps line (offset removed the same way)
    r['err_endpoint'] = r['meas'] - off - T[r['code']]     # error against the simulated bank table
with open(OUT + 'measurements_40_cycles.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['cycle', 'DEM', 'code', 'coarse', 'fine', 'ref_rise_ns', 'out_rise_ns', 'measured_ps', 'bank_table_ps', 'err_vs_table_ps(offset_removed)', 'ideal_10ps_line_ps', 'err_vs_ideal_ps(offset_removed)'])
    for r in rows:
        w.writerow([r['k'], r['dem'], r['code'], r['C'], r['F'], '%.3f' % r['ref_ns'], '%.4f' % r['out_ns'], '%.2f' % r['meas'], '%.2f' % r['table'], '%.2f' % r['err_table'], '%.2f' % r['ideal'], '%.2f' % r['err_ideal']])
print('cycles', len(rows), 'mean offset vs bank table %.2f ps' % off)
print('code 0 offset (bank) %.2f ps, bank LSB %.4f ps, range %.2f ps' % (T[0], lsb, T[-1] - T[0]))
for tag, sel in (('DEM off', [r for r in rows if r['dem'] == 0]), ('DEM on', [r for r in rows if r['dem'] == 1]), ('all', rows)):
    e = [r['err_ideal'] for r in sel]; t = [r['err_table'] - (sum(x['err_table'] for x in rows) / len(rows)) for r in sel]
    print('%-8s n=%2d  err vs ideal 10 ps line: min %.2f max %.2f rms %.2f ps | vs bank table (offset removed) max |%.2f| ps' % (tag, len(sel), min(e), max(e), math.sqrt(sum(x*x for x in e)/len(e)), max(abs(x) for x in t)))
# first cycle (start-up, code 0) separately
print('cycle 0 (code 0, start-up): measured %.2f ps; bank table %.2f + offset %.2f = %.2f' % (rows[0]['meas'], rows[0]['table'], off, rows[0]['table'] + off))

# monotonicity across the 40 measured codes (sorted)
s = sorted(rows, key=lambda r: r['code'])
bad = [(a['code'], b['code'], b['meas'] - a['meas']) for a, b in zip(s, s[1:]) if b['code'] > a['code'] and b['meas'] <= a['meas']]
gaps = [(b['code'] - a['code'], (b['meas'] - a['meas']) / (b['code'] - a['code'])) for a, b in zip(s, s[1:]) if b['code'] > a['code']]
print('sorted by code: non-monotonic pairs', bad, '| smallest code gap', min(g for g, _ in gaps), '| local slope range %.2f to %.2f ps/code' % (min(x for _, x in gaps), max(x for _, x in gaps)))
print('slope of closest pairs (gap <= 8 codes):', [('%d codes' % g, '%.2f' % x) for g, x in gaps if g <= 8])

# ---------- full-range transfer characteristic from the bank sweep (superposition model, 5 mixed codes checked)
dnl = [(T[i + 1] - T[i]) / lsb - 1 for i in range(1023)]
inl_end = [(T[i] - T[0]) / lsb - i for i in range(1024)]
n = 1024; xs = list(range(n)); mx = sum(xs) / n; my = sum(T) / n
slope = sum((x - mx) * (y - my) for x, y in zip(xs, T)) / sum((x - mx) ** 2 for x in xs); icpt = my - slope * mx
inl_fit = [(T[i] - (icpt + slope * i)) / slope for i in range(n)]
print('bank LSB endpoint %.4f ps, best-fit slope %.4f ps/code' % (lsb, slope))
print('DNL %.3f / %.3f LSB; INL endpoint %.3f / %.3f; INL best-fit %.3f / %.3f; non-monotonic steps %d' % (min(dnl), max(dnl), min(inl_end), max(inl_end), min(inl_fit), max(inl_fit), sum(1 for i in range(1023) if T[i + 1] <= T[i])))
print('mixed-code additivity (measured - (coarse+fine sum)):', ['%d/%d %.2f ps' % (a, b, m - (tc[a] + tf[b] - tc[0])) for a, b, m in mixed])
print('coarse unit cells (ps):', ' '.join('%.2f' % (tc[i + 1] - tc[i]) for i in range(15)))
print('fine step range %.3f..%.3f ps' % (min(tf[i + 1] - tf[i] for i in range(63)), max(tf[i + 1] - tf[i] for i in range(63))))

# ---------- constant-code test
print('--- constant-code test (6 cycles per code)')
for l in open(R + 'dtc_const/measurements.txt', encoding='utf-8'):
    m = re.match(r'CYC +(\d+) code= *(\d+) ptr= *(\d+) delay= *([\d.]+) ps +period= *([\d.\-]+|-) *ns +width= *([\d.]+) ps', l)
    if m: print(m.group(0))

# ---------- plot
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig, ax = plt.subplots(2, 1, figsize=(9, 7), gridspec_kw={'height_ratios': [3, 2]}, sharex=True)
ax[0].plot(range(1024), [t / 1000 for t in T], color='#1f5fbf', lw=1.5, label='bank sweep (coarse + fine, 80 simulations)')
ax[0].plot([r['code'] for r in rows], [(r['meas'] - off) / 1000 for r in rows], 'o', ms=5, color='#c2620a', label='full DTC, 40 cycles (offset %.1f ps removed)' % off)
ax[0].plot(range(1024), [(T[0] + 10 * c) / 1000 for c in range(1024)], '--', color='#777', lw=1, label='ideal 10 ps per code')
ax[0].set_ylabel('delay of rising edge (ns)'); ax[0].legend(); ax[0].grid(alpha=.3); ax[0].set_title('Delay vs input code (schematic, original sizes)')
ax[1].plot(range(1024), inl_end, color='#1f5fbf', lw=1, label='INL, end-point (bank sweep)')
ax[1].plot([r['code'] for r in rows], [r['err_ideal'] / 10 for r in rows], 'o', ms=4, color='#c2620a', label='full DTC error vs ideal line (LSB)')
ax[1].axhline(0, color='#777', lw=.8); ax[1].set_ylabel('LSB'); ax[1].set_xlabel('input code'); ax[1].legend(); ax[1].grid(alpha=.3)
plt.tight_layout(); plt.savefig(OUT + 'delay_vs_code.png', dpi=130)
print('plot saved')
