;; lay_cells.il -- layouts of the delay-setting cells from lay_gen.il column generators
;; sizes (um) from the schematics; WCC 336.7n -> 0.335 and WF 164.5n -> 0.165 (5 nm grid)
load("/home/buet/cds_work/claude/layout/lay_gen.il")
INVc = list(0.24 0.10 0.48 0.10)
;; capacitor sizes (um) from the environment, so layout and schematic are tuned together
procedure( envNum(n d) if( getShellEnvVar(n) evalstring(getShellEnvVar(n)) d))
WCCl = envNum("WCC_UM" 0.335)  LCCl = envNum("LCC_UM" 0.50)
WFl = envNum("WF_UM" 0.165)    LFl = envNum("LF_UM" 0.20)
procedure( delCols(in out)
  list(
    list("inv" "I0" in "n1" 0.12 0.40 0.48 0.10)       ; SKN
    list("cap" "C0" "n1" WCCl LCCl)                   ; MCAP
    list("inv" "I1" "n1" out 0.24 0.10 0.24 0.40)      ; SKP
    list("cap" "C1" out WCCl LCCl)))                  ; MCAP
procedure( muxCols(d0 d1 s y)
  list(
    append(list("inv" "ISB" s "sb") INVc)
    append(list("tg" "TG0" d0 "x" "sb" s) INVc)
    append(list("tg" "TG1" d1 "x" s "sb") INVc)
    append(list("inv" "IB0" "x" "xb") INVc)
    append(list("inv" "IB1" "xb" y) INVc)))
sup = list(list("VDD" "inputOutput") list("VSS" "inputOutput"))
cells = parseString(getShellEnvVar("LAY_CELLS") " ")
when( member("DEL" cells)
  lgBuild("DEL" delCols("IN" "OUT") append(list(list("IN" "input") list("OUT" "output")) sup)))
when( member("MUX2" cells)
  lgBuild("MUX2" muxCols("D0" "D1" "S" "Y")
          append(list(list("D0" "input") list("D1" "input") list("S" "input") list("Y" "output")) sup)))
when( member("CUNIT" cells)
  lgBuild("CUNIT"
          append(delCols("IN" "d") muxCols("IN" "d" "SEL" "OUT"))
          append(list(list("IN" "input") list("SEL" "input") list("OUT" "output")) sup)))
when( member("FUNIT" cells)
  lgBuild("FUNIT" list(append(list("inv" "IC" "C" "cb") INVc) list("var" "MV" "A" "cb" WFl LFl))
          append(list(list("A" "inputOutput") list("C" "input")) sup)))
printf("LAY_DONE\n")
exit()
