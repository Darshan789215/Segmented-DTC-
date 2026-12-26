# DTC_lib simulation results

Run on 2026-11-12 with Spectre (MMSIM 12.1) through OCEAN, Virtuoso IC6.1.5.
Conditions: gpdk090, typical corner (section NN), VDD = 1.0 V (assumed for the 1v devices), 27 C,
2 fF load on each output, delays measured at 50 % of the swing.

## inv/ -- testbench tb_INV (two inverters in series)
| Measurement | Result |
|---|---|
| tpHL | 16.46 ps |
| tpLH | 17.80 ps |
| Average delay | 17.13 ps |
| Average supply power (both inverters, 250 MHz input) | 1.52 uW |

## cells/ -- testbench tb_cells
Function: NAND2, NOR2, MUX2 -- 0 errors over 38 sample points. DFFR -- 0 errors over 9 clock
edges plus the reset check. No weak (non-rail) logic levels.

| Cell | Path | Delay |
|---|---|---|
| NAND2 | A -> Y | 15.5 ps falling, 20.6 ps rising |
| NOR2 | A -> Y | 27.1 ps falling, 24.0 ps rising |
| MUX2 | D0 -> Y | 40.5 ps rising, 42.5 ps falling |
| DFFR | CLK -> Q | 87.8 ps rising, 73.6 ps falling |

Per-cell results (each folder has its own waveforms.png and measurements.txt):
- cells/NAND2/ -- a, b, y_nand
- cells/NOR2/ -- a, b, y_nor
- cells/MUX2/ -- a (D0), b (D1), s, y_mux
- cells/DFFR/ -- clk, d, rn, q
- cells/waveforms.png -- all signals of tb_cells in one picture
- TG has no result of its own; it is only exercised inside MUX2 and DFFR.

## enc/ -- testbench tb_ENC (complete encoder, 1576 transistors)
Cells: XOR2, HA, FA, THERM4 (binary to thermometer), ROT15 (barrel rotator, 60 MUX2),
PTR (pointer, P <- (P + N) mod 15), ENC (top: 15 + 6 output flip-flops, DEM_EN gate).
The code is updated on the rising edge of the ENC CLK pin (40 MHz in the test).

| Check | Result |
|---|---|
| SEL<14:0> vs model, 60 updates (40 DEM on, 20 DEM off) | 0 errors |
| Fine bits F<5:0> | 0 errors |
| Pointer P<3:0> | 0 errors |
| Glitch check (VDD/2 crossings vs 411 intended transitions) | 0 extra crossings |
| Unit-cell use, DEM on (40 updates) | every cell selected 24 times |
| Unit-cell use, DEM off (20 updates) | 19 times (cell 0) down to 2 times (cell 14) |
| CLK -> SEL delay | 68.3 to 82.3 ps (14 ps spread, outputs unloaded) |
| Average supply power | 39.7 uW |

Not covered: coarse code 1 did not occur in the test pattern; setup/hold of the inputs,
corners and loaded outputs are not checked yet.

Files: inputs_pointer.png, sel_outputs.png (screenshots), measurements.txt, netlist.scs, spectre.out.

## bank/ -- testbench tb_CORE (coarse + fine delay banks, cell DTC_CORE)
Cells: SKN / SKP (skewed inverters: slow for the rising reference edge, fast reset for the falling
edge), MCAP (MOS load capacitor), DEL (640 ps element), CUNIT (DEL + bypass MUX2), CBANK (15 CUNIT
in series + dummy cells: two in front, one behind), FUNIT (varactor + control inverter), FBANK
(63 FUNIT on one slow node, bit k switches 2^k units, buffered output), DTC_CORE (CBANK then FBANK).
Controls are set by design variables S0..S14 and B0..B5 (0 or 1) in tb_CORE.

| Measurement | Result |
|---|---|
| Delay at code 0 (offset) | 1544.3 ps |
| Delay at code 1023 | 11775.1 ps |
| Average step (LSB) | 10.001 ps |
| Coarse unit cell | 639.76 to 639.82 ps (first selected cell: 643.55 ps) |
| Fine step | 9.89 to 10.19 ps, average 10.002 ps |
| DNL (endpoint) | -0.04 / +0.34 LSB |
| INL (endpoint) | -0.01 / +0.58 LSB |
| Non-monotonic steps | 0 |

How it was obtained: all 16 coarse settings and all 64 fine codes were simulated (80 runs); the
1024-code table is coarse + fine. Five mixed codes simulated directly agree within 0.04 ps.
Nominal devices only -- no mismatch, no corners.
The offset is 1.5 ns, not the 200 ps of the guide (18 MUX2 in series plus the fine bank).
Sizes 336.7 nm / 164.5 nm are tuned values and are not on a 5 nm layout grid.

Files: coarse_waveforms.png, fine_waveforms.png, delay_vs_code.png, dnl.png, inl.png
(in the last three Cadence scales the axes: "k" = x1000, "m" = /1000, so 600 m = 0.6 LSB),
measurements.txt, simulated_delays.txt, dnl_inl_table.txt (all 1024 codes), netlist.scs.

## dtc/ -- testbench tb_DTC (complete DTC: encoder + delay banks, 2107 transistors)
Cell DTC: pins D<9:0>, REF, RN, DEM_EN, OUT, P<3:0>. The code register is clocked by the falling
edge of OUT (through 3 inverters), when the delay line is empty; the new code is used by the next
rising REF edge. 40 MHz reference, 40 cycles, a different code every cycle.

| Check | Result |
|---|---|
| Output edges | exactly one per reference edge, no extra edges |
| Delay vs bank table, DEM off (19 cycles) | within 2.87 ps (0.29 LSB) |
| Delay vs bank table, DEM on (21 cycles) | within 5.59 ps (0.56 LSB) |
| Fixed offset difference to the bank-only table | 6.49 ps (removed before comparing) |
| Longest falling-edge (reset) delay | 2570.8 ps |
| Shortest output pulse | 3341 ps |
| Average supply power | 71.7 uW |

The larger DEM-on error is systematic, not mismatch: the delay of a unit cell depends slightly
(about 4 ps) on whether its neighbour is selected, and rotation changes which cells are neighbours.
Not done: device mismatch (needed to show the DEM benefit), corners, all 1024 codes in the full DTC.

Files: overview.png, zoom_first_cycles.png, error_per_cycle.png (error in ps vs cycle number),
measurements.txt (per-cycle table), netlist.scs, spectre.out, sim_dtc.ocn.

## dtc_const/ -- testbench tb_DTC_const (complete DTC, code held constant)
Code 0 for 6 cycles, then 512 for 6, then 1023 for 6; DEM on; 25 ns reference.

| Code | Delay | Output period | Pulse width |
|---|---|---|---|
| 0 | 1554.12 ps | 25.0000 ns every cycle | 12.21 ns |
| 512 | 6677.3 to 6681.3 ps | 24.996 to 25.004 ns | 7.78 ns |
| 1023 | 11787.47 ps | 25.0000 ns every cycle | 3.33 ns |

With a constant code the output period equals the reference period. For code 512 the delay
alternates by about 4 ps because rotation uses a different group of 8 cells each cycle (for
codes 0 and 1023 rotation changes nothing: no cell or every cell is selected). At a code change
one period is longer by the delay difference (30.12 ns at 0 -> 512, 30.11 ns at 512 -> 1023).

Files: waveforms.png, measurements.txt (per-cycle table), netlist.scs, sim_dtc_const.ocn.

## mismatch/ -- transistor mismatch and the benefit of DEM (rotation)
Spectre Monte Carlo with the PDK's mismatch models (variations=mismatch: Vt, mobility and
W/L/tox of every MOS), NN, 1.0 V, 27 C. Run from netlists made from tb_CORE and tb_DTC, so
DTC_lib was not changed. Step A: delay banks, 30 chips, every coarse cell measured on its own.
Step B: complete DTC (real encoder and DWA pointer), one chip, 38 cycles at 40 MHz.

| Result (coarse segment, 1 LSB = about 10 ps) | Value |
|---|---|
| Unit cell delay with mismatch, 30 chips x 15 cells | mean 647.3 ps, sigma 35.5 ps (5.5 %) |
| DEM off: max INL per chip | mean 10.6 LSB, worst 25.9 LSB |
| DEM on: max error averaged over 15 cycles | 0.45 LSB (worst 0.47) on every chip |
| DEM on: cycle-to-cycle error | rms 5.5 LSB (mean of chips), max up to 25.9 LSB |
| Full DTC, code 448, DEM off (4 cycles) | -4.43 LSB, identical every cycle |
| Full DTC, code 448, DEM on (15 cycles) | average 0.39 LSB; single cycles -4.4 to +7.7 LSB |

DEM works as intended: it removes the static INL caused by mismatch (11 LSB typical to about
0.45 LSB on average) by using every cell equally often, and turns that error into a
cycle-to-cycle error that averages out. The remaining 0.45 LSB is systematic, not random: two
selected cells side by side are 3.7 to 5.1 ps faster than the sum of their single delays, and
a rotated group that wraps from cell 14 to cell 0 has one more break than a group that does not.
The same 2 to 5 ps effect causes the DEM-on error at nominal (results/dtc).
Not solved: with 5.5 % cell mismatch the per-cycle error (rms 5.5 LSB) is far above 1 LSB, so
the DTC is only 10-bit linear on average (as when it sits inside a loop that filters the error,
e.g. a PLL); in a single cycle it is not. The delay-setting transistors (SKN/SKP, MCAP) would need
to be much larger to reduce mismatch. Fine bank mismatch and corners were not simulated.

Files: inl_dem_off_vs_on.png, error_vs_coarse_code.png, full_dtc_code448.png,
full_dtc_waveforms.png, measurements.txt, chip_delays_core.txt, full_dtc_cycles.txt,
netlist_core_mismatch.scs, netlist_dtc_mismatch.scs, generator/extraction/analysis scripts.

## schematics/ -- every DTC_lib schematic redrawn with real wires
All 30 schematics (24 cells + 6 testbenches) were redrawn by script (rewire.il): instances spread
out, each net's terminals joined by L/Z shaped wires along a minimum spanning tree, net names kept
as wire labels. A wire shape is used only if it crosses no instance body and touches nothing of
another net; otherwise that link stays a labelled stub (joined by name).
Labelled stubs remain, by design, on bus terminals (a bus cannot be wired straight to single
bits) and on VDD/VSS inside gate-level blocks (normal practice for supplies). ROT15 is the most
crowded: 85 of its links stayed as named stubs.
Check: Check and Save gives 0 errors on all 30. Warnings: probe-only bus outputs in tb_ENC/tb_DTC/
tb_DTC_const are floating by design; ENC, FBANK, tb_cells have a solder-dot-on-crossover note.
Proof nothing changed: every cell was netlisted before and after; all 30 netlists are identical
(netlist_check.txt), so all earlier simulation results still apply. Backup of the library before
the change: ~/cds_work/claude/backup/DTC_lib_before_wires.tgz on the VM.

Files: <cell>.png for each schematic, netlist_check.txt, rewire.il, shot_sch.il, netlist_all.ocn,
run_wr.sh.

## layout/ -- layout, DRC, LVS, extraction and post-layout tuning of the delay path
DEL, MUX2, CUNIT (coarse unit cell) and FUNIT (fine unit cell) laid out by script in one
standard-cell row (lay_gen.il). All four: DRC 0 errors (full deck incl. 5 nm grid), LVS match.
CUNIT and FUNIT extracted with Assura RCX and simulated inside the delay banks (all 16 coarse and
64 fine codes). Wiring capacitance first raised the coarse unit from 640 to 741 ps; the load
capacitor (MCAP) and varactor sizes were then retuned together in schematic and layout.

| Post-layout result | Value |
|---|---|
| Coarse unit | 637.2 ps (636.9 to 639.9) |
| Fine step | 9.965 ps (9.905 to 10.038) |
| LSB over full range | 9.957 ps (0.4 % gain error, 5 nm grid limit) |
| DNL / INL | -0.085 / +0.219 LSB, -0.050 / +0.394 LSB |
| Monotonic | yes |
| Sizes (unit-cell tuning) | MCAP 245 x 500 nm, varactor 175 x 190 nm |

Banks and core: CBANK (18 CUNIT instances), FBANK (63 fine units + buffers) and DTC_CORE
(455 x 3.6 um, one row) laid out; DRC 0 errors, LVS match. With the whole DTC_CORE extracted
(6324 R + 3772 C) and the varactor moved to 155 x 215 nm: coarse unit 637.1 ps, fine step
9.964 ps, LSB 9.956 ps, DNL -0.080 / +0.219 LSB, INL -0.052 / +0.359 LSB, monotonic,
delay at code 0 = 2892 ps. Final sizes: MCAP 245 x 500 nm, varactor 155 x 215 nm.
Encoder and top level: NAND2, NOR2, XOR2, DFFR, ENC (651 gates, flattened from the schematic
by flatten.py) and the complete DTC (ENC + 3 INV + DTC_CORE instance, 1639 x 34 um) laid out;
DRC 0 errors and LVS match for every cell. The whole DTC was extracted (23986 R + 16173 C) and
simulated: see dtc_post_layout/.

Files: CUNIT/DEL/MUX2/FUNIT_layout.png, CBANK/FBANK/DTC_CORE layout views, core_*.png (full
extraction), post_*.png (unit cells extracted), post_layout_core_delays.txt,
measurements.txt, post_layout_delays.txt, drc_*.txt, lvs_*.txt, generator and run scripts.

## dtc_post_layout/ -- complete DTC after layout (tb_DTC, whole DTC extracted)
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

## gds/ -- GDSII stream files
Streamed out with Virtuoso XStream (strmout) using the PDK layer map
gpdk090_v4.6/libs.oa22/gpdk090/gpdk090.layermap; 0 errors, 0 warnings for every file.

| File | Content | Size |
|---|---|---|
| DTC.gds | complete DTC (top cell DTC, 1639 x 34 um) | 940 KB |
| DTC_CORE.gds | coarse + fine delay banks | 141 KB |
| ENC.gds | encoder | 803 KB |
| CBANK.gds, FBANK.gds | coarse bank, fine bank | 24 KB, 117 KB |
| CUNIT.gds, FUNIT.gds, INV.gds | coarse unit, fine unit, inverter | 18 KB, 8 KB, 6 KB |

Round-trip check: DTC.gds was read back (strmin) into a scratch library and checked again:
Assura DRC 0 errors, LVS match against the DTC schematic (lvs_DTC_from_gds.txt).
The stream-in reported only duplicate entries in the PDK's own layer-map file.
Files also: strmout_*.log, strmin_DTC_roundtrip.log, checksums.md5, gds_check.sh.

## inv_layout/ -- layout flow proven on the inverter (cell INV)
Layout generated by script (lay_inv.il), checked and extracted with Assura 4.1.

| Step | Result |
|---|---|
| Layout size | 1.30 um x 3.58 um |
| DRC | 0 errors (6800 rules checked) |
| LVS | Schematic and Layout Match |
| Extraction (R + C) | 10 capacitors, 13 resistors, view av_extracted |

| tb_INV | Schematic | Post-layout |
|---|---|---|
| tpHL | 16.46 ps | 16.93 ps |
| tpLH | 17.80 ps | 18.48 ps |
| Supply power | 1.519 uW | 1.581 uW |

To repeat in ADE L: put av_extracted first in Setup > Environment > Switch View List.
Files: layout.png, waveforms_post_layout.png, measurements.txt, lvs_summary.txt, drc_errors.txt
(empty = clean), the three Assura run files (*.rsf), INV.vlr, netlist_post_layout.scs.

Not valid / not measured:
- The "S->Y=620.5 ps" line in cells/measurements.txt is NOT a real select-to-output delay
  (both data inputs were equal when S changed, so it timed a later data edge).
- DFFR setup/hold time and reset-to-Q delay are not characterised.
- Transistor junction areas/perimeters are scaled with width by script, not by the PDK callback.

## Files in each folder
- measurements.txt -- measured numbers as printed by the script
- waveforms.png -- screenshot of the Cadence waveform window (transient result)
- netlist.scs -- the Spectre netlist that was simulated
- spectre.out -- Spectre log
- ocean_run.log -- full OCEAN session log
- sim_*.ocn -- the script that ran the simulation

## dtc_3codes/ -- final (extracted) DTC, three input codes
Spectre run in Cadence on the extracted complete DTC, codes 200, 600 and 1000 held 5 cycles each (DEM on, 40 MHz).
Rise delay 4987.0, 8973.4 and 12958.5 ps; errors against the extracted delay-core table -4.5, +0.7 and +4.8 ps (under 0.5 LSB).
Files: measurements.txt (per-cycle table), three_codes_sheet.png, overview_3codes.png, code*_zoom.png, scripts.
