# upd_results2.py -- add encoder / full-DTC layout results to measurements.txt and README.md
base = 'D:/DVD_pbl/results/cadence/results'
p = base + '/layout/measurements.txt'; s = open(p).read()
rep = [
("Layout of the DTC delay path (unit cells, banks, DTC_CORE) --", "Layout of the complete DTC (encoder, unit cells, banks, DTC_CORE, top level) --"),
("""  DTC_CORE CBANK + FBANK                  454.9 x 3.58    0 errors   match
""", """  DTC_CORE CBANK + FBANK                  454.9 x 3.58    0 errors   match
  NAND2   series NMOS 480n, PMOS 480n     3.15 x 3.58     0 errors   match
  NOR2    NMOS 240n, series PMOS 960n     3.15 x 3.58     0 errors   match
  XOR2    4 NAND2                         10.8 x 3.58     0 errors   match
  DFFR    4 INV + 4 TG + 2 NAND2          18.9 x 3.58     0 errors   match
  ENC     651 gates (flattened), one row  1178.7 x 25.0   0 errors   match
  DTC     ENC + 3 INV + DTC_CORE          1639.1 x 33.9   0 errors   match
  (ENC and DTC rows carry a Metal3 routing channel above and below the cell row.)
"""),
("""Not covered: the encoder (ENC) and the DTC top level are not laid out, so there is no post-layout
simulation of the complete DTC; mismatch and corners were not rerun post-layout.""",
"""COMPLETE DTC, POST-LAYOUT (whole DTC extracted: 23986 R + 16173 C), tb_DTC 40 cycles at 40 MHz:
  see results/dtc_post_layout/measurements.txt
  output edges          : 40 rising, 40 falling = one per reference edge, no extra or missing edge
  max error, DEM on     : 7.20 ps = 0.72 LSB   (schematic 5.59 ps)
  max error, DEM off    : 4.30 ps = 0.43 LSB   (schematic 2.87 ps)
  offset vs core table  : +105.7 ps (top-level wiring, mostly the OUT line over the core)
  longest reset delay   : 3004.9 ps, shortest output pulse 2368.5 ps
  average supply power  : 183.65 uW (schematic 71.66 uW)

Not covered: mismatch and process corners were not rerun post-layout."""),
]
for a, b in rep:
    assert a in s, a[:60]
    s = s.replace(a, b)
open(p, 'w', newline='\n').write(s)

p = base + '/README.md'; s = open(p).read()
a = "Not laid out: the encoder and the DTC top level.\n"
b = """Encoder and top level: NAND2, NOR2, XOR2, DFFR, ENC (651 gates, flattened from the schematic
by flatten.py) and the complete DTC (ENC + 3 INV + DTC_CORE instance, 1639 x 34 um) laid out;
DRC 0 errors and LVS match for every cell. The whole DTC was extracted (23986 R + 16173 C) and
simulated: see dtc_post_layout/.
"""
assert a in s; s = s.replace(a, b)
a = "## inv_layout/"
b = """## dtc_post_layout/ -- complete DTC after layout (tb_DTC, whole DTC extracted)
Same 40-cycle test as dtc/ (new code every cycle, DEM on then off), on the extracted DTC.

| Result | Post-layout | Schematic (dtc/) |
|---|---|---|
| Output edges | one per reference edge (40 / 40) | one per reference edge |
| Max error, DEM on | 7.20 ps (0.72 LSB) | 5.59 ps |
| Max error, DEM off | 4.30 ps (0.43 LSB) | 2.87 ps |
| Offset vs delay table | +105.7 ps (top-level wiring) | +6.5 ps |
| Shortest output pulse | 2368.5 ps | 3341 ps |
| Supply power | 183.7 uW | 71.7 uW |

Files: overview.png, zoom_first_cycles.png, error_per_cycle.png, measurements.txt.

## inv_layout/"""
assert a in s; s = s.replace(a, b, 1)
open(p, 'w', newline='\n').write(s)
print('updated')
