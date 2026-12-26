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
     'Cadence design flow and testbenches', 'Thermometer converter', 'Barrel rotator and DEM pointer'], size=20, bullet=True)
text(s, 7.0, 1.7, 5.4, 5, ['Complete encoder', 'Coarse and fine delay banks', 'Linearity: DNL and INL', 'Complete DTC',
     'Mismatch and element rotation', 'Block summary and specification', 'Conclusion and references'], size=20, bullet=True)

s = N['flow'] = new('Cadence Design Flow')
steps = [('Encoder blocks', 'THERM4, ROT15, PTR'), ('Complete encoder', '1576 transistors'), ('Delay banks', 'coarse + fine'),
         ('Complete DTC', '2107 transistors'), ('Mismatch study', '30 chips'), ('Analysis', 'delay, DNL/INL')]
for i, (h, sub) in enumerate(steps):
    r, c = divmod(i, 3)
    x, y = 1.25 + c * 3.9, 1.9 + r * 2.0
    flowbox(s, x, y, 3.0, 1.2, h, sub)
    if c < 2: arrow(s, x + 3.25, y + 0.45, 0.4, 0.3)
    elif r == 0: arrow(s, x + 1.35, y + 1.42, 0.3, 0.38, MSO_SHAPE.DOWN_ARROW)
note(s, 'Each block was built at transistor level and verified in a testbench before the next one. Layout is the next phase.', 6.2)

s = N['tbs'] = new('Testbenches')
table(s, 0.6, 1.45, [1.9, 3.7, 3.0], [['Testbench', 'What it drives', 'What is checked'], ['tb_ENC', '10-bit patterns, 40 MHz', 'outputs vs model, glitches'],
      ['tb_CORE', 'select and fine bits as variables', 'delay of each setting'], ['tb_DTC', 'new code every cycle', 'edges and delay error'], ['tb_DTC_const', 'codes 0, 512, 1023 held', 'period and pulse width']], size=13, rowh=0.42)
pic(s, 'schematics/tb_CORE.png', 9.4, 1.45, 3.5, 1.9, 'tb_CORE', trim=True)
pic(s, 'schematics/tb_DTC.png', 9.4, 3.55, 3.5, 1.9, 'tb_DTC', trim=True)
text(s, 0.6, 5.65, 12.2, 1.4, ['Conditions: gpdk090, typical corner, VDD 1.0 V, 27 C. Delays are measured at 50 % of the supply.',
     'Outputs are compared by script with a software model or a delay table, not only by eye.'], size=15, bullet=True)

# ---------------- how each main block works
def working(key, title, steps, rows, widths, note_text):
    s = N[key] = new(title)
    text(s, 0.55, 1.45, 4, 0.4, ['How it works'], size=18, bold=True, color=BLUE)
    text(s, 0.55, 1.95, 6.0, 4.4, steps, size=16, bullet=True)
    text(s, 6.9, 1.45, 4, 0.4, ['Example'], size=18, bold=True, color=BLUE)
    table(s, 6.9, 1.95, list(widths), rows, size=14, rowh=0.45)
    note(s, note_text, 6.45)

working('w_therm', 'Thermometer: Working',
    ['Input: the coarse bits C = D[9:6], a number from 0 to 15.',
     'Output: 15 lines T[14:0] with exactly C ones.',
     'The lower three bits are first decoded into a small 7-line thermometer code t[6:0].',
     'The top bit b3 then builds the 15 lines: T[j] = b3 OR t[j], T[7] = b3, T[8+j] = b3 AND t[j].'],
    [['Step (C = 11 = 1011)', 'Value'], ['b3', '1'], ['b2 b1 b0', '011 = 3'], ['T[7:0]', 'all ones (8)'], ['T[14:8]', '0000111 (3)'], ['Total ones', '8 + 3 = 11']], (2.7, 3.1),
    'In a thermometer code every line has the same weight, which is what lets the rotator use any cell.')

working('w_rot', 'Rotator: Working',
    ['Input: T[14:0] and the 4-bit pointer P. Output: the rotated lines SEL[14:0].',
     'Four stages of 15 two-input multiplexers.',
     'Stage k shifts the whole pattern by 1, 2, 4 or 8 places if bit k of P is 1, otherwise passes it unchanged.',
     'The shift wraps around from line 14 back to line 0.'],
    [['C = 3, P = 5 (0101)', 'Lines that are 1'], ['Input T', '0, 1, 2'], ['Stage 1 (shift 1)', '1, 2, 3'], ['Stage 2 (off)', '1, 2, 3'], ['Stage 3 (shift 4)', '5, 6, 7'], ['Stage 4 (off)', '5, 6, 7']], (2.9, 2.9),
    'The count of ones stays 3, so the delay is the same; only the physical cells used are different.')

working('w_ptr', 'Pointer: Working',
    ['The pointer remembers where the last selection ended.',
     'Adders form S = P + C every cycle.',
     'If S is 15 or more, add 1 and drop the top bit, which is the same as subtracting 15.',
     'Four flip-flops store the result as the new P.',
     'The rotator uses the old P; DEM_EN = 0 forces the shift to zero.'],
    [['Cycle', 'C', 'Cells used', 'New P'], ['1', '5', '0 to 4', '5'], ['2', '7', '5 to 11', '12'], ['3', '6', '12,13,14,0,1,2', '3'], ['4', '3', '3 to 5', '6']], (1.0, 0.8, 2.7, 1.3),
    'Every cell gets its turn (data weighted averaging), so mismatch between cells averages out.')

working('w_cbank', 'Coarse Bank: Working',
    ['15 identical cells in series; the clock edge passes through all of them.',
     'Each cell has a 640 ps delay element and a multiplexer.',
     'SEL = 1: the edge goes through the delay element. SEL = 0: it bypasses it.',
     'Dummy cells at both ends give every real cell the same input edge and load.'],
    [['For C = 6', 'Value'], ['Cells selected', '6'], ['Cells bypassed', '9'], ['Added delay', '6 x 640 = 3840 ps'], ['Delay at C = 0', 'fixed offset only']], (2.7, 3.1),
    'The delay depends on how many cells are selected, not on which ones, so the rotator is free to choose.')

working('w_fbank', 'Fine Bank: Working',
    ['A step of 10 ps is smaller than one gate delay (about 17 ps), so it is made with capacitance.',
     'One weak driver makes node X fall slowly.',
     '63 identical varactor units hang on node X.',
     'Bit k of F switches 2^k units; each unit that is on adds about 10 ps.'],
    [['For F = 45 = 101101', 'Units on'], ['F5 = 1', '32'], ['F3 = 1', '8'], ['F2 = 1', '4'], ['F0 = 1', '1'], ['Total: 45 units', '+450 ps']], (2.9, 2.9),
    'Total delay = fixed offset + C x 640 ps + F x 10 ps = offset + D x 10 ps.')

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


from PIL import Image as _Im
_a = _Im.open('D:/DVD_pbl/results/cadence/video/work/s03.png').convert('RGB').crop((0, 135, 1920, 1022))
_a.save(TMP + 'architecture.png')
s = N['arch'] = new('Architecture of the DTC')
_k = min(12.4 / _a.width, 5.7 / _a.height)
s.shapes.add_picture(TMP + 'architecture.png', Inches(0.45 + (12.4 - _a.width * _k) / 2), Inches(1.35), Inches(_a.width * _k), Inches(_a.height * _k))

# ------------------------------------------------------------ order
o = old
keys = ['flow', 'tbs', 'w_therm', 'therm', 'w_rot', 'rot', 'w_ptr', 'ptr', 'enc_wave', 'enc_res', 'w_cbank', 'cunit', 'cbank', 'w_fbank', 'fcirc', 'fres',
        'transfer', 'inl', 'dtc', 'dtc_w', 'dtc_e', 'const', 'mm1', 'mm2', 'summary', 'spec', 'concl']
order = [o[0], N['outline']] + o[1:6] + [N['arch']] + o[6:10] + [N[k] for k in keys] + [o[10], o[11]]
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
