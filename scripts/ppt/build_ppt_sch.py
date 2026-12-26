# build_ppt_sch.py -- deck up to schematic + testbench stage, with results and analysis per block
# usage: python build_ppt_sch.py <original.pptx> <output.pptx>
# Reuses the template helpers and the original-slide corrections from build_ppt.py (its first part).
src = open('D:/DVD_pbl/results/cadence/ppt/build_ppt.py', encoding='utf-8').read()
head = src[:src.index('# ------------------------------------------------------------ outline')]
head = head.replace("if folder == 'blocks':", "if folder in ('blocks', 'schematics'):")
exec(head)

# this stage stops at schematic and testbench level
for p, t in zip(shp(old[9], 'object 4').text_frame.paragraphs,
                ['Cadence Virtuoso Schematic Editor', 'Spectre simulator, run through ADE L / OCEAN', 'gpdk090 90 nm PDK (with mismatch models)',
                 'MATLAB (behavioural model)', 'Assura DRC / LVS / RCX (planned for the layout phase)']):
    set_par(p, t)

def block(key, title, pics, rows, analysis, widths=(2.45, 2.3), fs=14):
    """pictures top left, result table top right, analysis across the bottom"""
    s = N[key] = new(title)
    if len(pics) == 1:
        pic(s, pics[0][0], 0.45, 1.4, 7.5, 3.75, pics[0][1], trim=True)
    elif len(pics) == 2:
        for i, (p, c) in enumerate(pics):
            pic(s, p, 0.45 + i * 3.8, 1.4, 3.7, 3.75, c, trim=True)
    if rows:
        table(s, 8.1, 1.45, list(widths), rows, size=fs, rowh=0.45)
    text(s, 0.55, 5.15, 4, 0.4, ['Analysis'], size=17, bold=True, color=BLUE)
    text(s, 0.55, 5.55, 12.3, 1.6, analysis, size=14, bullet=True)
    return s

def waves(key, title, pics, analysis):
    s = N[key] = new(title)
    for i, (p, c) in enumerate(pics):
        pic(s, p, 0.45 + i * 6.35, 1.4, 6.1, 4.0, c)
    if len(pics) == 1:
        pass
    text(s, 0.55, 5.45, 4, 0.4, ['Analysis'], size=17, bold=True, color=BLUE)
    text(s, 0.55, 5.85, 12.3, 1.3, analysis, size=14, bullet=True)

N = {}
s = N['outline'] = new('Outline')
text(s, 1.2, 1.7, 5.4, 5, ['Introduction and literature review', 'Objectives and methodology', 'Encoder and element rotation', 'MATLAB behavioural model',
     'Cadence design flow and testbenches', 'Basic cells', 'Thermometer converter, rotator, pointer'], size=20, bullet=True)
text(s, 7.0, 1.7, 5.4, 5, ['Complete encoder', 'Coarse and fine delay banks', 'Linearity: DNL and INL', 'Complete DTC',
     'Mismatch and element rotation', 'Block summary and specification', 'Conclusion and references'], size=20, bullet=True)

s = N['flow'] = new('Cadence Design Flow')
steps = [('Basic cells', 'INV, NAND, NOR, MUX, DFF'), ('Encoder blocks', 'THERM4, ROT15, PTR'), ('Delay banks', 'coarse + fine'),
         ('Complete DTC', '2107 transistors'), ('Testbenches', 'Spectre transient'), ('Analysis', 'delay, DNL/INL, mismatch')]
for i, (h, sub) in enumerate(steps):
    r, c = divmod(i, 3)
    x, y = 1.25 + c * 3.9, 1.9 + r * 2.0
    flowbox(s, x, y, 3.0, 1.2, h, sub)
    if c < 2: arrow(s, x + 3.25, y + 0.45, 0.4, 0.3)
    elif r == 0: arrow(s, x + 1.35, y + 1.42, 0.3, 0.38, MSO_SHAPE.DOWN_ARROW)
note(s, 'Each block was built at transistor level and verified in a testbench before the next one. Layout is the next phase.', 6.2)

s = N['tbs'] = new('Testbenches')
table(s, 0.6, 1.45, [1.9, 3.7, 3.0], [['Testbench', 'What it drives', 'What is checked'], ['tb_INV', 'two inverters, pulse input', 'delay, power'],
      ['tb_cells', 'NAND2, NOR2, MUX2, DFFR', 'logic and delay'], ['tb_ENC', '10-bit patterns, 40 MHz', 'outputs vs model, glitches'],
      ['tb_CORE', 'select and fine bits as variables', 'delay of each setting'], ['tb_DTC', 'new code every cycle', 'edges and delay error'], ['tb_DTC_const', 'codes 0, 512, 1023 held', 'period and pulse width']], size=13, rowh=0.42)
pic(s, 'schematics/tb_CORE.png', 9.4, 1.45, 3.5, 1.9, 'tb_CORE', trim=True)
pic(s, 'schematics/tb_DTC.png', 9.4, 3.55, 3.5, 1.9, 'tb_DTC', trim=True)
text(s, 0.6, 5.65, 12.2, 1.4, ['Conditions: gpdk090, typical corner, VDD 1.0 V, 27 C. Delays are measured at 50 % of the supply.',
     'Outputs are compared by script with a software model or a delay table, not only by eye.'], size=15, bullet=True)

# ---------------- basic cells
block('inv', 'Inverter', [('blocks/INV.png', 'Schematic'), ('inv/waveforms.png', 'tb_INV: in, n1, out')],
      [['Measurement', 'Result'], ['tpHL', '16.46 ps'], ['tpLH', '17.80 ps'], ['Average delay', '17.13 ps'], ['Power (2 inverters)', '1.52 uW']],
      ['PMOS 480 nm and NMOS 240 nm give nearly equal rise and fall delays (about 1.3 ps apart), so duty cycle is preserved.',
       'This 17 ps cell delay is already larger than the 10 ps LSB: the fine step cannot be made from gate delays, it needs capacitance tuning.'])
block('gates', 'NAND2 and NOR2', [('cells/NAND2/waveforms.png', 'NAND2'), ('cells/NOR2/waveforms.png', 'NOR2')],
      [['Cell', 'Fall / rise'], ['NAND2', '15.5 / 20.6 ps'], ['NOR2', '27.1 / 24.0 ps'], ['Logic errors', '0']],
      ['Both truth tables are correct for every input combination, with full 0 V to 1 V levels.',
       'NOR2 is slower even with 960 nm PMOS: two PMOS in series conduct less than two series NMOS, so NAND gates are preferred where possible.'])
block('seq', 'MUX2 and Flip-Flop', [('cells/MUX2/waveforms.png', 'MUX2'), ('cells/DFFR/waveforms.png', 'DFFR')],
      [['Path', 'Rise / fall'], ['MUX2 D0 to Y', '40.5 / 42.5 ps'], ['DFFR CLK to Q', '87.8 / 73.6 ps'], ['Logic errors', '0']],
      ['The multiplexer delay is paid by every coarse cell, selected or not, so it is the main source of the DTC fixed offset.',
       'The flip-flop updates only at the rising clock edge and clears on reset; setup and hold times were not characterised.'])

# ---------------- encoder blocks
block('therm', 'Thermometer Converter', [('blocks/THERM4.png', 'THERM4 schematic')],
      [['C (D[9:6])', 'T[14:0]'], ['0', '000000000000000'], ['3', '000000000000111'], ['6', '000000000111111'], ['10', '000001111111111'], ['15', '111111111111111']],
      ['Result: C ones are produced for code C; verified through the encoder testbench against the software model with 0 errors.',
       'Built from NAND / NOR gates with the top bit steering the upper and lower halves, so the logic depth stays small.',
       'Coarse code 1 did not occur in the encoder test pattern; it should be added to the pattern.'], widths=(1.5, 3.25), fs=13)
block('rot', 'Barrel Rotator', [('blocks/ROT15.png', 'ROT15 schematic'), ('enc/sel_outputs.png', 'SEL[14:0] in tb_ENC')],
      [['Property', 'Value'], ['Structure', '4 stages x 15 MUX2'], ['Shift per stage', '1, 2, 4, 8'], ['Rule', 'SEL[i] = T[(i - P) mod 15]'], ['SEL errors, 60 updates', '0']],
      ['Rotation keeps the number of ones, so it changes which cells are used without changing the delay.',
       'With DEM on every select line toggles; with DEM off (after 1 us) the low cells stay on and the high cells are rarely used.',
       'It is the largest encoder block (60 multiplexers), the price of rotating by any amount in one cycle.'])
block('ptr', 'DEM Pointer', [('blocks/PTR.png', 'PTR schematic'), ('enc/inputs_pointer.png', 'Inputs and pointer')],
      [['C', 'P before > after'], ['5', '0 > 5'], ['7', '5 > 12'], ['6', '12 > 3'], ['3', '3 > 6'], ['Pointer errors', '0']],
      ['P(new) = (P + C) mod 15: adders form P + C; if it is 15 or more, 1 is added and the top bit dropped.',
       'The next code starts where the last one ended, so all 15 cells are used in turn (data weighted averaging).',
       'The pointer keeps counting with DEM off; only the value sent to the rotator is forced to zero.'], widths=(1.5, 3.25))

waves('enc_wave', 'Encoder Simulation', [('enc/inputs_pointer.png', 'Clock, DEM enable, coarse bits, pointer'), ('enc/sel_outputs.png', 'SEL[14:0]')],
      ['All 21 controls come from flip-flops, so they change together after one clock edge.',
       'Glitch check: 411 intended transitions and 0 extra half-supply crossings.'])
block('enc_res', 'Complete Encoder', [('blocks/ENC.png', 'ENC: 1576 transistors')],
      [['Check', 'Result'], ['SEL vs model', '0 errors / 60'], ['Fine bits, pointer', '0 errors'], ['Cell use, DEM on', '24 each'], ['Cell use, DEM off', '19 to 2'],
       ['CLK to SEL', '68 to 82 ps'], ['Power', '39.7 uW']],
      ['Equal use of 24 times per cell proves the rotation works; the unrotated case is strongly unbalanced.',
       'The 14 ps spread between outputs is harmless because controls change only while the delay line is empty.',
       'The encoder is far faster than the 25 ns cycle, so the update rate is limited by the delay line, not the logic.'])

# ---------------- delay banks
block('cunit', 'Coarse Delay Cell', [('blocks/CUNIT.png', 'CUNIT: delay element + MUX2'), ('blocks/SKN.png', 'Skewed inverter')],
      [['Device', 'W / L (nm)'], ['SKN: P, N', '480/100, 120/400'], ['SKP: P, N', '240/400, 240/100'], ['MCAP', '336.7 / 500'], ['Delay when selected', '640 ps']],
      ['Skewed inverters are slow only for the rising edge, so the line resets quickly and is ready for a new code.',
       'MOS capacitors set the delay without extra process layers; delay is proportional to load capacitance over drive current.',
       'SEL = 0 bypasses the element, so the 640 ps is the difference between the two paths.'])
block('cbank', 'Coarse Bank Results', [('bank/coarse_waveforms.png', '0 to 15 cells selected')],
      [['Measurement', 'Result'], ['Offset (code 0)', '1544.3 ps'], ['Cells 1 to 14', '639.76 to 639.82 ps'], ['First cell', '643.55 ps'], ['Target', '640 ps']],
      ['The 15 steps are evenly spaced; middle cells match within 0.06 ps because dummy cells give them identical surroundings.',
       'The first cell is 3.7 ps larger, still an edge effect, and it produces the only visible DNL peak.',
       'Only rising edges spread; falling edges stay close together, confirming the fast reset.'])
block('fcirc', 'Fine Bank Circuit', [('blocks/FUNIT.png', 'FUNIT: inverter + varactor'), ('blocks/FBANK.png', '63 units on node X')],
      [['Bit', 'Units / delay'], ['F0', '1 / 10 ps'], ['F1', '2 / 20 ps'], ['F2', '4 / 40 ps'], ['F3', '8 / 80 ps'], ['F4', '16 / 160 ps'], ['F5', '32 / 320 ps']],
      ['A weak transistor makes node X fall slowly, so a small added capacitance gives a small delay step.',
       'Identical units replace binary-sized devices: an earlier shared-control version was non-monotonic at code 31 to 32.',
       'Varactor 164.5 x 200 nm sets 10 ps per unit.'], widths=(1.5, 3.25), fs=13)
block('fres', 'Fine Bank Results', [('bank/fine_waveforms.png', 'Fine codes 0, 9, 18 ... 63')],
      [['Measurement', 'Result'], ['Average step', '10.002 ps'], ['Step range', '9.89 to 10.19 ps'], ['Fine span (63 steps)', '630 ps'], ['Negative steps', '0']],
      ['The curves keep the same shape and shift evenly: capacitance changes the edge position, not its slope noticeably.',
       'Step size varies by only 0.3 ps across the range, a gentle bow that appears as the arches in the INL plot.',
       'Result is for nominal devices; mismatch of the fine units was not simulated.'])

waves('transfer', 'Transfer and DNL', [('bank/delay_vs_code.png', 'Delay (ps) vs code; k = x1000'), ('bank/dnl.png', 'DNL (LSB); m = /1000')],
      ['Delay is a straight line from 1544.3 ps to 11775.1 ps: range 10.23 ns, average LSB 10.001 ps.',
       'DNL is -0.04 / +0.34 LSB. The peak is at code 63 to 64 (first coarse cell); small dips repeat at every coarse handover.'])
block('inl', 'INL and Linearity', [('bank/inl.png', 'INL (LSB) vs code; m = /1000')],
      [['Metric', 'Result'], ['INL', '-0.01 / +0.58 LSB'], ['DNL', '-0.04 / +0.34 LSB'], ['Missing codes', 'none'], ['Settings simulated', '16 + 64'], ['Mixed-code check', 'within 0.04 ps']],
      ['Each arch is the fine-bank bow repeated inside one coarse segment; the jump at code 64 is the larger first cell.',
       'Both DNL and INL are below 1 LSB, so the converter is monotonic and 10-bit linear for nominal devices.',
       'The 1024-code table is coarse + fine; five mixed codes simulated directly confirm that they add.'])

# ---------------- complete DTC
s = N['dtc'] = new('Complete DTC')
pic(s, 'blocks/DTC.png', 0.45, 1.4, 12.4, 2.9, 'DTC: encoder, delay core and three feedback inverters (2107 transistors)', trim=True)
for i, (h, sub) in enumerate([('REF_in rises', 'edge enters the line'), ('OUT rises', 'after offset + D x 10 ps'), ('OUT falls', 'line is empty'), ('Registers load', 'new SEL and F'), ('Next REF_in', 'uses the new code')]):
    flowbox(s, 0.6 + i * 2.55, 4.5, 2.1, 0.95, h, sub)
    if i < 4: arrow(s, 0.6 + i * 2.55 + 2.14, 4.83)
text(s, 0.55, 5.65, 4, 0.4, ['Analysis'], size=17, bold=True, color=BLUE)
text(s, 0.55, 6.05, 12.3, 1.1, ['The encoder is clocked by the falling edge of OUT (self-timed), so cells never switch while an edge is inside the line.',
     'The cost is one cycle of latency: a code applied now takes effect at the next reference edge.'], size=14, bullet=True)
waves('dtc_w', 'Complete DTC: 40 Cycles', [('dtc/overview.png', '40 MHz, new code every cycle'), ('dtc/zoom_first_cycles.png', 'First cycles')],
      ['Exactly one output pulse per reference pulse over all 40 cycles: code transitions are glitch-free.',
       'A larger code moves only the rising edge later, so the output pulse becomes narrower (minimum 3.34 ns).'])
block('dtc_e', 'Complete DTC: Accuracy', [('dtc/error_per_cycle.png', 'Delay error (ps) per cycle')],
      [['Check', 'Result'], ['Max error, DEM off', '2.87 ps'], ['Max error, DEM on', '5.59 ps'], ['Longest reset delay', '2570.8 ps'], ['Shortest pulse', '3341 ps'], ['Supply power', '71.7 uW']],
      ['Every cycle matches the delay-bank table within 0.56 LSB, so adding the encoder does not disturb the delay path.',
       'The larger DEM-on error is systematic: a cell is about 4 ps faster or slower depending on whether its neighbour is selected.',
       'A fixed 6.5 ps offset (extra load on OUT and real flip-flop drivers) is removed before comparing.'])
block('const', 'Constant Code Test', [('dtc_const/waveforms.png', 'Codes 0, 512, 1023')],
      [['Code', 'Delay / pulse'], ['0', '1554 ps / 12.21 ns'], ['512', '6679 ps / 7.78 ns'], ['1023', '11787 ps / 3.33 ns'], ['Output period', '25.000 ns']],
      ['With a constant code the output period equals the reference period: the DTC shifts phase, it does not change frequency.',
       'At the cycle where the code changes, one period is longer by the delay difference.',
       'At code 512 rotation picks different cells each cycle, giving about 4 ps variation; at 0 and 1023 nothing changes.'], widths=(1.5, 3.25))

# ---------------- mismatch
block('mm1', 'Mismatch: Effect of DEM', [('mismatch/inl_dem_off_vs_on.png', 'INL: DEM off per chip, DEM-on average')],
      [['Monte Carlo, 30 chips', 'Result'], ['Unit cell sigma', '35.5 ps (5.5 %)'], ['DEM off, typical', '10.6 LSB'], ['DEM off, worst', '25.9 LSB'], ['DEM on, average', '0.45 LSB']],
      ['Real transistors differ, so nominal linearity is optimistic: without rotation the error grows to many LSB.',
       'Rotation uses every cell equally, turning a fixed error into one that averages out over cycles.',
       'The 0.45 LSB left over is systematic (neighbouring cells), not random. Coarse segment only.'])
waves('mm2', 'Mismatch: Per Cycle', [('mismatch/error_vs_coarse_code.png', 'Red: DEM off. Yellow: DEM-on spread'), ('mismatch/full_dtc_code448.png', 'Full DTC, code 448')],
      ['DEM does not reduce the error of a single cycle (5.5 LSB rms); it only removes the average error.',
       'This suits a system that averages, such as a PLL. For single-shot use, larger delay devices or calibration are needed.'])

# ---------------- summary
s = N['summary'] = new('Block-wise Summary')
table(s, 0.6, 1.45, [2.7, 6.6, 2.8], [['Block', 'Key result', 'Verdict'],
      ['Basic cells', 'inverter 17 ps; all truth tables correct', 'Verified'],
      ['Thermometer converter', 'correct codes inside tb_ENC (code 1 not exercised)', 'Verified'],
      ['Barrel rotator', 'SEL matches model, 0 errors', 'Verified'],
      ['DEM pointer', 'mod-15 update correct, cells used equally', 'Verified'],
      ['Encoder', 'glitch-free, 68 to 82 ps, 39.7 uW', 'Verified'],
      ['Coarse bank', '639.8 ps per cell', 'Meets target'],
      ['Fine bank', '10.002 ps average step, monotonic (nominal)', 'Meets target'],
      ['Delay core linearity', 'DNL +0.34, INL +0.58 LSB', 'Below 1 LSB'],
      ['Complete DTC', 'one edge per cycle, error within 5.6 ps', 'Verified'],
      ['DEM under mismatch', '10.6 to 0.45 LSB on average', 'Effective on average']], size=14, rowh=0.47)

s = N['spec'] = new('Specification vs Achieved')
table(s, 0.8, 1.45, [3.4, 6.0, 2.3], [['Target', 'Achieved at schematic level', 'Status'],
      ['10 bits, 4 coarse + 6 fine', '15 thermometer cells + 63 fine units', 'Met'],
      ['LSB 10 ps, range 10.23 ns', '10.001 ps, 10.23 ns', 'Met'],
      ['No missing codes', 'DNL min -0.04 LSB (nominal devices)', 'Met (nominal)'],
      ['40 MHz, latency one cycle', 'verified at 40 MHz', 'Met'],
      ['All 1024 codes', '16 coarse + 64 fine combined, mixed codes checked', 'Partly'],
      ['DNL/INL with and without DEM', 'nominal DNL/INL; DEM compared under mismatch', 'Partly'],
      ['Monte Carlo', '30 chips, coarse segment', 'Done'],
      ['PVT corners', 'not yet simulated', 'Pending'],
      ['Layout, DRC, LVS, post-layout', 'next phase', 'Pending']], size=14, rowh=0.47)

s = N['concl'] = new('Conclusion')
text(s, 0.7, 1.6, 6.0, 5, ['A 10-bit segmented DTC was designed at transistor level in 90 nm CMOS and verified with testbenches.',
     'Thermometer conversion, glitch-free transitions and element rotation work as intended.',
     'Delay step 10 ps over 10.23 ns, DNL and INL below 1 LSB for nominal devices.',
     'Rotation cuts the average mismatch error from about 11 LSB to 0.45 LSB.'], size=18, bullet=True)
text(s, 7.0, 1.6, 5.9, 0.5, ['Next steps'], size=18, bold=True)
text(s, 7.0, 2.2, 5.9, 4.8, ['Layout, DRC, LVS, parasitic extraction and post-layout simulation.',
     'Retune delay capacitors after extraction.', 'Process, voltage and temperature corners.',
     'Fine-bank mismatch; reduce per-cycle mismatch error.', 'Reduce the 1.5 ns fixed offset.'], size=17, bullet=True)

# ------------------------------------------------------------ order
o = old
keys = ['flow', 'tbs', 'inv', 'gates', 'seq', 'therm', 'rot', 'ptr', 'enc_wave', 'enc_res', 'cunit', 'cbank', 'fcirc', 'fres',
        'transfer', 'inl', 'dtc', 'dtc_w', 'dtc_e', 'const', 'mm1', 'mm2', 'summary', 'spec', 'concl']
order = [o[0], N['outline']] + o[1:10] + [N[k] for k in keys] + [o[10], o[11]]
lst = prs.slides._sldIdLst
ids = {prs.slides[i].slide_id: e for i, e in enumerate(list(lst))}
elems = [ids[s.slide_id] for s in order]
assert len(elems) == len(lst)
for e in list(lst): lst.remove(e)
for e in elems: lst.append(e)
for i, s in enumerate(prs.slides, 1):
    if 1 < i < len(order):
        text(s, 12.35, 7.05, 0.85, 0.35, [str(i)], size=11, color=GREY, align=PP_ALIGN.RIGHT)
prs.save(OUT)
print('saved', OUT, len(prs.slides), 'slides')
