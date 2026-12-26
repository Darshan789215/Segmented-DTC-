# ana_mm.py -- analysis of the mismatch runs; writes results/mismatch/measurements.txt and the
# OCEAN plot script.  Usage: python ana_mm.py core_rows.txt dtc_rows.txt outdir
import sys, math
core_f, dtc_f, outd = sys.argv[1], sys.argv[2], sys.argv[3]

def mean(a): return sum(a) / len(a)
def rms(a): return math.sqrt(sum(x * x for x in a) / len(a))
def sd(a):
    m = mean(a); return math.sqrt(sum((x - m) ** 2 for x in a) / (len(a) - 1))

# Delay of a set of selected coarse cells. Two selected cells side by side are a few ps faster
# than the sum of their single-cell delays (neighbour effect), so:
#   delay = base + sum(single-cell increments) - c * (n - groups)
# where groups = number of runs of physically adjacent selected cells (cell 14 and cell 0 are
# not adjacent). c is fitted per chip from the all-15-on measurement and checked on other sets.
def groups_of(cells):
    cs = set(cells)
    return sum(1 for i in cs if (i - 1) not in cs)
def setdelay(b, d, c, cells):
    cells = list(cells)
    if not cells: return b
    return b + sum(d[i] for i in cells) - c * (len(cells) - groups_of(cells))

# ---------------- Step A: chips of the delay banks ----------------
chips = []
for l in open(core_f):
    p = l.split()
    if p and p[0] == 'ROW' and len(p) == 20:
        chips.append((int(p[1]), [float(x) for x in p[2:]]))

rowsA = []
all_cells = []; cfit = []; chk7 = []
inl_off_max = []; on_rms_all = []; on_max_all = []; on_avg_max = []
inl_off_curves = []; on_spread_curves = []; on_avg_curves = []
for k, y in chips:
    b = y[0]
    d = [y[i + 1] - b for i in range(15)]
    all_cells += d
    full = y[16]
    c = (b + sum(d) - full) / 14.0
    cfit.append(c)
    chk7.append(y[17] - setdelay(b, d, c, range(7)))
    lsb = (full - b) / 960.0
    inl_off = []; on_dev = []
    for N in range(16):
        ideal = b + N * (full - b) / 15.0
        inl_off.append((setdelay(b, d, c, range(N)) - ideal) / lsb)
        # DEM on: cells P..P+N-1 (mod 15) for pointer P = 0..14, each start equally often
        on_dev.append([(setdelay(b, d, c, [(P + j) % 15 for j in range(N)]) - ideal) / lsb
                       for P in range(15)])
    inl_off_curves.append(inl_off)
    on_spread_curves.append([rms(v) for v in on_dev])
    on_avg_curves.append([mean(v) for v in on_dev])
    inl_off_max.append(max(abs(x) for x in inl_off))
    on_avg_max.append(max(abs(mean(v)) for v in on_dev))
    allon = [x for v in on_dev for x in v]
    on_rms_all.append(rms(allon)); on_max_all.append(max(abs(x) for x in allon))
    rowsA.append((k, b, min(d), max(d), sd(d), c, lsb, inl_off_max[-1], on_avg_max[-1],
                  on_rms_all[-1], on_max_all[-1]))

# ---------------- Step B: complete DTC, one chip ----------------
cyc = {}
for l in open(dtc_f):
    p = l.split()
    if p and p[0] == 'CYC':
        cyc[int(p[1])] = (float(p[2]), int(p[3]))
A = [0, 0] + [64] * 15 + [448] * 4 + [448] * 15 + [960, 0]
D = [1, 1] + [1] * 15 + [0] * 4 + [1] * 15 + [1, 1]
base = cyc[1][0]
cellB = {}
for k in range(2, 17):
    cellB[(cyc[k][1] - 1) % 15] = cyc[k][0] - base   # pointer used = pointer after - N
dB = [cellB[i] for i in range(15)]
fullB = cyc[36][0]
cB = (base + sum(dB) - fullB) / 14.0
lsbB = (fullB - base) / 960.0
ideal7 = base + 7 * (fullB - base) / 15.0
off7 = [cyc[k][0] for k in range(17, 21)]
on7 = [cyc[k][0] for k in range(21, 36)]
pred_off = setdelay(base, dB, cB, range(7))
predon = [setdelay(base, dB, cB, [((cyc[k][1] - 7) % 15 + j) % 15 for j in range(7)]) for k in range(21, 36)]

L = []
L.append('Mismatch test of the DEM (rotation) in the segmented DTC -- gpdk090 NN + PDK mismatch models')
L.append('(statistics block stat_mis, part of section NN: Vt, mobility and W/L/tox mismatch of every MOS)')
L.append('VDD 1.0 V, 27 C. Spectre Monte Carlo, variations=mismatch, seed 20261127. Fine bank at code 0.')
L.append('Ideal line = straight line through the measured end points (coarse 0 and coarse 15);')
L.append('1 LSB = (delay at coarse 15 - delay at coarse 0) / 960, about 10 ps.')
L.append('')
L.append('STEP A: delay banks (DTC_CORE), %d chips. Each run measures the base delay, the delay with' % len(chips))
L.append('each single coarse cell on, all 15 cells on, and cells 0..6 on.')
L.append('Coarse unit cell delay, all chips   : mean %.2f ps, sigma %.2f ps (%.2f %%), min %.2f, max %.2f ps'
         % (mean(all_cells), sd(all_cells), 100 * sd(all_cells) / mean(all_cells), min(all_cells), max(all_cells)))
L.append('Neighbour effect c (from all-15-on) : %.2f to %.2f ps per adjacent pair of selected cells' % (min(cfit), max(cfit)))
L.append('Model check, cells 0..6 on          : measured - model = %.2f to %.2f ps' % (min(chk7), max(chk7)))
L.append('  model: delay = base + sum of single-cell increments - c * (cells - groups of adjacent cells)')
L.append('')
L.append('Coarse code error (LSB):')
L.append('  DEM off : cells 0..N-1 every time -> a fixed error per code (static INL)')
L.append('  DEM on  : cells P..P+N-1, P moves every cycle -> the error changes from cycle to cycle;')
L.append('            averaged over the 15 pointer positions every cell is used equally often')
L.append('Over %d chips:' % len(chips))
L.append('  DEM off, max |INL|                : mean %.2f LSB, worst %.2f LSB' % (mean(inl_off_max), max(inl_off_max)))
L.append('  DEM on,  max |time-average error| : mean %.2f LSB, worst %.2f LSB' % (mean(on_avg_max), max(on_avg_max)))
L.append('  DEM on,  per-cycle error rms      : mean %.2f LSB, worst %.2f LSB' % (mean(on_rms_all), max(on_rms_all)))
L.append('  DEM on,  per-cycle error max      : mean %.2f LSB, worst %.2f LSB' % (mean(on_max_all), max(on_max_all)))
NA = len(L)
L.append('')
L.append('chip  base(ps)  cell min  cell max  sigma   c(ps)  LSB(ps)  INL off  DEM-on avg  DEM-on rms  DEM-on max')
for r in rowsA:
    L.append('%4d  %8.2f  %8.2f  %8.2f  %5.2f  %6.2f  %7.3f  %7.2f  %10.2f  %10.2f  %10.2f' % r)
L.append('')
NB = len(L)
L.append('STEP B: complete DTC (encoder + banks, real DWA pointer), one mismatch chip, 38 cycles at 40 MHz')
L.append('Base delay (code 0)                 : %.2f ps' % base)
L.append('Cell delays via code 64, DEM on     : ' + ' '.join('%.1f' % x for x in dB) + ' ps (cells 0..14)')
L.append('  cell mean %.2f ps, sigma %.2f ps; code 960 (all cells) %.2f ps; c = %.2f ps; LSB %.3f ps'
         % (mean(dB), sd(dB), fullB, cB, lsbB))
L.append('Code 448 ideal (end-point line)     : %.2f ps' % ideal7)
L.append('Code 448, DEM off, 4 cycles         : %s ps' % ' '.join('%.2f' % x for x in off7))
L.append('  error %.2f ps = %.2f LSB, identical every cycle (model predicts %.2f ps)'
         % (mean(off7) - ideal7, (mean(off7) - ideal7) / lsbB, pred_off))
L.append('Code 448, DEM on, 15 cycles         : %.2f to %.2f ps, average %.2f ps' % (min(on7), max(on7), mean(on7)))
L.append('  error of the 15-cycle average %.2f ps = %.2f LSB; per-cycle error rms %.2f LSB'
         % (mean(on7) - ideal7, (mean(on7) - ideal7) / lsbB, rms([(x - ideal7) / lsbB for x in on7])))
L.append('  measured vs model (from the 15 single-cell delays): max difference %.2f ps'
         % max(abs(a - b) for a, b in zip(on7, predon)))
NE = len(L)
L.append('')
L.append('Per cycle: k code dem pointer_after delay_ps')
for k in range(38):
    L.append('CYC %2d %4d %d %2d %10.2f' % (k, A[k], D[k], cyc[k][1], cyc[k][0]))
open(outd + '/measurements.txt', 'w', newline='\n').write('\n'.join(L) + '\n')
print('\n'.join(L[:NA])); print('\n'.join(L[NB:NE]))

# ---------------- OCEAN plot script ----------------
R = '/home/buet/cds_work/claude/results/mismatch'
def vec(name, vals, fmt):
    o = '%s = nil\n' % name
    for k in range(0, len(vals), 128):
        o += '%s = append(%s list(%s))\n' % (name, name, ' '.join(fmt % x for x in vals[k:k + 128]))
    return o
def shot(name, plotcmd, extra=''):
    return ('w = newWindow()\n%s\n%s\nhiResizeWindow(w list(0:0 1400:800))\nhiFlush()\n'
            'printf("SAVE %s %%L\\n" errset(awvSaveWindowImage(w "%s" "%s" nil) t))\n') % (plotcmd, extra, name, R, name)
s = ''
s += vec('xl', list(range(16)), '%d.0') + 'xc = drCreateVec(quote(double) xl)\n'
waves = []
for i, cv in enumerate(inl_off_curves[:8]):
    s += vec('yl', cv, '%.4f') + 'wo%d = drCreateWaveform(xc drCreateVec(quote(double) yl))\n' % i
    waves.append('wo%d' % i)
s += vec('yl', [mean([c[N] for c in on_avg_curves]) for N in range(16)], '%.4f') + 'won = drCreateWaveform(xc drCreateVec(quote(double) yl))\n'
names = ' '.join('"DEM off INL (LSB) vs coarse code, chip %d"' % chips[i][0] for i in range(len(waves)))
s += shot('inl_dem_off_vs_on', 'plot(%s won ?expr list(%s "DEM on, time-average error (LSB), mean of all chips"))' % (' '.join(waves), names))
avg_abs_off = [mean([abs(c[N]) for c in inl_off_curves]) for N in range(16)]
avg_on_rms = [mean([c[N] for c in on_spread_curves]) for N in range(16)]
s += vec('yl', avg_abs_off, '%.4f') + 'wa = drCreateWaveform(xc drCreateVec(quote(double) yl))\n'
s += vec('yl', avg_on_rms, '%.4f') + 'wb = drCreateWaveform(xc drCreateVec(quote(double) yl))\n'
s += shot('error_vs_coarse_code', 'plot(wa wb ?expr list("DEM off: |INL| (LSB) vs coarse code, mean of %d chips" "DEM on: cycle-to-cycle rms error (LSB), mean of %d chips"))' % (len(chips), len(chips)))
ks = list(range(17, 36))
s += vec('xl', [float(k) for k in ks], '%.1f') + 'xc = drCreateVec(quote(double) xl)\n'
s += vec('yl', [cyc[k][0] - ideal7 for k in ks], '%.3f') + 'w1 = drCreateWaveform(xc drCreateVec(quote(double) yl))\n'
run = []; acc = 0.0
for i, k in enumerate(range(21, 36)):
    acc += cyc[k][0] - ideal7; run.append(acc / (i + 1))
s += vec('xl', [float(k) for k in range(21, 36)], '%.1f') + 'xd = drCreateVec(quote(double) xl)\n'
s += vec('yl', run, '%.3f') + 'w2 = drCreateWaveform(xd drCreateVec(quote(double) yl))\n'
s += shot('full_dtc_code448', 'plot(w1 w2 ?expr list("full DTC, code 448: error per cycle (ps) vs cycle; DEM off 17-20, on 21-35" "running average of the DEM-on error (ps)"))')
s += 'openResults("/home/buet/cds_work/claude/mm/psf_dtc")\nselectResult(quote(tran))\n'
s += shot('full_dtc_waveforms', 'displayMode("strip")\nplot(v("ref") v("out") v("dem") v("p\\\\<3\\\\>") v("p\\\\<2\\\\>") v("p\\\\<1\\\\>") v("p\\\\<0\\\\>") ?expr list("ref" "out" "dem" "p<3>" "p<2>" "p<1>" "p<0>"))')
s += 'exit()\n'
open(outd + '/shot_mm.ocn', 'w', newline='\n').write(s)
print('wrote plot script')
