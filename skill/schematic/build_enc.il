;; build_enc.il -- segmented DTC encoder, transistor level (built from DTC_lib cells)
;; New cells: XOR2, FA, HA, THERM4, ROT15, PTR, ENC, tb_ENC
load("/home/buet/cds_work/claude/dtc_util.il")
dtcOpenLib("DTC_lib" "/home/buet/cds_work/DTC_lib" "gpdk090")

procedure( dtcNew(cell) dbOpenCellViewByType("DTC_lib" cell "schematic" "schematic" "w"))
procedure( dtcCell(cv cell name xy conns)
  let( (i)
    i = dtcInst(cv "DTC_lib" cell name xy "R0" nil)
    dtcWireAll(cv i append(conns list(list("VDD" "VDD") list("VSS" "VSS"))))
    i))
;; c("A" "x" "B" "y") -> (("A" "x") ("B" "y"))
procedure( c(@rest a)
  let( (r)
    while( a  r = cons(list(car(a) cadr(a)) r)  a = cddr(a))
    reverse(r)))
;; g(cellType instName term net term net ...)
procedure( g(cell name @rest a) list(cell name apply('c a)))
;; Build a block: pins = list((name dir) ...), gates = list(g(...) ...), auto-placed on a grid
procedure( dtcBlock(cell pins gates)
  let( (cv k)
    cv = dtcNew(cell)
    k = 0
    foreach( x gates
      dtcCell(cv car(x) cadr(x) list(mod(k 8)*5.0  -(k/8)*4.0) caddr(x))
      k = k + 1)
    k = 0
    foreach( p append(pins list(list("VDD" "inputOutput") list("VSS" "inputOutput")))
      dtcPin(cv car(p) cadr(p) list(-8.0 4.0 - 0.5*k))
      k = k + 1)
    dtcFinish(cv t)))
procedure( nm(fmt i) sprintf(nil fmt i))

;; ---------- XOR2 (4 NAND2) ----------
dtcBlock("XOR2" list(list("A" "input") list("B" "input") list("Y" "output"))
  list( g("NAND2" "N0" "A" "A"  "B" "B"  "Y" "n0")
        g("NAND2" "N1" "A" "A"  "B" "n0" "Y" "n1")
        g("NAND2" "N2" "A" "n0" "B" "B"  "Y" "n2")
        g("NAND2" "N3" "A" "n1" "B" "n2" "Y" "Y")))

;; ---------- FA: S = A^B^CI, CO = AB + CI(A^B) ----------
dtcBlock("FA" list(list("A" "input") list("B" "input") list("CI" "input")
                   list("S" "output") list("CO" "output"))
  list( g("XOR2"  "X0" "A" "A"  "B" "B"  "Y" "x")
        g("XOR2"  "X1" "A" "x"  "B" "CI" "Y" "S")
        g("NAND2" "N0" "A" "A"  "B" "B"  "Y" "n0")
        g("NAND2" "N1" "A" "x"  "B" "CI" "Y" "n1")
        g("NAND2" "N2" "A" "n0" "B" "n1" "Y" "CO")))

;; ---------- HA: S = A^B, C = AB ----------
dtcBlock("HA" list(list("A" "input") list("B" "input") list("S" "output") list("C" "output"))
  list( g("XOR2"  "X0" "A" "A" "B" "B" "Y" "S")
        g("NAND2" "N0" "A" "A" "B" "B" "Y" "nc")
        g("INV"   "I0" "IN" "nc" "OUT" "C")))

;; ---------- THERM4: 4-bit binary -> 15-bit thermometer, T<j>=1 when B > j ----------
;; 3-bit thermometer t0..t6 from B<2:0> (generated inverted, nt<j>), then
;; T<j> = B3 | t<j>,  T<7> = B3,  T<8+j> = B3 & t<j>
gates = list(
  g("NOR2"  "G0"  "A" "B<1>" "B" "B<0>"  "Y" "nor10")
  g("INV"   "G1"  "IN" "nor10" "OUT" "or10")
  g("NAND2" "G2"  "A" "B<1>" "B" "B<0>"  "Y" "nand10")
  g("INV"   "G3"  "IN" "nand10" "OUT" "and10")
  g("NOR2"  "G4"  "A" "B<2>" "B" "or10"  "Y" "nt<0>")
  g("NOR2"  "G5"  "A" "B<2>" "B" "B<1>"  "Y" "nt<1>")
  g("NOR2"  "G6"  "A" "B<2>" "B" "and10" "Y" "nt<2>")
  g("INV"   "G7"  "IN" "B<2>" "OUT" "nt<3>")
  g("NAND2" "G8"  "A" "B<2>" "B" "or10"  "Y" "nt<4>")
  g("NAND2" "G9"  "A" "B<2>" "B" "B<1>"  "Y" "nt<5>")
  g("NAND2" "G10" "A" "B<2>" "B" "and10" "Y" "nt<6>")
  g("INV"   "G11" "IN" "B<3>" "OUT" "nb3")
  g("INV"   "G12" "IN" "nb3"  "OUT" "T<7>"))
for( j 0 6
  gates = append(gates list(
    g("NAND2" nm("L%d" j) "A" "nb3" "B" nm("nt<%d>" j) "Y" nm("T<%d>" j))
    g("NOR2"  nm("H%d" j) "A" "nb3" "B" nm("nt<%d>" j) "Y" nm("T<%d>" j+8)))))
dtcBlock("THERM4" list(list("B<3:0>" "input") list("T<14:0>" "output")) gates)

;; ---------- ROT15: barrel rotator, R<i> = T<(i - P) mod 15>, 4 stages x 15 MUX2 ----------
gates = nil
for( k 0 3
  for( i 0 14
    let( (sh in out)
      sh = nth(k list(1 2 4 8))
      in  = if( k == 0 "T<%d>" sprintf(nil "s%d<%%d>" k))
      out = if( k == 3 "R<%d>" sprintf(nil "s%d<%%d>" k+1))
      gates = append(gates list(
        g("MUX2" sprintf(nil "M%d_%d" k i)
          "D0" nm(in i)  "D1" nm(in mod(i - sh + 15 15))
          "S" nm("P<%d>" k)  "Y" nm(out i)))))))
dtcBlock("ROT15" list(list("T<14:0>" "input") list("P<3:0>" "input") list("R<14:0>" "output")) gates)

;; ---------- PTR: DWA pointer, P <- (P + N) mod 15 on rising CLK, P=0 on RN=0 ----------
;; s<4:0> = P + N ; if s >= 15 then next = (s + 1)<3:0> else next = s<3:0>
gates = list(
  g("HA" "A0" "A" "P<0>" "B" "N<0>" "S" "s<0>" "C" "c1")
  g("FA" "A1" "A" "P<1>" "B" "N<1>" "CI" "c1" "S" "s<1>" "CO" "c2")
  g("FA" "A2" "A" "P<2>" "B" "N<2>" "CI" "c2" "S" "s<2>" "CO" "c3")
  g("FA" "A3" "A" "P<3>" "B" "N<3>" "CI" "c3" "S" "s<3>" "CO" "s4")
  g("NAND2" "D0" "A" "s<3>" "B" "s<2>" "Y" "d1")
  g("NAND2" "D1" "A" "s<1>" "B" "s<0>" "Y" "d2")
  g("NOR2"  "D2" "A" "d1"   "B" "d2"   "Y" "all1")
  g("NOR2"  "D3" "A" "s4"   "B" "all1" "Y" "nge")
  g("INV"   "D4" "IN" "nge" "OUT" "ge")
  g("HA"   "I0" "A" "s<0>" "B" "ge" "S" "pn<0>" "C" "i1")
  g("HA"   "I1" "A" "s<1>" "B" "i1" "S" "pn<1>" "C" "i2")
  g("HA"   "I2" "A" "s<2>" "B" "i2" "S" "pn<2>" "C" "i3")
  g("XOR2" "I3" "A" "s<3>" "B" "i3" "Y" "pn<3>"))
for( k 0 3
  gates = append(gates list(
    g("DFFR" nm("R%d" k) "D" nm("pn<%d>" k) "CLK" "CLK" "RN" "RN" "Q" nm("P<%d>" k)))))
dtcBlock("PTR" list(list("N<3:0>" "input") list("CLK" "input") list("RN" "input")
                    list("P<3:0>" "output")) gates)

;; ---------- ENC: complete encoder ----------
;; D<9:6> coarse -> thermometer -> rotator (pointer gated by DEM_EN) -> 15 flip-flops -> SEL<14:0>
;; D<5:0> fine   -> 6 flip-flops -> F<5:0>.  All 21 controls come straight from flip-flops.
gates = list(
  g("THERM4" "XT" "B<3:0>" "D<9:6>" "T<14:0>" "t<14:0>")
  g("PTR"    "XP" "N<3:0>" "D<9:6>" "CLK" "CLK" "RN" "RN" "P<3:0>" "P<3:0>")
  g("ROT15"  "XR" "T<14:0>" "t<14:0>" "P<3:0>" "pe<3:0>" "R<14:0>" "r<14:0>"))
for( k 0 3
  gates = append(gates list(
    g("NAND2" nm("GN%d" k) "A" nm("P<%d>" k) "B" "DEM_EN" "Y" nm("npe<%d>" k))
    g("INV"   nm("GI%d" k) "IN" nm("npe<%d>" k) "OUT" nm("pe<%d>" k)))))
for( i 0 14
  gates = append(gates list(
    g("DFFR" nm("XS_%d" i) "D" nm("r<%d>" i) "CLK" "CLK" "RN" "RN" "Q" nm("SEL<%d>" i)))))
for( i 0 5
  gates = append(gates list(
    g("DFFR" nm("XF_%d" i) "D" nm("D<%d>" i) "CLK" "CLK" "RN" "RN" "Q" nm("F<%d>" i)))))
dtcBlock("ENC" list(list("D<9:0>" "input") list("CLK" "input") list("RN" "input")
                    list("DEM_EN" "input") list("SEL<14:0>" "output") list("F<5:0>" "output")
                    list("P<3:0>" "output")) gates)

;; ---------- tb_ENC ----------
cv = dtcNew("tb_ENC")
procedure( tbSrc(cv name net xy v1 v2 td pw per)
  let( (v)
    v = dtcInst(cv "analogLib" "vpulse" name xy "R0"
          list(list("v1" v1) list("v2" v2) list("td" td) list("tr" "50p")
               list("tf" "50p") list("pw" pw) list("per" per)))
    dtcWireAll(cv v list(list("PLUS" net) list("MINUS" "gnd!")))))
v = dtcInst(cv "analogLib" "vdc" "V0" -4:0 "R0" list(list("vdc" "VDD")))
dtcWireAll(cv v list(list("PLUS" "vdd") list("MINUS" "gnd!")))
gi = dtcInst(cv "analogLib" "gnd" "G0" -4:-2 "R0" nil)
dtcWireAll(cv gi list(list("gnd!" "gnd!")))
;; code is updated on the rising edge of clk (12.5 ns + k*25 ns); inputs change at k*25 ns
tbSrc(cv "VCLK" "clk" -2:0 "0" "VDD" "12.5n" "12.5n" "25n")
tbSrc(cv "VRN"  "rn"   0:0 "0" "VDD" "5n" "1" "2")
tbSrc(cv "VDEM" "dem"  2:0 "VDD" "0" "1000n" "1" "2")      ; DEM on for 40 cycles, then off
;; fine bits: plain binary-ish pattern
for( k 0 5
  tbSrc(cv nm("VD%d" k) nm("d<%d>" k) list(-2.0 + 2*k -3.0) "0" "VDD" "25n"
        sprintf(nil "%dn" 25*(k+1)) sprintf(nil "%dn" 50*(k+1))))
;; coarse bits: periods 2,3,5,7 clock cycles -> many different code steps
tbSrc(cv "VD6" "d<6>" -2:-6 "0" "VDD" "25n" "25n"  "50n")
tbSrc(cv "VD7" "d<7>"  0:-6 "0" "VDD" "25n" "50n"  "75n")
tbSrc(cv "VD8" "d<8>"  2:-6 "0" "VDD" "25n" "75n"  "125n")
tbSrc(cv "VD9" "d<9>"  4:-6 "0" "VDD" "25n" "100n" "175n")
i = dtcInst(cv "DTC_lib" "ENC" "XE" 14:0 "R0" nil)
dtcWireAll(cv i c("D<9:0>" "d<9:0>" "CLK" "clk" "RN" "rn" "DEM_EN" "dem"
                  "SEL<14:0>" "sel<14:0>" "F<5:0>" "f<5:0>" "P<3:0>" "p<3:0>"
                  "VDD" "vdd" "VSS" "gnd!"))
dtcFinish(cv nil)

printf("BUILD_DONE\n")
exit()
