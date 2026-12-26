# Segmented 10-bit DTC: Design Decisions and Reasons

**Project:** Segmented DTC encoder: a coarse-fine digital-to-time converter with binary-to-thermometer conversion, glitch-free code transitions and digital element rotation.
**Technology and tools:** gpdk090 (90 nm CMOS), VDD = 1.0 V, Cadence Virtuoso IC6.1.5, Spectre MMSIM 12.1 with OCEAN, Assura 4.1 (DRC, LVS, RCX), XStream for GDSII.
**Purpose of this document:** interview preparation. For each block it states what was built, why it was built that way, what the alternatives were, and what it costs.

A note on honesty: some choices came from the project brief (segmentation, thermometer coding, glitch-free updates, element rotation). Others were made during design. Alternatives listed below were reasoned about, not all simulated. Section 12 lists what was not verified.

---

## 1. What a DTC is and the targets

A digital-to-time converter takes a digital code and delays an input clock edge by a time proportional to that code:

**t_delay = t_offset + code x LSB**

DTCs are used in fractional-N PLLs to cancel the divider's quantization error, in time-mode ADCs and TDCs, and in digital pulse-width modulation.

| Target | Value | Reason |
|---|---|---|
| Resolution | 10 bits (1024 codes) | Required by the brief |
| LSB | 10 ps | Fine enough to be useful in a PLL, coarse enough to reach with 90 nm gates (an inverter is about 17 ps) |
| Range | 1023 x 10 ps = 10.23 ns | Must fit inside one reference period |
| Reference | 40 MHz (25 ns period) | Range of 10.23 ns plus offset plus reset fits easily in 25 ns |

---

## 2. Top-level architecture: why segmented coarse-fine

**Decision:** split the 10-bit code into **4 coarse bits D[9:6]** and **6 fine bits D[5:0]**.

- **Coarse:** 15 identical delay cells of about 640 ps (64 LSB each), selected with a thermometer code and rotated (DEM).
- **Fine:** 63 identical varactor units on one node, binary weighted (bit k switches 2^k units), about 10 ps per unit.

### Alternatives and why they were not chosen

| Option | Problem |
|---|---|
| **Fully binary-weighted delay line** (10 stages: 1, 2, 4 ... 512 LSB) | At the major carry (511 to 512) all small stages switch off and the largest switches on. A 1 % mismatch on the 512 LSB stage is a 5 LSB error, so DNL is large and monotonicity is not guaranteed. |
| **Fully thermometer** (1023 unit cells) | Excellent DNL, but 1023 cells, 1023 control lines and a 1023-way decoder. Area, power and the offset (delay through 1023 bypass muxes) are far too large. |
| **Constant-slope DTC** (charge a cap, compare with a threshold; Ru et al. 2015) | Very linear and good for PLLs, but needs a current source, a comparator and careful analog design. The brief asked for a coarse-fine encoder with thermometer coding and element rotation, which this does not use. |
| **DLL- or Vernier-based** | Needs a locked loop or two matched lines; more analog control than the brief required. |

### Why segmentation wins

It combines both: thermometer coding where the errors would be large (the coarse MSBs) and binary coding where the errors are small (the fine LSBs). The worst-case fine error can never exceed the fine range of 64 LSB, and in practice is far smaller because the fine units are identical.

### Why the 4 / 6 split

| Split | Coarse cells | Fine units | Comment |
|---|---|---|---|
| 3 / 7 | 7 | 127 | Fine node too heavily loaded, fine range 1.28 ns on one node, worse slope and linearity |
| **4 / 6** | **15** | **63** | **Balanced: small rotator (15 wide), fine range 640 ps on one node** |
| 5 / 5 | 31 | 31 | Rotator and thermometer logic double (31 wide, 5 stages), longer coarse line and offset |

With 4 coarse bits the thermometer decoder is 15 outputs, the barrel rotator is 4 stages of 15 MUX2 (60 muxes), and the pointer is a 4-bit adder. With 6 fine bits each coarse step is 64 LSB = 640 ps, which a cap-loaded inverter cell can produce.

---

## 3. Delay element: rising-edge-only delay with skewed inverters

**Decision:** the delay cell (DEL) is built from **skewed inverters (SKN, SKP)** driving a **MOS capacitor (MCAP)**. Only the rising edge of the reference is delayed. The falling edge passes quickly and resets the line.

### Reason

- The timing information is on one edge only (the rising REF edge). There is no reason to delay the other edge.
- A **weak** device charges the slow node, so a small capacitance gives a large, controlled delay (t ≈ C·ΔV/I).
- A **strong** device discharges it, so the falling edge resets every node fast. The line is empty and ready long before the next rising edge, so nearly the whole period is usable.
- Skewing also moves the switching threshold, which sets ΔV and helps make every cell's step the same.

### Cost

- The output pulse narrows as the code grows: width = REF width + (fall delay − rise delay). Measured post-layout: 11.3 ns at code 0, 2.6 ns at code 1000. This sets the maximum usable code for a 50 % duty reference.
- The fall delay is not perfectly constant: it grows from 1.74 ns (code 0) to 3.0 ns (code 1000) post-layout, about 1.2 ps per code.

---

## 4. MOS capacitor instead of MIM/MOM capacitor

**Decision:** load capacitance is an **NMOS (bulk to VSS) plus a PMOS (bulk to VDD)**, both with the gate on the slow node.

### Reason

1. **Density:** gate-oxide capacitance is several times larger per area than MIM or MOM in 90 nm. 15 coarse cells each need a substantial load.
2. **No extra masks:** MOS caps exist in every CMOS process. MIM needs extra layers that the generic PDK and a standard-cell row do not provide.
3. **Matching:** all cells are made of the same devices, so they track each other over process.
4. **Linearity over the swing:** a single MOS cap drops in depletion. NMOS is high when the node is high, PMOS is high when the node is low, so the pair stays roughly constant over 0 to VDD.

### Cost

The capacitance is voltage-dependent and the cell's delay depends on device Vt and mobility. In the 30-chip Monte Carlo the coarse unit delay varied by **σ = 35.5 ps (5.5 %)**. This is the main reason the DEM is needed.

Final sizes after layout tuning: **MCAP 245 x 500 nm**.

---

## 5. Coarse bank: thermometer-coded identical unit cells

**Decision:** **15 identical CUNIT cells in series.** Each CUNIT is a DEL plus a MUX2 that either passes the edge through the delay or bypasses it. Two dummy cells sit in front of the bank and one behind.

### Reason

- **Identical cells:** the delay for code C is the sum of C unit delays, so nominal DNL is near zero and the transfer is monotonic at nominal (it does not guarantee monotonicity with mismatch).
- **Thermometer selection** is what makes rotation possible: any C of the 15 cells give the same nominal delay, so the encoder is free to choose which ones.
- **Series with bypass MUX** is simple and digital. Each cell sees the same input and load conditions whether selected or not.
- **Dummy cells** give the first and last real cells the same neighbours as the middle ones, so edge cells are not systematically different (first selected cell measured 643.6 ps vs 639.8 ps for the others before this was balanced).

### Cost

- Every unused cell still adds a MUX2 delay, so the **offset** at code 0 is large: about **1.54 ns** in schematic and **2.99 ns** post-layout, compared with the brief's suggested 200 ps. The offset is constant, so it does not hurt linearity, but it uses part of the period.
- Neighbouring selected cells interact by 3.7 to 5.1 ps, which is the main residual error with DEM on.

---

## 6. Fine bank: binary-weighted varactor units on one node

**Decision:** **63 identical FUNIT cells** (an NMOS varactor plus a control inverter) all loading **one slow node**. Fine bit k drives **2^k units** (1, 2, 4, 8, 16, 32). The node is then buffered.

### Reason

- **Unit-element binary weighting:** every weight is built from identical units, so 2^k is exact by construction (in layout and at nominal), unlike scaled devices.
- **One node instead of a line:** adding load to one node gives very small, uniform steps (about 10 ps) without 63 extra gate delays in the path. Measured fine step 9.89 to 10.19 ps at schematic level.
- **Varactor instead of switched cap:** the varactor stays connected. Only its capacitance changes (control inverter drives its source and drain), so the edge shape stays the same and there are no floating nodes or switch resistance in the path.
- **Binary, not thermometer, for the fine part:** a fine thermometer would need 63 control lines and a 63-wide rotator. The fine errors are small (bounded by the 64 LSB fine range and by unit matching), so binary is good enough.

### Cost

Fine-bank mismatch was **not simulated** in this project. The fine bank has no DEM, so any unit mismatch there goes straight into DNL.

Final varactor size: **155 x 215 nm**.

---

## 7. Binary-to-thermometer converter (THERM4)

**Decision:** a 4-bit to 15-bit decoder built from gates using a 3-bit sub-decode and the MSB:

- T7 = b3
- T_j = b3 OR t_j (for j = 0 to 6)
- T_(8+j) = b3 AND t_j (for j = 0 to 6)

where t_0 to t_6 is the 3-bit thermometer of b[2:0].

### Reason

- Splitting by the MSB halves the logic: one 7-output decoder is shared by both halves, and each output then needs one NAND or NOR.
- Pure static CMOS gates (NAND2, NOR2, INV): no dynamic logic, easy to verify.

### Cost

Its outputs do not change at the same time, which would cause glitches if they drove the delay line directly. That is solved by the output registers (section 10).

---

## 8. Element rotation (DEM / DWA): why rotate the code

**Decision:** **data-weighted averaging (DWA)**. A pointer P remembers where the last selection ended, and the next C cells are taken starting from there, wrapping around after cell 14.

Example: code 3 uses cells 0 to 2 (P becomes 3), code 5 uses cells 3 to 7 (P becomes 8), code 9 uses cells 8 to 14 then 0 to 1 (P becomes 2).

### Reason

Without rotation, code C always uses the same cells (0 to C−1). Cell 0 is used almost always and cell 14 almost never, so each cell's mismatch adds up the same way every time: a **static, code-dependent error** (INL), which in a PLL becomes fractional spurs.

With DWA every cell is used equally often. The error becomes a **cycle-to-cycle** error that averages to zero and is **first-order high-pass shaped** (pushed to high frequency, where a PLL loop filter removes it).

### Why DWA and not random DEM

| Option | Comment |
|---|---|
| **DWA (chosen)** | First-order noise shaping, simple (one 4-bit pointer), every cell used exactly equally over a full rotation |
| Random / scrambling DEM | Turns error into **white** noise (no shaping), needs a pseudo-random generator and more logic |
| Calibration / trimming | Needs measurement hardware and storage; not part of the brief |

### Results (30-chip Monte Carlo, coarse segment)

| | Max INL per chip |
|---|---|
| DEM off | mean **10.6 LSB**, worst **25.9 LSB** |
| DEM on (averaged over 15 cycles) | **0.45 LSB** on every chip |
| DEM on, single cycle | rms **5.5 LSB** |

Encoder check: with DEM on every cell was selected exactly 24 times in 40 updates. With DEM off use ranged from 19 times (cell 0) to 2 times (cell 14).

### Cost and limitation

DEM does not make a single output exact. It makes the **average** correct. In one cycle the error is still about 5.5 LSB rms, so the DTC is 10-bit linear only when the output is averaged or filtered (as in a PLL). Reducing the per-cycle error would need larger delay devices (less mismatch), or a calibration such as the mismatch-noise cancellation in the base paper (section 14).

**DEM_EN** gates the pointer (four NAND2 + INV pairs). With DEM_EN = 0 the rotator sees P = 0, which makes direct comparison of DEM on and off possible and gives repeatable delays for testing.

---

## 9. Barrel shifter (ROT15): why a logarithmic barrel rotator

**Decision:** a **4-stage logarithmic barrel rotator**. Stage k rotates by 2^k positions (1, 2, 4, 8) when pointer bit P[k] is 1. Each stage is 15 MUX2. R_i = T_((i − P) mod 15).

### Reason

| Option | Size for 15 bits | Delay | Comment |
|---|---|---|---|
| **Log barrel rotator (chosen)** | 4 x 15 = **60 MUX2** | 4 MUX stages | Any shift 0 to 14 in one cycle, regular structure, fixed delay for every shift |
| Full crossbar (15 x 15) | 225 switches | 1 stage, but large fan-in | Area and wiring grow with N² |
| Shift register rotating one step per clock | 15 flops | Many clocks per update | Cannot jump by C in one reference cycle |
| Pointer-based decoding without rotation | Complex per-cell compare logic | Varies with code | Harder to verify, timing depends on the code |

The pointer can advance by up to 14 positions per cycle, so the rotation must be arbitrary and complete within one cycle. The log rotator is the smallest structure that does this with a delay that does not depend on the shift amount.

### Why mod 15 and not 16

There are **15** coarse cells (4 bits give codes 0 to 15, and code 15 needs 15 cells). The rotation and the pointer must wrap at 15, so stage connections use (i − 2^k + 15) mod 15, and the pointer needs a wrap correction (next section).

---

## 10. Pointer (PTR): mod-15 accumulator

**Decision:** P_new = (P + C) mod 15, built from:

1. a 4-bit adder (1 half adder + 3 full adders) giving s = P + C,
2. an overflow detector: ge = 1 when s ≥ 15 (carry out, or s = 1111),
3. a correction: if ge, add 1 and drop bit 4, which equals s − 15,
4. four reset flip-flops (DFFR) holding P.

Example: P = 8, C = 9 gives s = 17 ≥ 15, so P_new = 2.

### Reason

- Adding 1 and dropping the carry is the cheapest way to subtract 15 in 4-bit arithmetic (it reuses half adders instead of a subtractor).
- Reset (RN) puts P = 0 so the rotation sequence is known after start-up.

The pointer updates on the same clock as the code registers, so a code uses the pointer left by the previous code.

---

## 11. Glitch-free updates: output registers and a self-timed clock

### 11.1 Registered controls

**Decision:** all **21 controls** (15 coarse selects SEL[14:0] + 6 fine bits F[5:0]) come straight from **DFFR flip-flops**.

**Reason:** the thermometer decoder, rotator and pointer paths have different delays (CLK to SEL measured 68 to 82 ps). If they drove the line directly, a code change would briefly select wrong cells and could create a false output edge. Registers make all controls change together, at one clock edge. Encoder test: 0 extra crossings over 411 intended transitions.

### 11.2 Clocking the registers from the falling edge of OUT

**Decision:** the register clock is **OUT inverted through 3 inverters**, so the registers update on OUT's **falling edge**.

**Reason:**
- After OUT falls, the reset edge has travelled through the whole line, so every node is low and **no edge is in flight**. Changing the selects then cannot cut or create a pulse.
- The new code is ready well before the next rising REF edge, so it applies to the next cycle.
- It is **self-timed**: the update follows the line's own timing, with no separate clock or timing window to design.

**Why 3 inverters:**
- An **odd** number turns OUT's falling edge into the rising edge the DFFRs need.
- Three gives a little more delay than one, so the line has settled before the clock edge, while staying far shorter than the time to the next REF edge.

### Cost

- **One-cycle latency:** a new input code appears at the output one reference cycle later. After reset the first pulse uses code 0.
- **Input timing:** the input code must be stable when OUT falls. That time moves with the code, so the input setup window is code-dependent. This was not characterised.

### 11.3 Reset (RN)

Active-low asynchronous reset on every DFFR. RN = 0 clears the selects, fine bits and pointer, giving a known state at start-up.

---

## 12. Verification strategy and what it showed

| Level | Test | Result |
|---|---|---|
| Inverter | tb_INV | 16.5 / 17.8 ps; post-layout 16.9 / 18.5 ps |
| Gates and flops | tb_cells, NAND2, NOR2, MUX2, DFFR | 0 functional errors |
| Encoder (1576 transistors) | 60 updates checked against a Python model | 0 errors on SEL, F, P; no glitches; equal cell use with DEM |
| Delay banks | all 16 coarse + 64 fine settings (80 runs), 1024 codes by superposition | LSB 10.001 ps, DNL −0.04/+0.34, INL −0.01/+0.58 LSB, monotonic |
| Full DTC (2107 transistors) | 40 cycles, new code each cycle | one output edge per REF edge; error within 0.29 LSB (DEM off), 0.56 LSB (DEM on) |
| Mismatch | Monte Carlo, 30 chips | INL 10.6 LSB (off) to 0.45 LSB (on, averaged) |
| Layout | every cell | DRC 0 errors, LVS match |
| Post-layout core | whole DTC_CORE extracted | LSB 9.956 ps, DNL −0.08/+0.22, INL −0.05/+0.36 LSB |
| Post-layout full DTC | 23986 R + 16173 C extracted | max error 0.72 LSB (DEM on), 0.43 LSB (DEM off) |
| Three codes, post-layout | 200, 600, 1000 | rise 4987.0, 8973.4, 12958.5 ps; error −4.5, +0.7, +4.8 ps |
| GDSII | stream out, read back | DRC 0, LVS match on the read-back DTC.gds |

**Why bank-level superposition was used:** simulating all 1024 codes of the full DTC is slow. The coarse and fine parts are in series, so the 1024-code table is the coarse delay plus the fine delay. Five mixed codes simulated directly agreed within 0.04 ps.

### Not verified (be ready to say this)

- Process corners, supply and temperature variation (PVT).
- Fine-bank mismatch.
- DFFR setup/hold and the code-dependent input timing window.
- All 1024 codes on the extracted full DTC (only selected codes).
- Results at the LSB level depend on solver tolerance: a tighter tolerance moved long delays by up to 12 ps.

---

## 13. Layout decisions

| Decision | Reason |
|---|---|
| **Scripted layout generators** (SKILL) | 63 fine units, 18 coarse cells and 651 encoder gates: generating by script makes every unit identical and lets the layout be regenerated after resizing |
| **One standard-cell row** for the core (455 x 3.6 µm) and the full DTC (1639 x 34 µm) | Identical surroundings for every unit cell (matching), simple power rails |
| **Flow proven on one inverter first** | DRC, LVS and extraction set-up debugged on the smallest cell before scaling up |
| **Retune after extraction** | Wiring capacitance raised the coarse unit from 640 to 741 ps. MCAP and varactor sizes were reduced in schematic and layout together, back to 637 ps per coarse unit and 9.96 ps per fine step |
| **Re-run LVS on the read-back GDS** | Proves the delivered file, not just the database, matches the schematic |

Post-layout effects: offset rose from about 1.55 ns to about 2.99 ns, power from 71.7 µW to 183.7 µW, and the shortest output pulse fell from 3.34 ns to 2.37 ns.

---

## 14. Base paper and how this project relates to it

**E. Helal, A. I. Eissa, I. Galton, "DTC Linearization via Mismatch-Noise Cancellation for Digital Fractional-N PLLs," IEEE Transactions on Circuits and Systems I, vol. 69, no. 12, pp. 4993–5006, Dec. 2022.**

| Paper | This project |
|---|---|
| DTC built from unit elements with a segmented DEM encoder | Coarse unit cells with DWA rotation |
| DEM alone removes spurs but leaves mismatch noise | Measured the same: 10.6 to 0.45 LSB average, but 5.5 LSB rms per cycle |
| Adds digital mismatch-noise cancellation (LMS loops) | Not implemented; the natural next step |
| 22 nm FDSOI, 9 bits, 1.4 ps LSB, inside a PLL | 90 nm, 10 bits, 10 ps LSB, standalone DTC |

Other references used: Baird and Fiez 1995 (DWA), Ru et al. 2015 (constant-slope DTC), Dartizio et al. 2023 (low-spur fractional-N PLL with DTC).

---

## 15. Interview questions and short answers

**Q: Why segment the DTC?**
Thermometer coding gives good DNL but grows as 2^N. Binary is small but has large errors at major carries. Segmenting uses thermometer coding for the MSBs, where errors are large, and binary for the LSBs, where errors are bounded.

**Q: Why 4 coarse and 6 fine bits?**
15 coarse cells keep the thermometer decoder, rotator and pointer small (60 MUX2, 4-bit adder). 6 fine bits make each coarse step 640 ps, which one cap-loaded cell can produce, and 63 units on one node give a 10 ps step.

**Q: Why a barrel shifter?**
The pointer can move by any amount from 0 to 14 in one cycle. A logarithmic rotator does any shift in 4 MUX stages with 60 MUX2, with a delay that does not depend on the shift. A crossbar would need 225 switches.

**Q: Why rotate at all?**
Each cell is a little different. Without rotation the same cells are used for the same code, so the errors add up into static INL and spurs. Rotation uses every cell equally, so the error averages to zero and is pushed to high frequency.

**Q: Why DWA rather than random DEM?**
DWA gives first-order noise shaping with only a 4-bit pointer. Random DEM gives white noise and needs a random number generator.

**Q: Does DEM make each output exact?**
No. It fixes the average (0.45 LSB) but each cycle still has about 5.5 LSB rms error with 5.5 % cell mismatch. It suits a PLL, where the loop filters the error.

**Q: Why mod 15 in the pointer?**
There are 15 cells, so the selection wraps after cell 14. The pointer adds the code and subtracts 15 when the sum is 15 or more, done by adding 1 and dropping the carry.

**Q: How are code transitions glitch-free?**
All 21 controls come from flip-flops, so they change at the same instant. The flip-flops are clocked by the falling edge of OUT, when no edge is travelling through the line.

**Q: Why 3 inverters on the clock?**
An odd count turns OUT's falling edge into a rising clock edge. Three adds enough delay for the line to settle, while staying well before the next reference edge.

**Q: Why skewed inverters?**
Only the rising edge carries the delay. A weak pull-up charges the load slowly to set the delay; a strong pull-down resets the line quickly so it is ready for the next cycle.

**Q: Why is the output pulse narrower than the reference?**
Width = REF width + fall delay − rise delay. The rise delay grows with the code but the fall delay stays small, so the pulse narrows (11.3 ns at code 0, 2.6 ns at code 1000 post-layout).

**Q: Why MOS caps and not MIM?**
Higher density, no extra masks, and they match because they are the same devices. NMOS and PMOS in parallel keep the capacitance roughly constant over the voltage swing.

**Q: Why a varactor in the fine bank?**
It stays connected and only its capacitance changes with its control voltage, giving small, uniform 10 ps steps without switches in the signal path.

**Q: Why is your offset 1.5 ns and not 200 ps?**
The edge always passes through 18 MUX2 stages in the coarse bank plus the fine-bank node. That is a fixed cost of the series-bypass structure. It does not affect linearity.

**Q: What happened after layout?**
Wiring capacitance slowed the coarse cell from 640 to 741 ps. I retuned the MCAP and varactor sizes in both schematic and layout, and got 637 ps per coarse cell, 9.956 ps LSB, INL +0.36 LSB post-layout.

**Q: What would you improve?**
PVT corners and fine-bank mismatch; larger delay devices to reduce per-cycle mismatch error; a digital mismatch-noise cancellation like the base paper; a smaller offset; and characterising the code-dependent input timing window.

---

## 16. Key numbers to remember

| Quantity | Schematic | Post-layout |
|---|---|---|
| LSB | 10.001 ps | 9.956 ps |
| DNL | −0.04 / +0.34 LSB | −0.08 / +0.22 LSB |
| INL | −0.01 / +0.58 LSB | −0.05 / +0.36 LSB |
| Rise offset (code 0) | 1.54 ns | 2.99 ns |
| Fall delay at code 0 | — | 1.74 ns |
| Range | 10.23 ns | about 10.19 ns |
| Coarse unit | 639.8 ps | 637.1 ps |
| Power | 71.7 µW | 183.7 µW |
| Transistors | 2107 (encoder 1576) | — |
| Layout size | — | 1639 x 34 µm |
| Mismatch INL, DEM off / on | 10.6 LSB / 0.45 LSB | — |
