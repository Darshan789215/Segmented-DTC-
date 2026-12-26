# build_ppt.py -- final presentation: the team's RVCE deck + all Cadence design, results and layout
# usage: python build_ppt.py <original.pptx> <output.pptx>
import sys, os, copy
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from PIL import Image

SRC, OUT = sys.argv[1], sys.argv[2]
R = 'D:/DVD_pbl/results/cadence/results/'
TMP = os.environ['TEMP'] + '/dtcppt/img/'
os.makedirs(TMP, exist_ok=True)
BLUE, WHITE, INK = RGBColor(0x1F, 0x3C, 0x8F), RGBColor(255, 255, 255), RGBColor(0, 0, 0)
PALE, GREY, RED = RGBColor(0xF2, 0xF2, 0xF2), RGBColor(0x55, 0x55, 0x55), RGBColor(0xC0, 0, 0)
FONT = 'Cambria'

prs = Presentation(SRC)
old = list(prs.slides)                      # 12 original slides
tagline = [s for s in old[1].shapes if s.name == 'object 2'][0]
LAYOUT = [l for l in prs.slide_layouts if l.name == 'Title Only'][0]

# ------------------------------------------------------------ edits to the original slides
def shp(slide, name): return [s for s in slide.shapes if s.name == name][0]

def set_par(p, text):
    """replace a paragraph's text, keeping the first run's formatting"""
    runs = p.runs
    runs[0].text = text
    for r in runs[1:]:
        r._r.getparent().remove(r._r)
    for br in p._p.findall('{http://schemas.openxmlformats.org/drawingml/2006/main}br'):
        p._p.remove(br)

def replace_in(shape, a, b):
    done = False
    for p in shape.text_frame.paragraphs:
        t = ''.join(r.text for r in p.runs)
        if a in t:
            for r in p.runs:
                if a in r.text:
                    r.text = r.text.replace(a, b); done = True; break
            else:
                set_par(p, t.replace(a, b)); done = True
    assert done, a

def box_text(shape, head, sub):
    ps = shape.text_frame.paragraphs
    if len(ps) >= 2:
        set_par(ps[0], head); set_par(ps[1], sub)
        for p in ps[2:]: p._p.getparent().remove(p._p)
    else:                                   # one paragraph with a line break: rebuild
        tf = shape.text_frame
        r0 = ps[0].runs[0]; size, color = r0.font.size, None
        try: color = r0.font.color.rgb
        except AttributeError: pass
        tf.clear(); tf.word_wrap = True
        for i, (t, b, s) in enumerate(((head, True, size), (sub, False, Pt(12.5)))):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = PP_ALIGN.CENTER
            r = p.add_run(); r.text = t; r.font.name = FONT; r.font.size = s; r.font.bold = b
            r.font.color.rgb = color if color is not None else WHITE

replace_in(shp(old[1], 'object 4'), 'binary-weighted stages of 10 to 320 ps', 'binary-weighted groups of 10 to 320 ps')
replace_in(shp(old[4], 'object 4'), '45 nm', '90 nm (gpdk090)')
replace_in(shp(old[8], 'object 7'), 'DNL and INL still need to be quantified.', 'DNL and INL are quantified in the Cadence results that follow.')
box_text(shp(old[5], 'object 6'), 'Input code', 'D[9:0]')
box_text(shp(old[5], 'object 22'), 'Coarse select', '15 flip-flops, SEL[14:0]')
box_text(shp(old[5], 'object 39'), 'Fine bank', '63 varactor units, 10 ps/LSB')
tf = shp(old[5], 'object 23').text_frame
set_par(tf.paragraphs[0], 'DEM pointer: P = (P + C) mod 15')
for p in tf.paragraphs[1:]: p._p.getparent().remove(p._p)
replace_in(shp(old[6], 'object 5'), 'one-hot pointer', 'pointer P')
tbl = [s for s in old[6].shapes if s.has_table and s.name == 'object 6'][0].table
set_par(tbl.cell(0, 0).text_frame.paragraphs[0], 'Pointer P')
rule = shp(old[6], 'object 7').text_frame.paragraphs[0]
rule.runs[0].text = 'Rule: '
rule.runs[1].text = 'R[i] = T[(i - P) mod 15], a 4-stage barrel rotator; P advances by C every cycle.'
for r in rule.runs[2:]: r._r.getparent().remove(r._r)
tools = shp(old[9], 'object 4').text_frame
names = ['Cadence Virtuoso (schematic and layout editors)', 'Spectre simulator, run through ADE L / OCEAN',
         'Assura DRC, LVS and RC extraction (RCX)', 'Cadence XStream (GDSII), gpdk090 90 nm PDK', 'MATLAB (behavioural model)']
for p, t in zip(tools.paragraphs, names): set_par(p, t)
old[7].shapes.title.text_frame.paragraphs[0].runs[0].text = 'MATLAB: Output Clock'
for r in old[7].shapes.title.text_frame.paragraphs[0].runs[1:]: r._r.getparent().remove(r._r)
set_par(old[8].shapes.title.text_frame.paragraphs[0], 'MATLAB: Transfer')

# ------------------------------------------------------------ helpers for new slides
def new(title):
    s = prs.slides.add_slide(LAYOUT)
    s.shapes.title.text = title
    s.shapes._spTree.append(copy.deepcopy(tagline._element))
    return s

def text(s, x, y, w, h, items, size=16, bold=False, color=INK, align=PP_ALIGN.LEFT, bullet=False):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    for i, t in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align; p.space_after = Pt(7)
        r = p.add_run(); r.text = ('\u2022  ' if bullet else '') + t
        r.font.name = FONT; r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = color
    return tb

def table(s, x, y, widths, rows, size=13, rowh=0.36):
    g = s.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(sum(widths)), Inches(rowh * len(rows)))
    t = g.table
    for j, w in enumerate(widths): t.columns[j].width = Inches(w)
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            c = t.cell(i, j); c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.margin_left = c.margin_right = Inches(0.07); c.margin_top = c.margin_bottom = Inches(0.02)
            c.fill.solid(); c.fill.fore_color.rgb = BLUE if i == 0 else (PALE if j == 0 else WHITE)
            p = c.text_frame.paragraphs[0]; r = p.add_run(); r.text = str(v)
            r.font.name = FONT; r.font.size = Pt(size); r.font.bold = (i == 0)
            r.font.color.rgb = WHITE if i == 0 else INK
    return g

def crop(path):
    """tidy a Cadence screenshot: schematics lose the grid dots and are thickened, plots lose the
    expression header, layouts are trimmed to their content"""
    from PIL import ImageFilter, ImageChops
    im = Image.open(path).convert('RGB')
    folder = os.path.basename(os.path.dirname(path))
    name = os.path.basename(path)
    if folder == 'blocks':
        r, g, bl = im.split()
        sat = ImageChops.subtract(ImageChops.lighter(ImageChops.lighter(r, g), bl),
                                  ImageChops.darker(ImageChops.darker(r, g), bl))
        mask = sat.point(lambda v: 255 if v > 50 else 0)
        im = Image.composite(im, Image.new('RGB', im.size, (0, 0, 0)), mask)
        bb = im.convert('L').point(lambda v: 255 if v > 20 else 0).getbbox()
        im = im.crop((max(bb[0] - 12, 0), max(bb[1] - 12, 0), min(bb[2] + 12, im.width), min(bb[3] + 12, im.height)))
        im = im.filter(ImageFilter.MaxFilter(3))
    else:
        px = im.load()
        top = 0
        while top < im.height - 1 and sum(px[1, top]) > 200:      # white header band
            top += 1
        if top:
            im = im.crop((0, top, im.width, im.height))
        if folder in ('layout', 'inv_layout') and not name.startswith(('core', 'post', 'wave')):
            bb = im.convert('L').point(lambda v: 255 if v > 40 else 0).getbbox()
            im = im.crop((max(bb[0] - 6, 0), max(bb[1] - 6, 0), min(bb[2] + 6, im.width), min(bb[3] + 6, im.height)))
    out = TMP + folder + '_' + name
    im.save(out); return out

def pic(s, path, x, y, w, h, cap=None, trim=False):
    p = crop(R + path) if (trim or path.startswith(('bank/', 'layout/core', 'dtc/error', 'dtc_post_layout/error', 'mismatch/inl', 'mismatch/error', 'mismatch/full_dtc_code'))) else R + path
    im = Image.open(p)
    ch = 0.34 if cap else 0
    k = min(w / im.width, (h - ch) / im.height)
    pw, ph = im.width * k, im.height * k
    s.shapes.add_picture(p, Inches(x + (w - pw) / 2), Inches(y), Inches(pw), Inches(ph))
    if cap: text(s, x, y + ph + 0.02, w, ch, [cap], size=12, color=GREY, align=PP_ALIGN.CENTER)

def note(s, t, y=6.65):
    text(s, 0.55, y, 12.2, 0.6, [t], size=15, bold=True)

def flowbox(s, x, y, w, h, head, sub=''):
    b = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    b.fill.solid(); b.fill.fore_color.rgb = BLUE; b.line.fill.background(); b.shadow.inherit = False
    tf = b.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.06)
    for i, (t, sz, bd) in enumerate(((head, 15, True), (sub, 12, False))):
        if not t: continue
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = t; r.font.name = FONT; r.font.size = Pt(sz); r.font.bold = bd; r.font.color.rgb = WHITE

def arrow(s, x, y, w=0.34, h=0.3, shape=MSO_SHAPE.RIGHT_ARROW):
    a = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    a.fill.solid(); a.fill.fore_color.rgb = RED; a.line.fill.background(); a.shadow.inherit = False

N = {}
# ------------------------------------------------------------ outline
s = N['outline'] = new('Outline')
text(s, 1.2, 1.7, 5.4, 5, ['Introduction and literature review', 'Objectives and methodology', 'Encoder and element rotation',
     'MATLAB behavioural model', 'Cadence design flow', 'Basic cells', 'Encoder results', 'Delay circuits'], size=20, bullet=True)
text(s, 7.0, 1.7, 5.4, 5, ['Delay bank results', 'Complete DTC results', 'Mismatch study', 'Schematics and layout',
     'Post-layout results', 'GDSII', 'Specification compliance', 'Conclusion and references'], size=20, bullet=True)

# ------------------------------------------------------------ flow
s = N['flow'] = new('Cadence Design Flow')
steps = [('Basic cells', 'INV, NAND, NOR, MUX, DFF'), ('Encoder', 'thermometer, DEM'), ('Delay banks', 'coarse + fine'), ('Complete DTC', '2107 transistors'),
         ('Mismatch study', 'Monte Carlo'), ('Wired schematics', '30 cells and benches'), ('Layout', 'cells to full DTC'), ('DRC and LVS', 'Assura'),
         ('RC extraction', 'RCX'), ('Retune sizes', 'post-layout'), ('Post-layout sim', 'complete DTC'), ('GDSII', 'XStream')]
for i, (h, sub) in enumerate(steps):
    r, c = divmod(i, 4)
    x, y = 0.75 + c * 3.1, 1.65 + r * 1.65
    flowbox(s, x, y, 2.5, 1.05, h, sub)
    if c < 3: arrow(s, x + 2.63, y + 0.37)
    elif r < 2: arrow(s, x + 1.1, y + 1.17, 0.3, 0.36, MSO_SHAPE.DOWN_ARROW)
note(s, 'Rows run left to right. Every schematic, testbench and layout was generated by SKILL scripts and verified before the next step.')

# ------------------------------------------------------------ basic cells
s = N['cells_sch'] = new('Basic Cells: Schematics')
pic(s, 'blocks/INV.png', 0.5, 1.45, 4.0, 4.9, 'Inverter', trim=True)
pic(s, 'blocks/SKN.png', 4.65, 1.45, 4.0, 4.9, 'SKN: slow falling output', trim=True)
pic(s, 'blocks/SKP.png', 8.8, 1.45, 4.0, 4.9, 'SKP: slow rising output', trim=True)
note(s, 'Library: INV, NAND2, NOR2, TG, MUX2, DFFR, XOR2, half and full adder, built from nmos1v / pmos1v transistors.')

s = N['inv'] = new('Inverter Results')
pic(s, 'inv/waveforms.png', 0.5, 1.45, 7.4, 5.4, 'tb_INV: in, n1, out')
table(s, 8.3, 1.7, [2.7, 1.8], [['Measurement', 'Result'], ['tpHL', '16.46 ps'], ['tpLH', '17.80 ps'], ['Average delay', '17.13 ps'], ['Power (2 inverters)', '1.52 uW']], size=15, rowh=0.45)
text(s, 8.3, 4.3, 4.5, 2, ['Conditions: gpdk090, typical corner, VDD 1.0 V, 27 C.', 'The same cell was used to prove the layout flow.'], size=15)

s = N['gates'] = new('NAND2 and NOR2 Results')
pic(s, 'cells/NAND2/waveforms.png', 0.45, 1.45, 6.1, 4.6, 'NAND2: low only when a = b = 1')
pic(s, 'cells/NOR2/waveforms.png', 6.8, 1.45, 6.1, 4.6, 'NOR2: high only when a = b = 0')
table(s, 3.2, 6.15, [2.2, 2.4, 2.4], [['Cell', 'Falling', 'Rising'], ['NAND2', '15.5 ps', '20.6 ps'], ['NOR2', '27.1 ps', '24.0 ps']], size=13, rowh=0.34)

s = N['seq'] = new('MUX2 and Flip-Flop Results')
pic(s, 'cells/MUX2/waveforms.png', 0.45, 1.45, 6.1, 4.6, 'MUX2: y = b when s = 1, else a')
pic(s, 'cells/DFFR/waveforms.png', 6.8, 1.45, 6.1, 4.6, 'DFFR: q takes d at the rising clock; 0 while reset')
table(s, 3.2, 6.15, [2.8, 2.0, 2.0], [['Path', 'Rising', 'Falling'], ['MUX2 D0 to Y', '40.5 ps', '42.5 ps'], ['DFFR CLK to Q', '87.8 ps', '73.6 ps']], size=13, rowh=0.34)

# ------------------------------------------------------------ encoder
s = N['enc_arch'] = new('Encoder Architecture')
pic(s, 'blocks/ENC.png', 0.45, 1.45, 6.2, 3.6, 'ENC top-level schematic', trim=True)
table(s, 6.9, 1.55, [1.6, 4.4], [['Block', 'Function'], ['THERM4', '4-bit binary to 15 thermometer lines'], ['ROT15', 'barrel rotator, 4 stages, 60 MUX2'],
      ['PTR', 'pointer P = (P + C) mod 15, adders + 4 DFF'], ['DEM_EN', 'switches rotation off for comparison'], ['Registers', '15 select + 6 fine flip-flops']], size=13, rowh=0.42)
table(s, 1.6, 5.3, [1.2, 1.2, 1.9, 2.6, 1.2, 1.9], [['Cycle', 'C', 'P before', 'Cells used', 'P + C', 'P after'], ['1', '5', '0', '0 to 4', '5', '5'],
      ['2', '7', '5', '5 to 11', '12', '12'], ['3', '6', '12', '12,13,14,0,1,2', '18', '3']], size=13, rowh=0.34)
text(s, 6.9, 4.35, 6, 0.7, ['Example of the pointer (below): every cell gets used equally often.'], size=14)

s = N['enc_wave'] = new('Encoder Simulation')
pic(s, 'enc/inputs_pointer.png', 0.45, 1.45, 6.1, 4.6, 'Clock, DEM enable, coarse bits, pointer')
pic(s, 'enc/sel_outputs.png', 6.8, 1.45, 6.1, 4.6, 'SEL<14:0>; DEM off after 1 us')
note(s, 'With DEM on all 15 select lines are active; with DEM off the low cells are on far more often than the high ones.', 6.35)

s = N['enc_res'] = new('Encoder Verification')
table(s, 2.2, 1.7, [5.6, 3.4], [['Check (1576 transistors)', 'Result'], ['SEL vs software model, 60 updates', '0 errors'], ['Fine bits and pointer', '0 errors'],
      ['Glitch check: 411 intended transitions', '0 extra crossings'], ['Cell use, DEM on (40 updates)', 'each cell 24 times'], ['Cell use, DEM off (20 updates)', '19 down to 2 times'],
      ['CLK to SEL delay', '68.3 to 82.3 ps'], ['Average supply power', '39.7 uW']], size=16, rowh=0.5)
note(s, 'All 21 controls come directly from flip-flops, so they change together on one clock edge (glitch-free).')

# ------------------------------------------------------------ delay circuits
s = N['delay'] = new('Coarse Delay Circuit')
pic(s, 'blocks/DEL.png', 0.45, 1.45, 4.2, 3.2, 'DEL: SKN + MCAP, SKP + MCAP', trim=True)
pic(s, 'blocks/CUNIT.png', 4.8, 1.45, 4.2, 3.2, 'CUNIT: DEL + bypass MUX2', trim=True)
pic(s, 'blocks/MCAP.png', 9.15, 1.45, 3.7, 3.2, 'MCAP: MOS load capacitor', trim=True)
text(s, 0.55, 4.9, 12.2, 2.2, [
    'Skewed inverters delay only the rising edge; the falling edge resets the line quickly.',
    'MOS capacitors (NMOS to VSS, PMOS to VDD) load each stage: delay is proportional to C x V / I.',
    'CUNIT: SEL = 1 sends the edge through the 640 ps element, SEL = 0 bypasses it.',
    'Coarse bank: 15 CUNIT in series, plus 2 dummy cells in front and 1 behind so every cell sees the same surroundings.'], size=16, bullet=True)

s = N['fine'] = new('Fine Delay Circuit')
pic(s, 'blocks/FUNIT.png', 0.45, 1.45, 4.2, 3.6, 'FUNIT: control inverter + varactor', trim=True)
pic(s, 'blocks/FBANK.png', 4.8, 1.45, 4.2, 3.6, 'FBANK: 63 units on node X', trim=True)
table(s, 9.15, 1.6, [1.0, 1.4, 1.3], [['Bit', 'Units', 'Delay'], ['F0', '1', '10 ps'], ['F1', '2', '20 ps'], ['F2', '4', '40 ps'], ['F3', '8', '80 ps'], ['F4', '16', '160 ps'], ['F5', '32', '320 ps']], size=14, rowh=0.4)
text(s, 0.55, 5.35, 12.2, 1.8, [
    'The weak NMOS of a skewed inverter makes node X fall slowly, so a small capacitance gives a small, controlled delay.',
    'A bit set to 1 grounds the varactor source/drain, forming a channel and adding capacitance (about 10 ps per unit).',
    '63 identical units: monotonic in nominal simulation; fine-bank mismatch was not simulated.'], size=16, bullet=True)

# ------------------------------------------------------------ bank results
s = N['bank_w'] = new('Delay Bank Waveforms')
pic(s, 'bank/coarse_waveforms.png', 0.45, 1.45, 6.1, 4.6, '0 to 15 coarse cells: 640 ps steps')
pic(s, 'bank/fine_waveforms.png', 6.8, 1.45, 6.1, 4.6, 'Fine codes 0, 9, 18 ... 63')
note(s, 'Only the rising edges spread out; the falling edges stay bunched because the line resets quickly.', 6.35)

s = N['bank_t'] = new('Delay vs Code (Schematic)')
pic(s, 'bank/delay_vs_code.png', 0.45, 1.45, 7.4, 5.4, 'Delay (ps) vs code; k = x1000')
table(s, 8.1, 1.7, [2.7, 2.2], [['Measurement', 'Result'], ['Delay at code 0', '1544.3 ps'], ['Delay at code 1023', '11775.1 ps'], ['Average LSB', '10.001 ps'],
      ['Coarse unit', '639.8 ps'], ['Fine step', '9.89 to 10.19 ps'], ['Non-monotonic steps', '0']], size=14, rowh=0.44)
text(s, 8.1, 4.95, 4.9, 1.8, ['16 coarse and 64 fine settings were simulated; the 1024-code table is their sum. Five mixed codes agree within 0.04 ps.'], size=14)

s = N['bank_l'] = new('DNL and INL (Schematic)')
pic(s, 'bank/dnl.png', 0.45, 1.45, 6.1, 4.6, 'DNL: -0.04 / +0.34 LSB')
pic(s, 'bank/inl.png', 6.8, 1.45, 6.1, 4.6, 'INL: -0.01 / +0.58 LSB')
note(s, 'Axis "m" means /1000 (600 m = 0.6 LSB). The DNL peak is at code 63 to 64, the first coarse cell. Nominal devices.', 6.35)

# ------------------------------------------------------------ complete DTC
s = N['dtc'] = new('Complete DTC')
pic(s, 'blocks/DTC.png', 0.45, 1.45, 12.4, 3.0, 'DTC top level: ENC, DTC_CORE and three feedback inverters', trim=True)
for i, (h, sub) in enumerate([('REF rises', 'edge enters the line'), ('OUT rises', 'after offset + D x 10 ps'), ('OUT falls', 'line is now empty'), ('Registers update', 'new SEL and F'), ('Next REF', 'uses the new code')]):
    flowbox(s, 0.6 + i * 2.55, 4.75, 2.1, 1.0, h, sub)
    if i < 4: arrow(s, 0.6 + i * 2.55 + 2.14, 5.1)
note(s, 'The encoder is clocked by the falling edge of OUT, so cells are never switched while an edge is in the line. Latency: one cycle.', 6.2)

s = N['dtc_w'] = new('Complete DTC: 40 Cycles')
pic(s, 'dtc/overview.png', 0.45, 1.45, 6.1, 4.6, '40 MHz, new code every cycle')
pic(s, 'dtc/zoom_first_cycles.png', 6.8, 1.45, 6.1, 4.6, 'First cycles: later edge, narrower pulse')
note(s, 'Exactly one output pulse for every reference pulse: no extra or missing edges.', 6.35)

s = N['dtc_e'] = new('Complete DTC: Accuracy')
pic(s, 'dtc/error_per_cycle.png', 0.45, 1.45, 7.4, 5.4, 'Measured minus expected delay (ps) per cycle')
table(s, 8.1, 1.7, [2.8, 2.1], [['Check', 'Result'], ['Max error, DEM off', '2.87 ps (0.29 LSB)'], ['Max error, DEM on', '5.59 ps (0.56 LSB)'], ['Longest reset delay', '2570.8 ps'],
      ['Shortest pulse', '3341 ps'], ['Supply power', '71.7 uW'], ['Transistors', '2107']], size=14, rowh=0.46)
text(s, 8.1, 5.15, 4.9, 1.6, ['The extra DEM-on error is systematic: a selected neighbour changes a cell delay by about 4 ps.'], size=14)

s = N['const'] = new('Constant Code Test')
pic(s, 'dtc_const/waveforms.png', 0.45, 1.45, 7.4, 5.4, 'Codes 0, 512, 1023 held for six cycles each')
table(s, 8.1, 1.7, [1.0, 2.2, 1.7], [['Code', 'Delay', 'Pulse width'], ['0', '1554.12 ps', '12.21 ns'], ['512', '6677 to 6681 ps', '7.78 ns'], ['1023', '11787.47 ps', '3.33 ns']], size=14, rowh=0.46)
text(s, 8.1, 3.9, 4.9, 2.8, ['The output period stays 25.000 ns: only the position of the rising edge moves.',
     'One period is longer when the code changes, by the delay difference.', 'At 512 rotation changes the cells used, giving about 4 ps variation.'], size=14, bullet=True)

# ------------------------------------------------------------ mismatch
s = N['mm1'] = new('Mismatch: Effect of DEM')
pic(s, 'mismatch/inl_dem_off_vs_on.png', 0.45, 1.45, 7.4, 5.4, 'INL (LSB) vs coarse code: DEM off per chip, DEM-on average')
table(s, 8.1, 1.7, [3.0, 1.9], [['Monte Carlo, 30 chips', 'Result'], ['Unit cell sigma', '35.5 ps (5.5 %)'], ['DEM off, max INL (typical)', '10.6 LSB'], ['DEM off, worst chip', '25.9 LSB'],
      ['DEM on, time-averaged', '0.45 LSB'], ['DEM on, per cycle (rms)', '5.5 LSB']], size=14, rowh=0.46)
text(s, 8.1, 4.7, 4.9, 2.1, ['PDK mismatch models on every transistor, coarse segment, before layout.', 'DEM removes the static error on average, not in a single cycle.'], size=14, bullet=True)

s = N['mm2'] = new('Mismatch: Per Cycle')
pic(s, 'mismatch/error_vs_coarse_code.png', 0.45, 1.45, 6.1, 4.6, 'Red: DEM-off error. Yellow: DEM-on spread')
pic(s, 'mismatch/full_dtc_code448.png', 6.8, 1.45, 6.1, 4.6, 'Full DTC, code 448: DEM off, then on')
note(s, 'Code 448: -4.43 LSB every cycle with DEM off; with DEM on it swings from -4.4 to +7.7 LSB and averages 0.39 LSB.', 6.35)

# ------------------------------------------------------------ schematics gallery
s = N['gallery'] = new('Block Schematics')
g = [('THERM4', 'Thermometer'), ('ROT15', 'Rotator'), ('PTR', 'Pointer'), ('DFFR', 'Flip-flop'), ('CBANK', 'Coarse bank'), ('DTC_CORE', 'Delay core'), ('MUX2', 'Multiplexer'), ('XOR2', 'XOR')]
for i, (c, cap) in enumerate(g):
    r, k = divmod(i, 4)
    pic(s, 'blocks/%s.png' % c, 0.45 + k * 3.15, 1.45 + r * 2.55, 3.0, 2.45, cap, trim=True)
note(s, 'All 30 schematics (24 cells, 6 testbenches) were redrawn with real wires; netlists before and after are identical.')

# ------------------------------------------------------------ layout
s = N['inv_lay'] = new('Layout Flow: Inverter')
pic(s, 'inv_layout/layout.png', 0.45, 1.45, 3.6, 4.9, 'INV layout, 1.30 x 3.58 um', trim=True)
pic(s, 'inv_layout/waveforms_post_layout.png', 4.2, 1.45, 5.2, 4.9, 'Post-layout simulation')
table(s, 9.55, 1.6, [1.6, 1.8], [['Step', 'Result'], ['DRC', '0 errors'], ['LVS', 'match'], ['Extraction', '13 R, 10 C'], ['Delay before', '17.13 ps'], ['Delay after', '17.70 ps']], size=14, rowh=0.44)

s = N['cell_lay'] = new('Cell Layouts')
pic(s, 'layout/CUNIT_layout.png', 0.45, 1.45, 8.2, 2.7, 'CUNIT (coarse unit), 15.16 x 3.58 um', trim=True)
pic(s, 'layout/DFFR_layout.png', 0.45, 4.3, 8.2, 2.7, 'DFFR flip-flop, 18.9 x 3.58 um', trim=True)
pic(s, 'layout/FUNIT_layout.png', 8.8, 1.45, 2.0, 2.8, 'FUNIT', trim=True)
pic(s, 'layout/NOR2_layout.png', 10.9, 1.45, 2.0, 2.8, 'NOR2', trim=True)
text(s, 8.9, 4.5, 4.0, 2.4, ['Standard-cell row: shared VDD / VSS rails, NMOS below, PMOS above.', 'Nets routed with Metal2 and Metal3.', 'All on the 5 nm grid.'], size=14, bullet=True)

s = N['block_lay'] = new('Block Layouts')
pic(s, 'layout/CBANK_first2cells.png', 0.45, 1.4, 6.1, 1.9, 'Coarse bank (first cells)', trim=True)
pic(s, 'layout/FBANK_start.png', 6.8, 1.4, 6.1, 1.9, 'Fine bank (first units)', trim=True)
pic(s, 'layout/ENC_start.png', 0.45, 3.4, 6.1, 2.5, 'Encoder with routing channel (detail)', trim=True)
pic(s, 'layout/DTC_full.png', 6.8, 3.9, 6.1, 1.2, 'Complete DTC, 1639 x 34 um', trim=True)
table(s, 0.7, 6.05, [1.8, 2.0, 2.0, 2.0, 2.0, 2.0], [['Cell', 'CBANK', 'FBANK', 'DTC_CORE', 'ENC', 'DTC'], ['Size (um)', '272.9 x 3.6', '182 x 3.6', '454.9 x 3.6', '1179 x 25', '1639 x 34'],
      ['DRC / LVS', '0 / match', '0 / match', '0 / match', '0 / match', '0 / match']], size=13, rowh=0.34)

s = N['retune'] = new('Post-Layout Retuning')
table(s, 1.2, 1.7, [3.9, 2.4, 2.4, 2.2], [['Step', 'MCAP W x L (nm)', 'Varactor W x L (nm)', 'Coarse unit'], ['First layout', '335 x 500', '165 x 200', '740.9 ps'],
      ['Retuned, unit cells extracted', '245 x 500', '175 x 190', '637.2 ps'], ['Final, whole core extracted', '245 x 500', '155 x 215', '637.1 ps']], size=15, rowh=0.55)
text(s, 1.0, 4.4, 11.3, 2.6, ['Wiring capacitance raised the coarse unit by about 16 % in the first layout.',
     'Schematic and layout sizes were changed together, then DRC, LVS and extraction repeated.',
     'Final ratio of coarse unit to fine step: 63.94 (ideal 64); LSB 9.956 ps (0.4 % gain error from the 5 nm grid).',
     'Because of this, today\'s schematic-only simulation runs fast (about 8.5 ps per step); use av_extracted for 10 ps.'], size=17, bullet=True)

s = N['core1'] = new('Extracted Core: Transfer')
pic(s, 'layout/core_delay_vs_code.png', 0.45, 1.45, 7.4, 5.4, 'DTC_CORE with all wiring: delay vs code')
table(s, 8.1, 1.7, [2.7, 2.2], [['6324 R + 3772 C', 'Result'], ['Delay at code 0', '2892.19 ps'], ['Delay at code 1023', '13076.64 ps'], ['LSB', '9.956 ps'],
      ['Coarse unit', '637.12 ps'], ['Fine step', '9.964 ps'], ['Monotonic', 'yes (nominal)']], size=14, rowh=0.46)

s = N['core2'] = new('Extracted Core: DNL, INL')
pic(s, 'layout/core_dnl.png', 0.45, 1.45, 6.1, 4.6, 'DNL: -0.080 / +0.219 LSB')
pic(s, 'layout/core_inl.png', 6.8, 1.45, 6.1, 4.6, 'INL: -0.052 / +0.359 LSB')
note(s, 'After layout and retuning the linearity is as good as or better than the schematic (axis "m" = /1000).', 6.35)

s = N['post_w'] = new('Post-Layout Waveforms')
pic(s, 'dtc_post_layout/overview.png', 0.45, 1.45, 6.1, 4.6, 'Whole DTC extracted, 40 cycles')
pic(s, 'dtc_post_layout/zoom_first_cycles.png', 6.8, 1.45, 6.1, 4.6, 'Reference and delayed output')
note(s, 'Extraction of the complete DTC: 23986 resistors and 16173 capacitors. One output edge per reference edge.', 6.35)

s = N['post_e'] = new('Post-Layout DTC Results')
pic(s, 'dtc_post_layout/error_per_cycle.png', 0.45, 1.45, 6.4, 5.2, 'Error per cycle (ps), offset removed')
table(s, 7.1, 1.7, [2.3, 1.8, 1.8], [['Result', 'Post-layout', 'Schematic'], ['Output edges', '40 / 40', 'one per edge'], ['Max error, DEM on', '7.20 ps', '5.59 ps'], ['Max error, DEM off', '4.30 ps', '2.87 ps'],
      ['Offset vs table', '+105.7 ps', '+6.5 ps'], ['Shortest pulse', '2368.5 ps', '3341 ps'], ['Supply power', '183.7 uW', '71.7 uW']], size=14, rowh=0.46)
text(s, 7.1, 5.15, 5.8, 1.6, ['All errors stay below one LSB. The fixed offset comes from top-level wiring and does not affect linearity.'], size=15)

s = N['gds'] = new('GDSII Export')
table(s, 2.4, 1.7, [3.0, 4.0, 1.6], [['File', 'Content', 'Size'], ['DTC.gds', 'complete DTC (top cell)', '940 KB'], ['DTC_CORE.gds', 'coarse + fine banks', '141 KB'], ['ENC.gds', 'encoder', '803 KB'],
      ['CBANK.gds, FBANK.gds', 'delay banks', '24, 117 KB'], ['CUNIT, FUNIT, INV .gds', 'unit cells', '18, 8, 6 KB']], size=15, rowh=0.48)
text(s, 1.5, 5.1, 10.5, 1.8, ['Streamed out with Cadence XStream and the gpdk090 layer map: 0 errors.',
     'Round-trip check: DTC.gds read back into Cadence, DRC 0 errors and LVS match.'], size=17, bullet=True)

# ------------------------------------------------------------ compliance and conclusion
s = N['spec'] = new('Specification vs Achieved')
table(s, 0.8, 1.5, [3.2, 6.2, 2.3], [['Target', 'Achieved', 'Status'],
      ['10 bits, 4 coarse + 6 fine', '15 thermometer cells + 63 fine units', 'Met'],
      ['LSB 10 ps', '10.001 ps schematic; 9.956 ps extracted core', 'Met'],
      ['Range 10.23 ns', '10.23 ns schematic; 10.18 ns extracted core', 'Met (-0.4 %)'],
      ['No missing codes', 'DNL min -0.04 / -0.08 LSB, nominal devices', 'Met (nominal)'],
      ['40 MHz update, 1-cycle latency', 'verified at 40 MHz; code applies next edge', 'Met'],
      ['All 1024 codes', '80 simulated settings combined; mixed codes checked', 'Partly'],
      ['DNL/INL with and without DEM', 'nominal DNL/INL; DEM compared under mismatch (coarse)', 'Partly'],
      ['Monte Carlo', '30 chips, pre-layout', 'Done'],
      ['PVT corners', 'not simulated', 'Not done'],
      ['Layout, DRC, LVS, post-layout', 'complete DTC', 'Done']], size=14, rowh=0.45)

s = N['concl'] = new('Conclusion')
text(s, 0.7, 1.6, 6.0, 5, ['A 10-bit segmented DTC was designed and verified at transistor level in 90 nm CMOS.',
     'Thermometer encoding, glitch-free updates and pointer-based rotation work.',
     'Complete layout is DRC clean and LVS matched; the extracted DTC keeps errors below 1 LSB.',
     'DEM reduces average mismatch error from about 11 LSB to 0.45 LSB.'], size=18, bullet=True)
text(s, 7.0, 1.6, 5.9, 0.5, ['Limitations and future work'], size=18, bold=True)
text(s, 7.0, 2.2, 5.9, 4.8, ['Simulate process, voltage and temperature corners.',
     'Larger delay devices or calibration to cut per-cycle mismatch error.',
     'Mismatch of the fine bank and after layout.',
     'Reduce the fixed offset (1.5 ns schematic, 2.9 ns post-layout), set mainly by the series multiplexers.',
     'Reduce power added by top-level wiring.'], size=17, bullet=True)

# ------------------------------------------------------------ order
o = old
order = [o[0], N['outline'], o[1], o[2], o[3], o[4], o[5], o[6], o[7], o[8], o[9], N['flow'], N['cells_sch'], N['inv'], N['gates'], N['seq'],
         N['enc_arch'], N['enc_wave'], N['enc_res'], N['delay'], N['fine'], N['bank_w'], N['bank_t'], N['bank_l'], N['dtc'], N['dtc_w'], N['dtc_e'],
         N['const'], N['mm1'], N['mm2'], N['gallery'], N['inv_lay'], N['cell_lay'], N['block_lay'], N['retune'], N['core1'], N['core2'],
         N['post_w'], N['post_e'], N['gds'], N['spec'], N['concl'], o[10], o[11]]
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
