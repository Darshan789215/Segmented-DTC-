;; dtc_util.il -- helper procedures for generating DTC schematics in batch Virtuoso
;; Connection style: every instance terminal gets a short wire stub with a net label;
;; identical labels/pin names join into one net.

procedure( dtcOpenLib(libName libPath techLib)
  let( (lib)
    lib = ddGetObj(libName)
    unless( lib
      lib = ddCreateLib(libName libPath)
      printf("DTC: created library %s at %s\n" libName libPath))
    techSetTechLibName(lib techLib)
    lib))

;; Center of an instance terminal's pin, in schematic coordinates
procedure( dtcTermPoint(inst termName)
  let( (term fig bb pt)
    term = car(setof(x inst~>master~>terminals x~>name == termName))
    unless( term error("DTC: %s has no terminal %s" inst~>name termName))
    fig = car(car(term~>pins)~>figs)
    bb = fig~>bBox
    pt = list( (xCoord(car(bb)) + xCoord(cadr(bb)))/2.0
               (yCoord(car(bb)) + yCoord(cadr(bb)))/2.0 )
    dbTransformPoint(pt inst~>transform)))

;; Stub from the terminal, pointing away from the instance center, labelled with net
procedure( dtcConnect(cv inst termName net)
  let( (p c dx dy q w L)
    L = 0.125
    p = dtcTermPoint(inst termName)
    c = centerBox(inst~>bBox)
    dx = xCoord(p) - xCoord(c)
    dy = yCoord(p) - yCoord(c)
    if( abs(dx) >= abs(dy)
      q = list(xCoord(p) + if(dx >= 0 L -L) yCoord(p))
      q = list(xCoord(p) yCoord(p) + if(dy >= 0 L -L)))
    w = car(schCreateWire(cv "draw" "full" list(p q) 0.0625 0.0625 0.0))
    schCreateWireLabel(cv w q net "lowerLeft" "R0" "stick" 0.0625 nil)
    w))

;; Place an instance; props is a list of (name value) string pairs
procedure( dtcInst(cv lib cell name xy orient props)
  let( (master inst)
    master = dbOpenCellViewByType(lib cell "symbol")
    unless( master error("DTC: cannot open %s/%s symbol" lib cell))
    inst = dbCreateInst(cv master name xy orient)
    foreach( pr props dbReplaceProp(inst car(pr) "string" cadr(pr)))
    inst))

;; Connect several terminals at once: conns = list((term net) ...)
procedure( dtcWireAll(cv inst conns)
  foreach( c conns dtcConnect(cv inst car(c) cadr(c))))

;; Schematic pin; dir is "input" | "output" | "inputOutput"
procedure( dtcPin(cv name dir xy)
  let( (master)
    master = dbOpenCellViewByType("basic"
               cond( (dir == "input" "ipin") (dir == "output" "opin") (t "iopin"))
               "symbol")
    schCreatePin(cv master name dir nil xy "R0")))

;; MOSFET with W/L set consistently (single finger)
procedure( dtcMos(cv type name xy w l d g s b)
  let( (inst)
    inst = dtcInst(cv "gpdk090" type name xy "R0"
             list(list("w" w) list("fw" w) list("l" l) list("fingers" "1") list("m" "1")))
    ;; junction area/perimeter scaled with width (PDK default: 69.6f / 1.16u at w=120n,
    ;; i.e. 0.58um diffusion length); perimeter grows by the extra width
    let( (wn)
      wn = cdfParseFloatString(w)
      foreach( pn list("as" "ad") dbReplaceProp(inst pn "string" sprintf(nil "%g" wn*0.58e-6)))
      foreach( pn list("ps" "pd") dbReplaceProp(inst pn "string" sprintf(nil "%g" 1.16e-6 + wn - 120e-9))))
    dtcWireAll(cv inst list(list("D" d) list("G" g) list("S" s) list("B" b)))
    inst))

;; Check, save, and generate a default symbol from the schematic pins
procedure( dtcFinish(cv makeSymbol)
  let( (res lib cell)
    res = schCheck(cv)
    printf("DTC: schCheck %s/%s errors=%L warnings=%L\n"
           cv~>libName cv~>cellName car(res) cadr(res))
    dbSave(cv)
    lib = cv~>libName  cell = cv~>cellName
    dbClose(cv)
    when( makeSymbol
      schPinListToSymbol(lib cell "symbol" schSchemToPinList(lib cell "schematic"))
      printf("DTC: symbol created for %s/%s\n" lib cell))
    res))
