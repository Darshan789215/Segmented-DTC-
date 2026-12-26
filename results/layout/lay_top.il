;; lay_top.il -- bank-level layouts: CBANK (18 CUNIT instances), FBANK (flat row), DTC_CORE
load("/home/buet/cds_work/claude/layout/lay_gen.il")
INVc = list(0.24 0.10 0.48 0.10)
procedure( envNum(n d) if( getShellEnvVar(n) evalstring(getShellEnvVar(n)) d))
WFl = envNum("WF_UM" 0.175)  LFl = envNum("LF_UM" 0.19)

;; centre of the Metal1 pin shape of terminal t in layout master cv
procedure( ltPin(cv tn)
  let( (term bb)
    term = car(setof(x cv~>terminals x~>name == tn))
    bb = car(term~>pins)~>fig~>bBox
    list((xCoord(car(bb)) + xCoord(cadr(bb)))/2.0 (yCoord(car(bb)) + yCoord(cadr(bb)))/2.0)))
;; a pin on the top cell over a point (Metal1 0.12 x 0.12 + labels)
procedure( ltPinAt(cv name dir p)
  layPin(cv name dir xCoord(p) - 0.06 yCoord(p) - 0.06 xCoord(p) + 0.06 yCoord(p) + 0.06))
;; Metal1 jumper from an output strap at po to an input pad at pi (horizontal at y 0.72)
procedure( ltJump(cv po pi)
  layRect(cv "Metal1" xCoord(po) - 0.06 0.66 xCoord(pi) 0.78))

;; ---- CBANK: UDA UD0 U0..U14 UD1 in a row, OUT(k) -> IN(k+1) ----
procedure( ltCBANK()
  let( (cu bb P cv names x pin pout psel inst k)
    cu = dbOpenCellViewByType("DTC_lib" "CUNIT" "layout")
    bb = cu~>bBox  P = xCoord(cadr(bb)) - xCoord(car(bb))
    pin = ltPin(cu "IN")  pout = ltPin(cu "OUT")  psel = ltPin(cu "SEL")
    cv = dbOpenCellViewByType("DTC_lib" "CBANK" "layout" "maskLayout" "w")
    names = append(list("UDA" "UD0") append(foreach(mapcar i '(0 1 2 3 4 5 6 7 8 9 10 11 12 13 14) sprintf(nil "U%d" i)) list("UD1")))
    k = 0
    foreach( n names
      x = k * P
      dbCreateInst(cv cu n x:0 "R0")
      ;; select: dummies tied to VSS (Metal1 from the SEL pad down to the rail), others get a pin
      if( member(n list("UDA" "UD0" "UD1"))
        let( (xs) xs = x + xCoord(psel)
          layRect(cv "Metal2" xs - 0.10 -0.81 xs + 0.10 yCoord(psel))
          layVia(cv "M2_M1" xs -0.68)
          layRect(cv "Metal1" xs - 0.13 -0.82 xs + 0.45 -0.54))
        ltPinAt(cv sprintf(nil "SEL<%s>" substring(n 2)) "input" list(x + xCoord(psel) yCoord(psel))))
      when( k > 0  ltJump(cv list(x - P + xCoord(pout) 0) list(x + xCoord(pin) 0)))
      k++)
    ltPinAt(cv "IN" "input" pin)
    ltPinAt(cv "OUT" "output" list((k - 1) * P + xCoord(pout) yCoord(pout)))
    layPin(cv "VDD" "inputOutput" xCoord(car(bb)) 2.24 (k - 1) * P + xCoord(cadr(bb)) 2.48)
    layPin(cv "VSS" "inputOutput" xCoord(car(bb)) -0.80 (k - 1) * P + xCoord(cadr(bb)) -0.56)
    printf("LAY CBANK bbox=%L\n" cv~>bBox)
    dbSave(cv) dbClose(cv)))

;; ---- FBANK: IA IB IW, 63 fine units grouped by bit, IO IO1 IO2 (flat, from the generators) ----
procedure( ltFBANK()
  let( (cols pins)
    cols = list(append(list("inv" "IA" "IN" "a") INVc) append(list("inv" "IB" "a" "b") INVc)
                list("inv" "IW" "b" "X" 0.12 0.40 0.48 0.10))
    for( k 0 5
      for( j 0 round(expt(2 k)) - 1
        cols = append(cols list(
          append(list("inv" sprintf(nil "IC%d_%d" k j) sprintf(nil "F<%d>" k) sprintf(nil "cb%d_%d" k j)) INVc)
          list("var" sprintf(nil "MV%d_%d" k j) "X" sprintf(nil "cb%d_%d" k j) WFl LFl)))))
    cols = append(cols list(append(list("inv" "IO" "X" "y") INVc) append(list("inv" "IO1" "y" "yb") INVc)
                            append(list("inv" "IO2" "yb" "OUT") INVc)))
    pins = list(list("IN" "input") list("OUT" "output") list("VDD" "inputOutput") list("VSS" "inputOutput"))
    for( k 0 5  pins = cons(list(sprintf(nil "F<%d>" k) "input") pins))
    lgBuild("FBANK" cols pins)))

;; ---- DTC_CORE: CBANK then FBANK in the same row ----
procedure( ltCORE()
  let( (cb fb cv xf bb i)
    cb = dbOpenCellViewByType("DTC_lib" "CBANK" "layout")
    fb = dbOpenCellViewByType("DTC_lib" "FBANK" "layout")
    cv = dbOpenCellViewByType("DTC_lib" "DTC_CORE" "layout" "maskLayout" "w")
    xf = xCoord(cadr(cb~>bBox)) - xCoord(car(fb~>bBox))
    dbCreateInst(cv cb "XC" 0:0 "R0")
    dbCreateInst(cv fb "XF" xf:0 "R0")
    ;; rails continuous across the joint
    layRect(cv "Metal1" xCoord(cadr(cb~>bBox)) - 1.0 -0.80 xf + xCoord(car(fb~>bBox)) + 1.0 -0.56)
    layRect(cv "Metal1" xCoord(cadr(cb~>bBox)) - 1.0 2.24 xf + xCoord(car(fb~>bBox)) + 1.0 2.48)
    ltJump(cv ltPin(cb "OUT") list(xf + xCoord(ltPin(fb "IN")) 0))
    ltPinAt(cv "IN" "input" ltPin(cb "IN"))
    ltPinAt(cv "OUT" "output" list(xf + xCoord(ltPin(fb "OUT")) yCoord(ltPin(fb "OUT"))))
    for( i 0 14  ltPinAt(cv sprintf(nil "SEL<%d>" i) "input" ltPin(cb sprintf(nil "SEL<%d>" i))))
    for( i 0 5   ltPinAt(cv sprintf(nil "F<%d>" i) "input"
                   list(xf + xCoord(ltPin(fb sprintf(nil "F<%d>" i))) yCoord(ltPin(fb sprintf(nil "F<%d>" i))))))
    bb = cv~>bBox
    layPin(cv "VDD" "inputOutput" xCoord(car(bb)) 2.24 xCoord(cadr(bb)) 2.48)
    layPin(cv "VSS" "inputOutput" xCoord(car(bb)) -0.80 xCoord(cadr(bb)) -0.56)
    printf("LAY DTC_CORE bbox=%L\n" cv~>bBox)
    dbSave(cv) dbClose(cv)))

cells = parseString(getShellEnvVar("LAY_CELLS") " ")
when( member("CBANK" cells) ltCBANK())
when( member("FBANK" cells) ltFBANK())
when( member("DTC_CORE" cells) ltCORE())
printf("LAY_DONE\n")
exit()
