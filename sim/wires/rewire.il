;; rewire.il -- replace the labelled wire stubs in DTC_lib schematics by real wires.
;; 1. Instances and pins are spread out by WR_SCALE (default 2) to make room for wires.
;; 2. For every scalar net, its terminals/pins are joined by a minimum spanning tree.
;;    Each tree edge is drawn as an L or Z shaped wire; a shape is used only if it does not
;;    cross an instance body, does not touch a connection point of another net, and does not
;;    overlap or end on a wire of another net (so no accidental connection can be made).
;;    If no shape is clean, that edge is joined by name with two labelled stubs instead.
;; 3. Every wired net keeps its name through a wire label, so the netlist is unchanged.
;; 4. Bus terminals keep a labelled stub (a bus cannot be wired straight to single bits).
;;    VDD/VSS in gate-level blocks stay as labelled stubs (normal practice for supplies).
;; Cells come from WR_CELLS (space separated).

wrScale = if( getShellEnvVar("WR_SCALE") evalstring(getShellEnvVar("WR_SCALE")) 2.0)
wrEps = 0.001

procedure( wrPt(inst termName)
  let( (term fig bb)
    term = car(setof(x inst~>master~>terminals x~>name == termName))
    fig = term && car(car(term~>pins)~>figs)
    if( fig then
      bb = fig~>bBox
      dbTransformPoint(list((xCoord(car(bb)) + xCoord(cadr(bb)))/2.0
                            (yCoord(car(bb)) + yCoord(cadr(bb)))/2.0) inst~>transform)
    else inst~>xy)))

procedure( wrSnap(v) round(v / 0.0625) * 0.0625)
procedure( wrP(x y) list(wrSnap(x) wrSnap(y)))

procedure( wrStub(cv p c net)
  let( (dx dy q w L)
    L = 0.125
    dx = xCoord(p) - xCoord(c)  dy = yCoord(p) - yCoord(c)
    if( abs(dx) >= abs(dy)
      q = list(xCoord(p) + if(dx >= 0 L -L) yCoord(p))
      q = list(xCoord(p) yCoord(p) + if(dy >= 0 L -L)))
    w = car(schCreateWire(cv "draw" "full" list(p q) 0.0625 0.0625 0.0))
    schCreateWireLabel(cv w q net "lowerLeft" "R0" "stick" 0.0625 nil)
    w))

;; ---- geometry (all segments are horizontal or vertical) ----
procedure( wrOnSeg(p a b)       ; point p on segment a-b (inclusive)
  let( (x y)
    x = xCoord(p)  y = yCoord(p)
    cond(
      ( abs(xCoord(a) - xCoord(b)) < wrEps
        abs(x - xCoord(a)) < wrEps && y >= min(yCoord(a) yCoord(b)) - wrEps && y <= max(yCoord(a) yCoord(b)) + wrEps)
      ( t
        abs(y - yCoord(a)) < wrEps && x >= min(xCoord(a) xCoord(b)) - wrEps && x <= max(xCoord(a) xCoord(b)) + wrEps))))
procedure( wrSegBox(a b bb)     ; segment a-b passes through the inside of box bb
  let( (x1 x2 y1 y2 bx1 by1 bx2 by2 m)
    m = 0.03
    x1 = min(xCoord(a) xCoord(b))  x2 = max(xCoord(a) xCoord(b))
    y1 = min(yCoord(a) yCoord(b))  y2 = max(yCoord(a) yCoord(b))
    bx1 = xCoord(car(bb)) + m  by1 = yCoord(car(bb)) + m
    bx2 = xCoord(cadr(bb)) - m  by2 = yCoord(cadr(bb)) - m
    x2 > bx1 && x1 < bx2 && y2 > by1 && y1 < by2))
procedure( wrSegOverlap(a b c d) ; collinear overlap of two segments, or an end of one on the other
  wrOnSeg(a c d) || wrOnSeg(b c d) || wrOnSeg(c a b) || wrOnSeg(d a b))

;; is the polyline pts clean for net?  wrSegs: list of (net a b); wrPts: list of (net p); wrBoxes
procedure( wrClean(net pts)
  let( (ok a b)
    ok = t
    a = car(pts)
    foreach( b cdr(pts)
      when( ok
        foreach( bb wrBoxes when( ok && wrSegBox(a b bb) ok = nil))
        foreach( np wrPts when( ok && car(np) != net && wrOnSeg(cadr(np) a b) ok = nil))
        foreach( s wrSegs when( ok && car(s) != net && wrSegOverlap(a b cadr(s) caddr(s)) ok = nil)))
      a = b)
    ok))

procedure( wrDist(a b) abs(xCoord(a) - xCoord(b)) + abs(yCoord(a) - yCoord(b)))

;; body of an instance = box spanned by its terminal points (labels are not part of it),
;; at least 0.3 wide and high so two-terminal symbols still have a body
procedure( wrTermBox(inst)
  let( (xs ys p x1 x2 y1 y2 cx cy)
    foreach( tm inst~>master~>terminals
      p = wrPt(inst tm~>name)  xs = cons(xCoord(p) xs)  ys = cons(yCoord(p) ys))
    if( xs then
      x1 = apply('min xs)  x2 = apply('max xs)  y1 = apply('min ys)  y2 = apply('max ys)
    else
      x1 = x2 = xCoord(inst~>xy)  y1 = y2 = yCoord(inst~>xy))
    cx = (x1 + x2) / 2.0  cy = (y1 + y2) / 2.0
    when( x2 - x1 < 0.3  x1 = cx - 0.15  x2 = cx + 0.15)
    when( y2 - y1 < 0.3  y1 = cy - 0.15  y2 = cy + 0.15)
    list(list(x1 y1) list(x2 y2))))
procedure( wrTermSize(inst)
  let( (bb) bb = wrTermBox(inst)
    max(xCoord(cadr(bb)) - xCoord(car(bb)) yCoord(cadr(bb)) - yCoord(car(bb))))))

procedure( wrShapes(a b)
  let( (ax ay bx by mx my res)
    ax = xCoord(a)  ay = yCoord(a)  bx = xCoord(b)  by = yCoord(b)
    mx = wrSnap((ax + bx) / 2.0)  my = wrSnap((ay + by) / 2.0)
    res = nil
    when( abs(ax - bx) < wrEps || abs(ay - by) < wrEps  res = list(list(a b)))
    res = append(res list(list(a list(bx ay) b) list(a list(ax by) b)
                          list(a list(mx ay) list(mx by) b) list(a list(ax my) list(bx my) b)))
    ;; detours: go out 0.25..1.5 above/below/left/right then across
    foreach( d list(0.25 0.5 0.75 1.0 1.5 2.0 3.0)
      foreach( s list(1 -1)
        res = append(res list(
          list(a list(ax max(ay by) + s*d) list(bx max(ay by) + s*d) b)
          list(a list(ax min(ay by) + s*d) list(bx min(ay by) + s*d) b)
          list(a list(max(ax bx) + s*d ay) list(max(ax bx) + s*d by) b)
          list(a list(min(ax bx) + s*d ay) list(min(ax bx) + s*d by) b)))))
    ;; drop zero-length steps
    foreach( mapcar sh res
      let( (o) foreach( p sh unless( o && wrDist(p car(last(o))) < wrEps  o = append(o list(p)))) o))))

;; labelled stub that does not touch anything of another net (tries 4 directions, 3 lengths)
procedure( wrStubSafe(cv p c net)
  let( (dx dy dirs q w best)
    dx = xCoord(p) - xCoord(c)  dy = yCoord(p) - yCoord(c)
    dirs = if( abs(dx) >= abs(dy)
             list(list(if(dx >= 0 1 -1) 0) list(0 1) list(0 -1) list(if(dx >= 0 -1 1) 0))
             list(list(0 if(dy >= 0 1 -1)) list(1 0) list(-1 0) list(0 if(dy >= 0 -1 1))))
    best = nil
    foreach( L list(0.125 0.25 0.375)
      foreach( dv dirs
        unless( best
          q = list(xCoord(p) + L * car(dv) yCoord(p) + L * cadr(dv))
          when( wrClean(net list(p q)) && !exists(np wrPts car(np) != net && wrDist(cadr(np) q) < 0.07)
            best = q))))
    unless( best  best = list(xCoord(p) + 0.125 * car(car(dirs)) yCoord(p) + 0.125 * cadr(car(dirs)))  wrBad++)
    w = car(schCreateWire(cv "draw" "full" list(p best) 0.0625 0.0625 0.0))
    schCreateWireLabel(cv w best net "lowerLeft" "R0" "stick" 0.0625 nil)
    wrSegs = cons(list(net p best) wrSegs)
    w))

procedure( wrDraw(cv net pts)
  let( (w a)
    w = schCreateWire(cv "draw" "full" pts 0.0625 0.0625 0.0)
    a = car(pts)
    foreach( b cdr(pts) wrSegs = cons(list(net a b) wrSegs) a = b)
    w))

procedure( wrCell(cell)
  let( (cv tab bus c n nW nS nF pts inT outT best bd d sh done first chk supplies trans ws)
    cv = dbOpenCellViewByType("DTC_lib" cell "schematic" "schematic" "a")
    unless( cv  printf("WR %s CANNOT_OPEN\n" cell)  return(nil))
    ;; transistor-level cell = no instance of another DTC_lib cell
    trans = !exists(i cv~>instances i~>libName == "DTC_lib")
    supplies = if( trans || strncmp(cell "tb_" 3) == 0 nil list("VDD" "VSS"))
    ;; spacing: scale positions so that neighbouring instances are about 2.5 symbol sizes apart
    let( (sz cs dnn dd sc)
      sz = nil  cs = nil
      foreach( inst cv~>instances
        unless( inst~>purpose == "pin"
          sz = cons(wrTermSize(inst) sz)
          cs = cons(inst~>xy cs)))
      dnn = nil
      foreach( a cs
        dd = 1e30
        foreach( b cs unless( eq(a b) || wrDist(a b) < wrEps  dd = min(dd wrDist(a b))))
        when( dd < 1e29  dnn = cons(dd dnn)))
      sc = if( dnn && sz
             max(0.3 min(4.0 (2.5 * nth(length(sz)/2 sort(sz 'lessp)) + 1.0) / nth(length(dnn)/2 sort(dnn 'lessp)))) wrScale)
      foreach( inst cv~>instances
        inst~>xy = wrP(xCoord(inst~>xy) * sc yCoord(inst~>xy) * sc))
      printf("WR %s scale=%.2f\n" cell sc))
    ;; delete the old wires and labels
    foreach( s cv~>shapes
      when( dbValidP(s) && s~>layerName == "wire" dbDeleteObject(s)))
    foreach( s cv~>shapes
      when( dbValidP(s) && s~>objType == "label" && s~>layerName == "wire" dbDeleteObject(s)))
    ;; collect connection points
    tab = makeTable("nets" nil)  bus = nil
    wrSegs = nil  wrPts = nil  wrBoxes = nil
    foreach( inst cv~>instances
      if( inst~>purpose == "pin" then
        n = inst~>pin~>term~>name
        unless( index(n "<") && index(n ":")  tab[n] = cons(inst~>xy tab[n]))
        wrPts = cons(list(n inst~>xy) wrPts)
      else
        wrBoxes = cons(wrTermBox(inst) wrBoxes)
        c = centerBox(inst~>bBox)
        foreach( it inst~>instTerms
          when( it~>net
            n = it~>net~>name
            if( it~>net~>numBits > 1 || it~>term~>numBits > 1 || member(n supplies)
              then bus = cons(list(wrPt(inst it~>term~>name) c n) bus)
              else tab[n] = cons(wrPt(inst it~>term~>name) tab[n]))
            wrPts = cons(list(n wrPt(inst it~>term~>name)) wrPts)))))
    nW = 0  nS = 0  nF = 0  wrBad = 0
    ;; stubs first, so wires avoid them
    foreach( b bus  wrStubSafe(cv car(b) cadr(b) caddr(b))  nS++)
    ;; nets with fewest points first (short local nets get the best paths)
    foreach( net sort(tab->? lambda((x y) length(tab[x]) < length(tab[y])))
      pts = nil
      foreach( p tab[net] unless( member(p pts) pts = cons(p pts)))
      first = t
      if( length(pts) == 1 then
        wrStubSafe(cv car(pts) list(xCoord(car(pts)) - 1.0 yCoord(car(pts))) net)  nS++
      else
        inT = list(car(pts))  outT = cdr(pts)
        while( outT
          bd = 1e30
          foreach( p inT foreach( q outT
            d = wrDist(p q)
            when( d < bd  bd = d  best = list(p q))))
          done = nil
          foreach( sh wrShapes(car(best) cadr(best))
            when( !done && wrClean(net sh)
              ws = wrDraw(cv net sh)
              when( first && car(ws)
                schCreateWireLabel(cv car(ws) car(sh) net "lowerLeft" "R0" "stick" 0.0625 nil)
                first = nil)
              done = t))
          unless( done
            wrStubSafe(cv car(best) list(xCoord(car(best)) - 1.0 yCoord(car(best))) net)
            wrStubSafe(cv cadr(best) list(xCoord(cadr(best)) - 1.0 yCoord(cadr(best))) net)
            nF++)
          inT = cons(cadr(best) inT)  outT = remove(cadr(best) outT))
        nW++))
    chk = schCheck(cv)
    foreach( m cv~>markers  printf("WR %s MARKER %s %L\n" cell m~>msg m~>bBox))
    dbSave(cv)
    printf("WR %s nets_wired=%d stubs=%d edges_by_name=%d check=%L\n" cell nW nS nF chk)
    dbClose(cv)
    t))

foreach( cell parseString(getShellEnvVar("WR_CELLS") " ")
  unless( errset(wrCell(cell) t) printf("WR %s FAILED\n" cell)))
printf("WR_DONE\n")
exit()
