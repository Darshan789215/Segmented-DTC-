# Segmented Coarse–Fine Digital-to-Time Converter (DTC)

A 10-bit transistor-level DTC in 90 nm CMOS, designed end to end in Cadence Virtuoso: schematic, layout, DRC/LVS, RC extraction and post-layout simulation. It uses binary-to-thermometer conversion, glitch-free code updates and digital element rotation (DEM).

<p align="center"><img src="docs/images/arch.png" width="720" alt="DTC architecture"></p>

| Spec | Value |
|---|---|
| Technology | gpdk090 (90 nm), VDD = 1.0 V, typical corner, 27 °C |
| Resolution | 10 bits, 1 LSB ≈ 10 ps |
| Delay range | 10.2 ns |
| Transistors | 2,107 (encoder: 1,576) |
| Layout area | 1639 µm × 34 µm |
| Power (post-layout) | 183.7 µW |

## What a DTC does
A DTC delays an input clock edge by an amount set by a digital code. Code `D` gives a delay of `offset + D × LSB`. DTCs are used in digital PLLs, fractional-N synthesizers and time-based ADCs.

## Architecture
The 10-bit code is split as `C = D / 64` (coarse, 4 bits) and `F = D mod 64` (fine, 6 bits).

| Block | Function |
|---|---|
| **THERM4** | 4-bit binary-to-thermometer encoder driving 15 coarse cells, so each step switches one cell |
| **Coarse bank** | 15 `CUNIT` delay cells of about 640 ps (skewed inverters SKN/SKP with a MOS-cap load) |
| **Fine bank** | 63 varactor `FUNIT` cells; bit *k* drives 2^k units, about 10 ps per LSB |
| **ROT15 + PTR** | DEM: a 4-stage log barrel shifter (60 MUX2) rotates which coarse cells are used; the pointer is `P ← (P + C) mod 15` |
| **21 DFFR registers** | Clocked by the falling edge of `OUT` (through 3 inverters), so a code change never lands mid-edge |

Top-level pins: `D<9:0>`, `REF`, `RN` (active-low reset), `DEM_EN`, `OUT`, `P<3:0>`.

## Results

| Metric | Schematic | Post-layout |
|---|---|---|
| LSB | 10.001 ps | 9.956 ps (core) |
| DNL | −0.04 / +0.34 LSB | −0.08 / +0.22 LSB (core) |
| INL | −0.01 / +0.58 LSB | −0.05 / +0.36 LSB (core) |
| Full-DTC max error (DEM off / on) | 0.29 / 0.56 LSB | 0.43 / 0.72 LSB |
| Delay range | 10.23 ns | 10.18 ns |

**Monte Carlo, 30 chips:** coarse-cell σ = 35.5 ps (5.5%). With DEM off, the mean INL is 10.6 LSB. With DEM on, the time-averaged error drops to **0.45 LSB**.

<p align="center">
<img src="docs/images/p_dnl_inl.png" width="420"> <img src="docs/images/p_mc.png" width="420">
</p>
<p align="center"><img src="docs/images/dtc_layout_full.png" width="820" alt="Full DTC layout"></p>

## Repository layout
```
skill/schematic/   SKILL scripts that build every schematic and testbench (DTC_lib)
skill/layout/      SKILL scripts that generate the layout of each cell and the top level
sim/ocean/         OCEAN scripts for schematic simulations (cells, encoder, banks, DTC)
sim/post_layout/   Post-layout (RC-extracted) simulation and analysis
sim/monte_carlo/   30-chip mismatch Monte Carlo: netlists, run and analysis scripts
sim/evaluation/    Bank characterisation runs
sim/three_codes/   Waveform test at codes 200 / 600 / 1000
sim/wires/         Schematic re-wiring and netlist export helpers
gds/               GDSII of every cell and the full DTC (with checksums)
results/           Measured data, waveforms and plots for every block (see results/README.md)
scripts/           Python helpers for statistics, plots and slides
web/               Interactive HTML delay explorer
docs/              Project report, poster, presentation, design decisions, figures
```

## How to reproduce
Requirements: Cadence Virtuoso IC6.1.x, Spectre (MMSIM), Assura, and the gpdk090 PDK.

1. **Fix the paths first.** The scripts were run from one flat folder, `~/cds_work/claude/`, with the library at `~/cds_work/DTC_lib`. Copy everything in `skill/` and `sim/ocean/` into one folder, or edit the `load(...)` paths and the gpdk090 model path in the scripts.
2. **Build the schematics** in the Virtuoso CIW:
   ```
   load("build_inv.il")   load("build_cells.il")   load("build_enc.il")
   load("build_bank.il")  load("build_dtc.il")
   ```
3. **Simulate**: `ocean -restore sim_dtc.ocn` (and the other `sim_*.ocn` files).
4. **Generate the layout**: `load("lay_top.il")`, then run Assura DRC/LVS and RCX.
5. **Run post-layout and Monte Carlo** with the scripts in `sim/post_layout/` and `sim/monte_carlo/`.

## Documents
- [Project report](docs/DTC_Project_Report.pdf)
- [One-page summary](docs/DTC_One_Page_Summary.pdf)
- [Poster](docs/DTC_Poster.pdf)
- [Presentation](docs/DTC_Presentation.pdf)
- [Design decisions (Q&A)](docs/Design_Decisions.md)
- [Interactive delay explorer](web/DTC_Explorer.html) (download the file and open it in a browser)

## Author
**Darshan M**, B.E. Electronics & Communication Engineering, RV College of Engineering, Bengaluru
GitHub: [Darshan789215](https://github.com/Darshan789215)

Developed as the Digital VLSI Design project-based learning (PBL) project, together with Aman Soni and Darshan Annaray Shiranal.

## License
Released under the MIT License (see [LICENSE](LICENSE)). The gpdk090 PDK is not included and is subject to Cadence's own license.
