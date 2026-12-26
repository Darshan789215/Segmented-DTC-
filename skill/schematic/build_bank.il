;; build_bank.il -- coarse and fine delay banks (transistor level, gpdk090)
;; Cells: SKN, SKP, MCAP, DEL, CUNIT, CBANK, FUNIT, FBANK, DTC_CORE, tb_CORE
;; WCC = width of the MOS load capacitors in the coarse delay element (sets 640 ps)
;; WF  = width of the unit varactor in the fine bank (sets 10 ps per LSB)
load("/home/buet/cds_work/claude/dtc_util.il")
load("/home/buet/cds_work/claude/dtc_blk.il")
dtcOpenLib("DTC_lib" "/home/buet/cds_work/DTC_lib" "gpdk090")
WCC = "336.7n"
WF  = "164.5n"

;; MOS used as capacitor / varactor: gate = g, drain and source = sd, bulk = b
procedure( dtcCapMos(cv type name xy w l mult g sd b)
  let( (inst)
    inst = dtcInst(cv "gpdk090" type name xy "R0"
             list(list("w" w) list("fw" w) list("l" l) list("fingers" "1") list("m" mult)))
    dtcWireAll(cv inst list(list("D" sd) list("G" g) list("S" sd) list("B" b)))
    inst))

;; ---------- SKN / SKP: skewed inverters = slow in one direction, fast in the other ----------
;; SKN: weak NMOS, strong PMOS -> output falls slowly, rises fast
;; SKP: weak PMOS, strong NMOS -> output rises slowly, falls fast
;; Used so that only the rising reference edge is delayed; the falling edge resets the line quickly.
cv = dtcNew("SKN")
dtcMos(cv "pmos1v" "MP0" 0:0.75  "480n" "100n" "OUT" "IN" "VDD" "VDD")
dtcMos(cv "nmos1v" "MN0" 0:-0.75 "120n" "400n" "OUT" "IN" "VSS" "VSS")
dtcPin(cv "IN" "input" -1.5:0)  dtcPin(cv "OUT" "output" 1.5:0)
dtcPin(cv "VDD" "inputOutput" 0:2)  dtcPin(cv "VSS" "inputOutput" 0:-2)
dtcFinish(cv t)
cv = dtcNew("SKP")
dtcMos(cv "pmos1v" "MP0" 0:0.75  "240n" "400n" "OUT" "IN" "VDD" "VDD")
dtcMos(cv "nmos1v" "MN0" 0:-0.75 "240n" "100n" "OUT" "IN" "VSS" "VSS")
dtcPin(cv "IN" "input" -1.5:0)  dtcPin(cv "OUT" "output" 1.5:0)
dtcPin(cv "VDD" "inputOutput" 0:2)  dtcPin(cv "VSS" "inputOutput" 0:-2)
dtcFinish(cv t)

;; ---------- MCAP: MOS load capacitor on node A (NMOS to VSS + PMOS to VDD) ----------
cv = dtcNew("MCAP")
dtcCapMos(cv "pmos1v" "MP0" 0:0.75  WCC "500n" "1" "A" "VDD" "VDD")
dtcCapMos(cv "nmos1v" "MN0" 0:-0.75 WCC "500n" "1" "A" "VSS" "VSS")
dtcPin(cv "A" "input" -1.5:0)
dtcPin(cv "VDD" "inputOutput" 0:2)  dtcPin(cv "VSS" "inputOutput" 0:-2)
dtcFinish(cv t)

;; ---------- DEL: 640 ps delay element = SKN + MCAP, then SKP + MCAP (rising edge slow, falling edge fast) ----------
dtcBlock("DEL" list(list("IN" "input") list("OUT" "output"))
  list( g("SKN"  "I0" "IN" "IN" "OUT" "n1")
        g("MCAP" "C0" "A" "n1")
        g("SKP"  "I1" "IN" "n1" "OUT" "OUT")
        g("MCAP" "C1" "A" "OUT")))

;; ---------- CUNIT: coarse unit cell, SEL=1 adds one DEL (640 ps), SEL=0 bypasses it ----------
dtcBlock("CUNIT" list(list("IN" "input") list("SEL" "input") list("OUT" "output"))
  list( g("DEL"  "X0" "IN" "IN" "OUT" "d")
        g("MUX2" "M0" "D0" "IN" "D1" "d" "S" "SEL" "Y" "OUT")))

;; ---------- CBANK: 15 unit cells in series, plus dummy cells (SEL=0): two in front, one behind ----------
;; the dummies make the input edge and the output load of every real cell identical
gates = list( g("CUNIT" "UDA" "IN" "IN" "SEL" "VSS" "OUT" "na")
              g("CUNIT" "UD0" "IN" "na" "SEL" "VSS" "OUT" "n<0>"))
for( i 0 14
  gates = append(gates list(
    g("CUNIT" nm("U%d" i) "IN" nm("n<%d>" i) "SEL" nm("SEL<%d>" i) "OUT" nm("n<%d>" i+1)))))
gates = append(gates list( g("CUNIT" "UD1" "IN" "n<15>" "SEL" "VSS" "OUT" "OUT")))
dtcBlock("CBANK" list(list("IN" "input") list("SEL<14:0>" "input") list("OUT" "output")) gates)

;; ---------- FUNIT: fine unit = NMOS varactor on node A + its own control inverter ----------
;; C=1 pulls the varactor source/drain low -> channel forms -> more capacitance on A
cv = dtcNew("FUNIT")
dtcCell(cv "INV" "IC" 0:0 c("IN" "C" "OUT" "cb"))
dtcCapMos(cv "nmos1v" "MV" 4:0 WF "200n" "1" "A" "cb" "VSS")
dtcPin(cv "A" "input" -4:1)  dtcPin(cv "C" "input" -4:0)
dtcPin(cv "VDD" "inputOutput" -4:3)  dtcPin(cv "VSS" "inputOutput" -4:-3)
dtcFinish(cv t)

;; ---------- FBANK: fine bank, 63 identical FUNITs on one slow node X ----------
;; bit k switches 2^k units, so the weights are exact multiples of one unit
gates = list( g("INV"  "IA" "IN" "IN" "OUT" "a")
              g("INV"  "IB" "IN" "a"  "OUT" "b")
              g("SKN"  "IW" "IN" "b"  "OUT" "X")
              g("INV"  "IO" "IN" "X"  "OUT" "y")
              g("INV"  "IO1" "IN" "y"  "OUT" "yb")     ; output buffer: makes the delay
              g("INV"  "IO2" "IN" "yb" "OUT" "OUT"))   ; independent of the load on OUT
for( k 0 5
  for( j 0 expt(2 k)-1
    gates = append(gates list(
      g("FUNIT" sprintf(nil "U%d_%d" k j) "A" "X" "C" nm("F<%d>" k))))))
dtcBlock("FBANK" list(list("IN" "input") list("F<5:0>" "input") list("OUT" "output")) gates)

;; ---------- DTC_CORE: coarse bank followed by fine bank ----------
dtcBlock("DTC_CORE" list(list("IN" "input") list("SEL<14:0>" "input") list("F<5:0>" "input")
                         list("OUT" "output"))
  list( g("CBANK" "XC" "IN" "IN" "SEL<14:0>" "SEL<14:0>" "OUT" "mid")
        g("FBANK" "XF" "IN" "mid" "F<5:0>" "F<5:0>" "OUT" "OUT")))

;; ---------- tb_CORE: static controls from design variables S0..S14, B0..B5 (0 or 1) ----------
cv = dtcNew("tb_CORE")
v = dtcInst(cv "analogLib" "vdc" "V0" -4:0 "R0" list(list("vdc" "VDD")))
dtcWireAll(cv v c("PLUS" "vdd" "MINUS" "gnd!"))
gi = dtcInst(cv "analogLib" "gnd" "G0" -4:-2 "R0" nil)
dtcWireAll(cv gi c("gnd!" "gnd!"))
v = dtcInst(cv "analogLib" "vpulse" "VIN" -2:0 "R0"
      list(list("v1" "0") list("v2" "VDD") list("td" "1n") list("tr" "50p")
           list("tf" "50p") list("pw" "12.5n") list("per" "25n")))
dtcWireAll(cv v c("PLUS" "in" "MINUS" "gnd!"))
for( i 0 14
  v = dtcInst(cv "analogLib" "vdc" nm("VS%d" i) list(2.0*i -4.0) "R0"
        list(list("vdc" sprintf(nil "VDD*S%d" i))))
  dtcWireAll(cv v c("PLUS" nm("sel<%d>" i) "MINUS" "gnd!")))
for( i 0 5
  v = dtcInst(cv "analogLib" "vdc" nm("VB%d" i) list(2.0*i -8.0) "R0"
        list(list("vdc" sprintf(nil "VDD*B%d" i))))
  dtcWireAll(cv v c("PLUS" nm("f<%d>" i) "MINUS" "gnd!")))
i = dtcInst(cv "DTC_lib" "DTC_CORE" "XD" 8:2 "R0" nil)
dtcWireAll(cv i c("IN" "in" "SEL<14:0>" "sel<14:0>" "F<5:0>" "f<5:0>" "OUT" "out"
                  "VDD" "vdd" "VSS" "gnd!"))
cl = dtcInst(cv "analogLib" "cap" "CL" 14:2 "R0" list(list("c" "5f")))
dtcWireAll(cv cl c("PLUS" "out" "MINUS" "gnd!"))
dtcFinish(cv nil)
printf("BUILD_DONE\n")
exit()
