# make_main.py -- derive build_ppt_main.py from build_ppt_sch.py:
# basic-gate slides removed, a "how it works" slide added for each main block
p = 'D:/DVD_pbl/results/cadence/ppt/'
s = open(p + 'build_ppt_sch.py', encoding='utf-8').read()

def cut(a, b, new=''):
    global s
    i, j = s.index(a), s.index(b)
    s = s[:i] + new + s[j:]

def rep(a, b):
    global s
    assert a in s, a[:60]
    s = s.replace(a, b)

EXPLAIN = r'''# ---------------- how each main block works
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

'''

ARCH = r'''
from PIL import Image as _Im
_a = _Im.open('D:/DVD_pbl/results/cadence/video/work/s03.png').convert('RGB').crop((0, 135, 1920, 1022))
_a.save(TMP + 'architecture.png')
s = N['arch'] = new('Architecture of the DTC')
_k = min(12.4 / _a.width, 5.7 / _a.height)
s.shapes.add_picture(TMP + 'architecture.png', Inches(0.45 + (12.4 - _a.width * _k) / 2), Inches(1.35), Inches(_a.width * _k), Inches(_a.height * _k))

'''
# remove the basic-gate slides and put the explanation slides in their place
cut('# ---------------- basic cells', '# ---------------- encoder blocks', EXPLAIN)
rep("keys = ['flow', 'tbs', 'inv', 'gates', 'seq', 'therm', 'rot', 'ptr', 'enc_wave', 'enc_res', 'cunit', 'cbank', 'fcirc', 'fres',",
    "keys = ['flow', 'tbs', 'w_therm', 'therm', 'w_rot', 'rot', 'w_ptr', 'ptr', 'enc_wave', 'enc_res', 'w_cbank', 'cunit', 'cbank', 'w_fbank', 'fcirc', 'fres',")
rep("'Cadence design flow and testbenches', 'Basic cells', 'Thermometer converter, rotator, pointer'",
    "'Cadence design flow and testbenches', 'Thermometer converter', 'Barrel rotator and DEM pointer'")
cut("steps = [('Basic cells'", "for i, (h, sub) in enumerate(steps):",
    "steps = [('Encoder blocks', 'THERM4, ROT15, PTR'), ('Complete encoder', '1576 transistors'), ('Delay banks', 'coarse + fine'),\n"
    "         ('Complete DTC', '2107 transistors'), ('Mismatch study', '30 chips'), ('Analysis', 'delay, DNL/INL')]\n")
rep("['tb_INV', 'two inverters, pulse input', 'delay, power'],\n      ['tb_cells', 'NAND2, NOR2, MUX2, DFFR', 'logic and delay'], ", "")
rep("['Basic cells', 'inverter 17 ps; all truth tables correct', 'Verified'],\n      ", "")
rep("# ------------------------------------------------------------ order", ARCH + "# ------------------------------------------------------------ order")
rep("order = [o[0], N['outline']] + o[1:10] +", "order = [o[0], N['outline']] + o[1:6] + [N['arch']] + o[6:10] +")
open(p + 'build_ppt_main.py', 'w', encoding='utf-8', newline='\n').write(s)
print('ok')
