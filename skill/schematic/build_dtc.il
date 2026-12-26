;; build_dtc.il -- complete segmented DTC: encoder + delay banks (cell DTC) and testbench tb_DTC
load("/home/buet/cds_work/claude/dtc_util.il")
load("/home/buet/cds_work/claude/dtc_blk.il")
dtcOpenLib("DTC_lib" "/home/buet/cds_work/DTC_lib" "gpdk090")

;; The code register is clocked by the falling edge of the DTC's own output (through 3 inverters):
;; by then the delayed pulse has left the line and every node is low, so changing SEL / F
;; cannot create an extra edge. The new code is used by the next rising REF edge.
dtcBlock("DTC" list(list("D<9:0>" "input") list("REF" "input") list("RN" "input")
                    list("DEM_EN" "input") list("OUT" "output") list("P<3:0>" "output"))
  list( g("ENC" "XE" "D<9:0>" "D<9:0>" "CLK" "uclk" "RN" "RN" "DEM_EN" "DEM_EN"
          "SEL<14:0>" "sel<14:0>" "F<5:0>" "f<5:0>" "P<3:0>" "P<3:0>")
        g("DTC_CORE" "XD" "IN" "REF" "SEL<14:0>" "sel<14:0>" "F<5:0>" "f<5:0>" "OUT" "OUT")
        g("INV" "IU0" "IN" "OUT" "OUT" "u0")
        g("INV" "IU1" "IN" "u0"  "OUT" "u1")
        g("INV" "IU2" "IN" "u1"  "OUT" "uclk")))

cv = dtcNew("tb_DTC")
procedure( tbSrc(cv name net xy v1 v2 td pw per)
  let( (v)
    v = dtcInst(cv "analogLib" "vpulse" name xy "R0"
          list(list("v1" v1) list("v2" v2) list("td" td) list("tr" "50p")
               list("tf" "50p") list("pw" pw) list("per" per)))
    dtcWireAll(cv v c("PLUS" net "MINUS" "gnd!"))))
v = dtcInst(cv "analogLib" "vdc" "V0" -4:0 "R0" list(list("vdc" "VDD")))
dtcWireAll(cv v c("PLUS" "vdd" "MINUS" "gnd!"))
gi = dtcInst(cv "analogLib" "gnd" "G0" -4:-2 "R0" nil)
dtcWireAll(cv gi c("gnd!" "gnd!"))
;; 40 MHz reference, rising edges at 1 ns + k*25 ns; data changes 5 ns after each rising edge
tbSrc(cv "VREF" "ref" -2:0 "0" "VDD" "1n" "12.5n" "25n")
tbSrc(cv "VRN"  "rn"   0:0 "0" "VDD" "0.5n" "1" "2")
tbSrc(cv "VDEM" "dem"  2:0 "VDD" "0" "505n" "1" "2")       ; DEM on for 20 cycles, then off
for( k 0 5
  tbSrc(cv nm("VD%d" k) nm("d<%d>" k) list(-2.0 + 2*k -3.0) "0" "VDD" "6n"
        sprintf(nil "%dn" 25*(k+1)) sprintf(nil "%dn" 50*(k+1))))
tbSrc(cv "VD6" "d<6>" -2:-6 "0" "VDD" "6n" "25n"  "50n")
tbSrc(cv "VD7" "d<7>"  0:-6 "0" "VDD" "6n" "50n"  "75n")
tbSrc(cv "VD8" "d<8>"  2:-6 "0" "VDD" "6n" "75n"  "125n")
tbSrc(cv "VD9" "d<9>"  4:-6 "0" "VDD" "6n" "100n" "175n")
i = dtcInst(cv "DTC_lib" "DTC" "XDTC" 14:0 "R0" nil)
dtcWireAll(cv i c("D<9:0>" "d<9:0>" "REF" "ref" "RN" "rn" "DEM_EN" "dem" "OUT" "out"
                  "P<3:0>" "p<3:0>" "VDD" "vdd" "VSS" "gnd!"))
cl = dtcInst(cv "analogLib" "cap" "CL" 20:0 "R0" list(list("c" "5f")))
dtcWireAll(cv cl c("PLUS" "out" "MINUS" "gnd!"))
dtcFinish(cv nil)
printf("BUILD_DONE\n")
exit()
