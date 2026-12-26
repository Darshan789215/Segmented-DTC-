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

