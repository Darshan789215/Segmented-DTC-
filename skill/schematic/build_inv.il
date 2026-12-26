;; build_inv.il -- test cell: CMOS inverter + testbench in DTC_lib (gpdk090)
load("/home/buet/cds_work/claude/dtc_util.il")
dtcOpenLib("DTC_lib" "/home/buet/cds_work/DTC_lib" "gpdk090")

;; ---------- INV schematic ----------
cv = dbOpenCellViewByType("DTC_lib" "INV" "schematic" "schematic" "w")
dtcMos(cv "pmos1v" "MP0" 0:0.75 "480n" "100n" "OUT" "IN" "VDD" "VDD")
dtcMos(cv "nmos1v" "MN0" 0:-0.75 "240n" "100n" "OUT" "IN" "VSS" "VSS")
dtcPin(cv "IN"  "input"       -1.5:0)
dtcPin(cv "OUT" "output"       1.5:0)
dtcPin(cv "VDD" "inputOutput"  0:2)
dtcPin(cv "VSS" "inputOutput"  0:-2)
dtcFinish(cv t)

;; ---------- tb_INV: vpulse -> INV(I0) -> n1 -> INV(I1) -> OUT -> 2fF ----------
cv = dbOpenCellViewByType("DTC_lib" "tb_INV" "schematic" "schematic" "w")
v = dtcInst(cv "analogLib" "vdc" "V0" -3:0 "R0" list(list("vdc" "VDD")))
dtcWireAll(cv v list(list("PLUS" "vdd") list("MINUS" "gnd!")))
v = dtcInst(cv "analogLib" "vpulse" "V1" -1.5:0 "R0"
      list(list("v1" "0") list("v2" "VDD") list("td" "1n") list("tr" "20p")
           list("tf" "20p") list("pw" "2n") list("per" "4n")))
dtcWireAll(cv v list(list("PLUS" "in") list("MINUS" "gnd!")))
i = dtcInst(cv "DTC_lib" "INV" "I0" 1:0 "R0" nil)
dtcWireAll(cv i list(list("IN" "in") list("OUT" "n1") list("VDD" "vdd") list("VSS" "gnd!")))
i = dtcInst(cv "DTC_lib" "INV" "I1" 3:0 "R0" nil)
dtcWireAll(cv i list(list("IN" "n1") list("OUT" "out") list("VDD" "vdd") list("VSS" "gnd!")))
c = dtcInst(cv "analogLib" "cap" "C0" 5:0 "R0" list(list("c" "2f")))
dtcWireAll(cv c list(list("PLUS" "out") list("MINUS" "gnd!")))
g = dtcInst(cv "analogLib" "gnd" "G0" -3:-1.5 "R0" nil)
dtcWireAll(cv g list(list("gnd!" "gnd!")))
dtcFinish(cv nil)

printf("BUILD_DONE\n")
exit()
