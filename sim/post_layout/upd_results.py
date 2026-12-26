# upd_results.py -- add the bank / DTC_CORE layout results to measurements.txt and README.md
import sys
base = sys.argv[1]
p = base + '/layout/measurements.txt'; s = open(p).read()
rep = [
("Layout of the delay-setting cells --", "Layout of the DTC delay path (unit cells, banks, DTC_CORE) --"),
("""  FUNIT   INV + NMOS varactor (fine unit) 3.35 x 3.58     0 errors   match
""", """  FUNIT   INV + NMOS varactor (fine unit) 3.35 x 3.58     0 errors   match
  CBANK   18 CUNIT instances in a row     272.9 x 3.58    0 errors   match
  FBANK   3 INV + SKN + 63 FUNIT + 3 INV  182.0 x 3.58    0 errors   match
  DTC_CORE CBANK + FBANK                  454.9 x 3.58    0 errors   match
"""),
("  FINAL (best linearity)   245 x 500 nm    175 x 190 nm     637.2 ps      9.965 ps",
 "  best, unit cells only    245 x 500 nm    175 x 190 nm     637.2 ps      9.965 ps"),
("Post-layout characterisation (extracted CUNIT and FUNIT in the banks, all 16 coarse + 64 fine codes):",
 "Post-layout characterisation, unit cells extracted (CUNIT and FUNIT in the banks, 16 coarse + 64 fine):"),
("""Not covered: CBANK/FBANK/DTC_CORE top-level wiring and the encoder are not laid out (only the unit
cells are extracted); no full-DTC post-layout simulation; mismatch and corners not rerun post-layout.""",
"""FULL DTC_CORE EXTRACTION (all wiring of both banks, 6324 R + 3772 C), all 16 coarse + 64 fine codes:
  The long FBANK node X (182 um of Metal3) lowered the fine step by 0.7 %, so the varactor moved to
  the other grid point, 155 x 215 nm (FUNIT schematic + FUNIT/FBANK layouts; DRC/LVS/RCX redone).
  delay at code 0       : 2892.19 ps
  delay at code 1023    : 13076.64 ps
  LSB (end points)      : 9.956 ps
  coarse unit           : 636.88 .. 639.85 ps, mean 637.12 ps
  fine step             : 9.903 .. 10.005 ps, mean 9.964 ps   (coarse / fine = 63.94)
  DNL                   : -0.080 / +0.219 LSB
  INL                   : -0.052 / +0.359 LSB
  monotonic             : yes
  mixed codes 15/63, 7/32, 8/31, 3/45, 12/10: within 0.07 ps of coarse + fine sum
FINAL SIZES: MCAP 245 x 500 nm, varactor 155 x 215 nm.

Not covered: the encoder (ENC) and the DTC top level are not laid out, so there is no post-layout
simulation of the complete DTC; mismatch and corners were not rerun post-layout."""),
]
for a, b in rep:
    assert a in s, a[:60]
    s = s.replace(a, b)
open(p, 'w', newline='\n').write(s)

p = base + '/README.md'; s = open(p).read()
rep = [
("## layout/ -- layout, DRC, LVS, extraction and post-layout tuning of the delay-setting cells",
 "## layout/ -- layout, DRC, LVS, extraction and post-layout tuning of the delay path"),
("""| Final sizes | MCAP 245 x 500 nm, varactor 175 x 190 nm |
""", """| Sizes (unit-cell tuning) | MCAP 245 x 500 nm, varactor 175 x 190 nm |

Banks and core: CBANK (18 CUNIT instances), FBANK (63 fine units + buffers) and DTC_CORE
(455 x 3.6 um, one row) laid out; DRC 0 errors, LVS match. With the whole DTC_CORE extracted
(6324 R + 3772 C) and the varactor moved to 155 x 215 nm: coarse unit 637.1 ps, fine step
9.964 ps, LSB 9.956 ps, DNL -0.080 / +0.219 LSB, INL -0.052 / +0.359 LSB, monotonic,
delay at code 0 = 2892 ps. Final sizes: MCAP 245 x 500 nm, varactor 155 x 215 nm.
Not laid out: the encoder and the DTC top level.
"""),
("Files: CUNIT/DEL/MUX2/FUNIT_layout.png, post_delay_vs_code.png, post_dnl.png, post_inl.png,",
 "Files: CUNIT/DEL/MUX2/FUNIT_layout.png, CBANK/FBANK/DTC_CORE layout views, core_*.png (full\nextraction), post_*.png (unit cells extracted), post_layout_core_delays.txt,"),
]
for a, b in rep:
    assert a in s, a[:60]
    s = s.replace(a, b)
open(p, 'w', newline='\n').write(s)
print('updated')
