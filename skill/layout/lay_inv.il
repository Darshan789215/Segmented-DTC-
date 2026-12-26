;; lay_inv.il -- layout of DTC_lib/INV (PMOS 480n/100n, NMOS 240n/100n), all dimensions in um
load("/home/buet/cds_work/claude/lay_util.il")
cv = dbOpenCellViewByType("DTC_lib" "INV" "layout" "maskLayout" "w")
layMos(cv "nmos1v" "MN0" 0.0 0.0 240e-9 100e-9)        ; active y 0..0.24
layMos(cv "pmos1v" "MP0" 0.0 1.2 480e-9 100e-9)        ; active y 1.2..1.68
;; gate: poly between the two devices, poly contact on the left = IN
layRect(cv "Poly" 0.0 0.42 0.1 1.02)
layRect(cv "Poly" -0.26 0.66 0.1 0.78)
layVia(cv "M1_PO" -0.26 0.72)
layRect(cv "Metal1" -0.38 0.55 -0.14 0.89)       ; enlarged pad (minimum Metal1 area)
;; output: drains joined in Metal1
layRect(cv "Metal1" 0.20 0.0 0.32 1.68)
;; VSS rail + source strap + substrate tap
layRect(cv "Metal1" -0.6 -0.8 0.7 -0.56)
layRect(cv "Metal1" -0.22 -0.56 -0.10 0.24)
layVia(cv "M1_PSUB" 0.05 -0.68)
;; VDD rail + source strap + n-well tap (well extended to enclose the tap)
layRect(cv "Metal1" -0.6 2.24 0.7 2.48)
layRect(cv "Metal1" -0.22 1.2 -0.10 2.24)
layVia(cv "M1_NWELL" 0.05 2.36)
layRect(cv "Nwell" -0.46 1.02 0.56 2.66)
layPin(cv "IN"  "input"       -0.38 0.55 -0.14 0.89)
layPin(cv "OUT" "output"       0.20 0.60  0.32 0.84)
layPin(cv "VDD" "inputOutput" -0.6  2.24  0.7  2.48)
layPin(cv "VSS" "inputOutput" -0.6 -0.8   0.7 -0.56)
printf("LAY INV bbox=%L\n" cv~>bBox)
dbSave(cv) dbClose(cv)
printf("LAY_DONE\n")
exit()
