;; lay_gen.il -- generator for one-row standard-cell style layouts in gpdk090 (units: um)
;; Row: VSS rail (Metal1) y -0.80..-0.56, NMOS active from y=0, PMOS active from y=1.2,
;;      VDD rail (Metal1) y 2.24..2.48, Nwell y 1.02..2.66.  Columns are placed left to right.
;; Each column draws its devices + local Metal1 and returns its pin access points:
;;      list(net x ylo yhi)  = a Metal1 (or existing Metal2) shape at x spanning ylo..yhi
;; Nets used by more than one access point are routed: Metal2 vertical from the access point to
;; a Metal3 horizontal track, one track per net (tracks shared only where x ranges do not overlap).
load("/home/buet/cds_work/claude/lay_util.il")
;; everything on the 5 nm manufacturing grid
procedure( lg5(v) round(v / 0.005) * 0.005)
procedure( layRect(cv layer x1 y1 x2 y2)
  dbCreateRect(cv list(layer "drawing") list(lg5(x1):lg5(y1) lg5(x2):lg5(y2))))
procedure( layVia(cv name x y)
  dbCreateVia(cv techFindViaDefByName(techGetTechFile(cv) name) lg5(x):lg5(y) "R0"))
;; rectangle at least lmin long in its long direction (minimum metal area), centred on the request
procedure( lgMin(cv layer x1 y1 x2 y2 lmin)
  let( (cx cy)
    cx = (x1 + x2) / 2.0  cy = (y1 + y2) / 2.0
    if( abs(x2 - x1) >= abs(y2 - y1)
      when( abs(x2 - x1) < lmin  x1 = cx - lmin/2  x2 = cx + lmin/2)
      when( abs(y2 - y1) < lmin  y1 = cy - lmin/2  y2 = cy + lmin/2))
    layRect(cv layer min(x1 x2) min(y1 y2) max(x1 x2) max(y1 y2))))

;; pcell geometry measured from gpdk090 nmos1v/pmos1v (1 finger, origin = lower-left of channel):
;;   gate poly x 0..L, active y 0..W, poly end caps W+0.18 / -0.18
;;   W >= 0.2: S Metal1 x -0.22..-0.10, D Metal1 x L+0.10..L+0.22, y 0..W
;;   W <  0.2: contacts need a wider end: S x -0.28..-0.16, D x L+0.16..L+0.28, y W/2-0.12..W/2+0.12
procedure( lgNar(w) w < 0.2)
procedure( lgSl(x0 w) if( lgNar(w) x0 - 0.28 x0 - 0.22))
procedure( lgDl(x0 L w) if( lgNar(w) x0 + L + 0.16 x0 + L + 0.10))
procedure( lgYlo(w) if( lgNar(w) w/2 - 0.12 0.0))
procedure( lgYhi(w) if( lgNar(w) w/2 + 0.12 w))
procedure( lgM1(cv x1 y1 x2 y2) layRect(cv "Metal1" min(x1 x2) min(y1 y2) max(x1 x2) max(y1 y2)))
procedure( lgM2(cv x1 y1 x2 y2) layRect(cv "Metal2" min(x1 x2) min(y1 y2) max(x1 x2) max(y1 y2)))
procedure( lgPo(cv x1 y1 x2 y2) layRect(cv "Poly" min(x1 x2) min(y1 y2) max(x1 x2) max(y1 y2)))
procedure( lgMos(cv type name x y w l) layMos(cv type name x y w*1e-6 l*1e-6))
procedure( lgMax(a b) if(a > b a b))

;; gate pad on the left of a column: poly stub (centre yc) from the gate to the contact at x0-xc,
;; Metal1 pad x0-xl..x0-0.14, height hh
procedure( lgGatePad(cv x0 L yc xc xl hh)
  lgPo(cv x0 - xc yc - 0.06 x0 + L yc + 0.06)
  layVia(cv "M1_PO" x0 - xc yc)
  lgM1(cv x0 - xl yc - hh/2 x0 - 0.14 yc + hh/2))

;; drains of NMOS (wn ln) and PMOS (wp lp) joined by a vertical Metal1 strap; returns strap x
procedure( lgDrains(cv x0 wn ln wp lp)
  let( (dn dp xo)
    dn = lgDl(x0 ln wn)  dp = lgDl(x0 lp wp)  xo = lgMax(dn dp)
    lgM1(cv xo lgYlo(wn) xo + 0.12 1.2 + wp)
    when( dp < xo  lgM1(cv dp 1.2 + wp/2 - 0.06 xo + 0.12 1.2 + wp/2 + 0.06))
    when( dn < xo  lgM1(cv dn wn/2 - 0.06 xo + 0.12 wn/2 + 0.06))
    xo))

;; ---- inverter column: shared gate, NMOS (wn, ln) + PMOS (wp, lp) ----
procedure( lgColInv(cv x0 nm nIn nOut wn ln wp lp)
  let( (xo)
    lgMos(cv "nmos1v" sprintf(nil "%sN" nm) x0 0.0 wn ln)
    lgMos(cv "pmos1v" sprintf(nil "%sP" nm) x0 1.2 wp lp)
    lgPo(cv x0 wn + 0.10 x0 + min(ln lp) 1.10)
    lgGatePad(cv x0 min(ln lp) 0.72 0.50 0.62 0.34)
    xo = lgDrains(cv x0 wn ln wp lp)
    lgM1(cv lgSl(x0 wn) -0.56 lgSl(x0 wn) + 0.12 lgYhi(wn))
    lgM1(cv lgSl(x0 wp) 1.2 lgSl(x0 wp) + 0.12 2.24)
    list( list(list(nIn x0 - 0.26 0.62 0.82) list(nOut xo + 0.06 0.50 1.1 + wp))
          x0 - 0.70 xo + 0.30)))

;; ---- transmission gate column: NMOS gate C, PMOS gate CB, sources A, drains B ----
procedure( lgColTg(cv x0 nm nA nB nC nCB wn ln wp lp)
  let( (xo xs)
    lgMos(cv "nmos1v" sprintf(nil "%sN" nm) x0 0.0 wn ln)
    lgMos(cv "pmos1v" sprintf(nil "%sP" nm) x0 1.2 wp lp)
    lgPo(cv x0 wn + 0.10 x0 + ln 0.57)
    lgPo(cv x0 0.86 x0 + lp 1.10)
    lgGatePad(cv x0 ln 0.51 0.30 0.84 0.20)
    lgGatePad(cv x0 lp 0.92 0.30 1.26 0.20)
    xo = lgDrains(cv x0 wn ln wp lp)
    xs = lgSl(x0 wn) + 0.06
    lgM1(cv xs - 0.13 -0.10 xs + 0.13 wn)
    lgM1(cv xs - 0.13 1.2 xs + 0.13 1.2 + wp + 0.10)
    layVia(cv "M2_M1" xs wn/2)
    layVia(cv "M2_M1" xs 1.2 + wp/2)
    lgM2(cv xs - 0.10 wn/2 - 0.13 xs + 0.10 1.2 + wp/2 + 0.13)
    list( list(list(nC x0 - 0.70 0.51 0.51) list(nCB x0 - 1.12 0.92 0.92)
               list(nB xo + 0.06 0.50 1.1 + wp) list(nA xs wn/2 1.2 + wp/2 'm2))
          x0 - 1.40 xo + 0.30)))

;; ---- MOS capacitor column: NMOS S/D/B = VSS, PMOS S/D/B = VDD, shared gate = A ----
procedure( lgColCap(cv x0 nm nA w l)
  lgMos(cv "nmos1v" sprintf(nil "%sN" nm) x0 0.0 w l)
  lgMos(cv "pmos1v" sprintf(nil "%sP" nm) x0 1.2 w l)
  lgPo(cv x0 w + 0.10 x0 + l 1.10)
  lgGatePad(cv x0 l 0.72 0.50 0.62 0.34)
  lgM1(cv lgSl(x0 w) -0.56 lgSl(x0 w) + 0.12 lgYhi(w))
  lgM1(cv lgDl(x0 l w) -0.56 lgDl(x0 l w) + 0.12 lgYhi(w))
  lgM1(cv lgSl(x0 w) 1.2 lgSl(x0 w) + 0.12 2.24)
  lgM1(cv lgDl(x0 l w) 1.2 lgDl(x0 l w) + 0.12 2.24)
  list( list(list(nA x0 - 0.26 0.62 0.82)) x0 - 0.70 lgDl(x0 l w) + 0.30))

;; ---- NMOS varactor column: gate = G, source and drain = SD, bulk = VSS ----
procedure( lgColVar(cv x0 nm nG nSD w l)
  let( (xs xd)
    lgMos(cv "nmos1v" sprintf(nil "%sN" nm) x0 0.0 w l)
    lgPo(cv x0 w + 0.10 x0 + l 0.78)
    lgGatePad(cv x0 l 0.72 0.50 0.62 0.34)
    xs = lgSl(x0 w)  xd = lgDl(x0 l w)
    ;; S and D joined under the device
    lgM1(cv xs -0.36 xd + 0.12 -0.24)
    lgM1(cv xs -0.36 xs + 0.12 lgYlo(w) + 0.02)
    lgM1(cv xd -0.36 xd + 0.12 lgYlo(w) + 0.02)
    list( list(list(nG x0 - 0.26 0.62 0.82) list(nSD xd + 0.06 -0.30 lgYhi(w) - 0.06))
          x0 - 0.70 xd + 0.30)))

;; ---- rails, taps and well over x1..x2 ----
procedure( lgRails(cv x1 x2 taps)
  lgM1(cv x1 -0.80 x2 -0.56)
  lgM1(cv x1 2.24 x2 2.48)
  layRect(cv "Nwell" x1 - 0.10 1.02 x2 + 0.10 2.66)
  foreach( x taps  layVia(cv "M1_PSUB" x -0.68)  layVia(cv "M1_NWELL" x 2.36)))

;; ---- NAND2 column: series NMOS (gate B at VSS side, gate A at Y side), parallel PMOS, W 0.48 ----
;; left sub-column L = gate B at x0, right sub-column R = gate A at x0+1.20
procedure( lgColNand2(cv x0 nm nA nB nY)
  let( (xl xr)
    xl = x0  xr = x0 + 1.20
    lgMos(cv "nmos1v" sprintf(nil "%sNB" nm) xl 0.0 0.48 0.10)
    lgMos(cv "nmos1v" sprintf(nil "%sNA" nm) xr 0.0 0.48 0.10)
    lgMos(cv "pmos1v" sprintf(nil "%sPB" nm) xl 1.2 0.48 0.10)
    lgMos(cv "pmos1v" sprintf(nil "%sPA" nm) xr 1.2 0.48 0.10)
    foreach( xg list(xl xr)
      lgPo(cv xg 0.56 xg + 0.10 1.10)
      lgPo(cv xg - 0.50 0.64 xg + 0.10 0.76)
      layVia(cv "M1_PO" xg - 0.50 0.70)
      lgM1(cv xg - 0.70 0.57 xg - 0.34 0.83))
    lgM1(cv xl - 0.22 -0.56 xl - 0.10 0.48)                ; VSS
    lgM1(cv xl + 0.20 0.18 xr - 0.10 0.30)                 ; n1 between the NMOS
    lgM1(cv xr + 0.20 0.0 xr + 0.32 1.08)                  ; Y from NMOS A drain
    lgM1(cv xr - 0.22 0.96 xr + 0.32 1.08)
    lgM1(cv xr - 0.22 0.96 xr - 0.10 1.68)                 ; up to PMOS A left = Y
    lgM1(cv xl + 0.20 1.38 xr - 0.10 1.50)                 ; PMOS B right = Y
    lgM1(cv xl - 0.22 1.2 xl - 0.10 2.24)                  ; VDD
    lgM1(cv xr + 0.20 1.2 xr + 0.32 2.24)                  ; VDD
    list( list(list(nB xl - 0.50 0.70 0.70) list(nA xr - 0.50 0.70 0.70) list(nY xr + 0.26 0.15 0.70))
          x0 - 0.75 xr + 0.50)))

;; ---- NOR2 column: parallel NMOS W 0.24, series PMOS W 0.96 (gate A at VDD side, gate B at Y side)
;; PMOS start at y 1.06 so the 0.96 um devices fit under the rail; well extended down to 0.88
procedure( lgColNor2(cv x0 nm nA nB nY)
  let( (xl xr)
    xl = x0  xr = x0 + 1.20
    lgMos(cv "nmos1v" sprintf(nil "%sNA" nm) xl 0.0 0.24 0.10)
    lgMos(cv "nmos1v" sprintf(nil "%sNB" nm) xr 0.0 0.24 0.10)
    lgMos(cv "pmos1v" sprintf(nil "%sPA" nm) xl 1.06 0.96 0.10)
    lgMos(cv "pmos1v" sprintf(nil "%sPB" nm) xr 1.06 0.96 0.10)
    layRect(cv "Nwell" x0 - 1.25 0.88 xr + 0.60 1.10)
    ;; own well and substrate taps on the left, clear of the tall PMOS
    layVia(cv "M1_PSUB" x0 - 0.95 -0.68)
    layVia(cv "M1_NWELL" x0 - 0.95 2.36)
    foreach( xg list(xl xr)
      lgPo(cv xg 0.34 xg + 0.10 0.96)
      lgPo(cv xg - 0.50 0.64 xg + 0.10 0.76)
      layVia(cv "M1_PO" xg - 0.50 0.70)
      lgM1(cv xg - 0.70 0.57 xg - 0.34 0.83))
    lgM1(cv xl - 0.22 -0.56 xl - 0.10 0.24)                ; VSS (NMOS A left)
    lgM1(cv xr + 0.20 -0.56 xr + 0.32 0.24)                ; VSS (NMOS B right)
    lgM1(cv xl + 0.20 0.06 xr - 0.10 0.18)                 ; Y between the NMOS
    lgM1(cv xr - 0.22 0.06 xr - 0.10 0.48)                 ; NMOS B left = Y, up
    lgM1(cv xr - 0.22 0.36 xr + 0.32 0.48)
    lgM1(cv xr + 0.20 0.36 xr + 0.32 2.02)                 ; to PMOS B right = Y
    lgM1(cv xl + 0.20 1.48 xr - 0.10 1.60)                 ; p1 between the PMOS
    lgM1(cv xl - 0.22 1.06 xl - 0.10 2.24)                 ; VDD
    list( list(list(nA xl - 0.50 0.70 0.70) list(nB xr - 0.50 0.70 0.70) list(nY xr + 0.26 0.60 1.90))
          x0 - 1.25 xr + 0.50)))

;; ---- an existing layout placed as a column; pins = list of (net terminal) ----
lgBlocked = nil
procedure( lgColInst(cv x0 cell iname pinmap)
  let( (m bb dx acc term pb)
    m = dbOpenCellViewByType("DTC_lib" cell "layout")
    bb = m~>bBox  dx = x0 - xCoord(car(bb))
    dbCreateInst(cv m iname dx:0 "R0")
    acc = nil
    foreach( pm pinmap
      term = car(setof(z m~>terminals z~>name == cadr(pm)))
      pb = car(term~>pins)~>fig~>bBox
      acc = cons(list(car(pm) dx + (xCoord(car(pb)) + xCoord(cadr(pb)))/2.0
                      (yCoord(car(pb)) + yCoord(cadr(pb)))/2.0 (yCoord(car(pb)) + yCoord(cadr(pb)))/2.0) acc))
    lgBlocked = cons(list(x0 dx + xCoord(cadr(bb)) 3.46) lgBlocked)
    list(acc x0 dx + xCoord(cadr(bb)))))

;; ---- router ----
procedure( lgSeq(n) let( (l) for( i 1 n l = cons(i l)) reverse(l)))
lgTracks = append(list(0.10 0.52 0.94 1.36 1.78 2.20 -0.32 2.62 -0.74 3.04)
           foreach(mapcar k lgSeq(160)
             if( oddp(k) 3.04 + 0.42*(k+1)/2 -0.74 - 0.42*k/2)))
procedure( lgRoute(cv acc)
  let( (nets tab used ok tr x1 x2 res)
    tab = makeTable("acc" nil)
    foreach( a acc  tab[car(a)] = cons(a tab[car(a)]))
    used = nil  res = nil
    foreach( n sort(tab->? 'alphalessp)
      when( length(tab[n]) >= 2
        x1 = apply('min mapcar(lambda((a) cadr(a)) tab[n])) - 0.30
        x2 = apply('max mapcar(lambda((a) cadr(a)) tab[n])) + 0.30
        tr = nil
        foreach( y lgTracks
          unless( tr
            ok = t
            ;; nets running over a placed block may only use the channel above it
            foreach( bk lgBlocked when( x1 < cadr(bk) && x2 > car(bk) && y < caddr(bk) ok = nil))
            foreach( u used when( ok && abs(car(u) - y) < 0.01 && x1 < caddr(u) + 0.15 && x2 > cadr(u) - 0.15 ok = nil))
            when( ok tr = y)))
        unless( tr  printf("LAY NO_TRACK for net %s
" n)  tr = 99.0)
        used = cons(list(tr x1 x2) used)
        lgMin(cv "Metal3" x1 + 0.23 tr - 0.07 x2 - 0.23 tr + 0.07 0.60)
        foreach( a tab[n]
          let( (x ya)
            x = cadr(a)
            ya = if( tr < caddr(a) caddr(a) if( tr > cadddr(a) cadddr(a) tr))
            ;; two via pads 0.26..0.40 apart on a 0.20 wire leave a notch: move the via deeper
            ;; into the pin's range if it fits, otherwise fill the gap with full-width metal
            when( abs(ya - tr) > 0.26 && abs(ya - tr) < 0.40
              let( (yn) yn = if( tr > ya tr - 0.40 tr + 0.40)
                if( yn >= caddr(a) - 0.001 && yn <= cadddr(a) + 0.001 then ya = yn
                  else layRect(cv "Metal2" x - 0.13 min(ya tr) x + 0.13 max(ya tr)))))
            ;; a Metal2 strip access (TG sources) has fixed vias at both ends: fill any notch
            when( nth(4 a) == 'm2
              foreach( ye list(caddr(a) cadddr(a))
                when( abs(ye - tr) > 0.26 && abs(ye - tr) < 0.40
                  layRect(cv "Metal2" x - 0.13 min(ye tr) x + 0.13 max(ye tr)))))
            unless( nth(4 a) == 'm2  layVia(cv "M2_M1" x ya))
            lgMin(cv "Metal2" x - 0.10 min(ya tr) - 0.13 x + 0.10 max(ya tr) + 0.13 0.60)
            layVia(cv "M3_M2" x tr)))
        res = cons(list(n tr) res)))
    res))

;; ---- build a cell: cols = list of (type name args...), pins = list of (net dir) ----
procedure( lgBuild(cell cols pins)
  let( (cv x acc r xl xr taps pinTab res)
    cv = dbOpenCellViewByType("DTC_lib" cell "layout" "maskLayout" "w")
    x = 0.0  acc = nil  taps = nil  xl = nil  lgBlocked = nil
    foreach( c cols
      x = x + cond( (car(c) == "tg" 1.40) (car(c) == "nand2" 0.75) (car(c) == "nor2" 1.25) (car(c) == "inst" 0.0) (t 0.70))
      r = cond(
            ( car(c) == "inv" apply('lgColInv cons(cv cons(x cdr(c)))))
            ( car(c) == "tg"  apply('lgColTg  cons(cv cons(x cdr(c)))))
            ( car(c) == "cap" apply('lgColCap cons(cv cons(x cdr(c)))))
            ( car(c) == "var" apply('lgColVar cons(cv cons(x cdr(c)))))
            ( car(c) == "nand2" apply('lgColNand2 cons(cv cons(x cdr(c)))))
            ( car(c) == "nor2" apply('lgColNor2 cons(cv cons(x cdr(c)))))
            ( car(c) == "inst" apply('lgColInst cons(cv cons(x cdr(c))))))
      acc = append(acc car(r))
      unless( xl xl = cadr(r))
      unless( member(car(c) list("inst" "nor2")) taps = cons(x + 0.05 taps))
      x = caddr(r) + 0.10)
    xr = x
    lgRails(cv xl - 0.20 xr + 0.20 taps)
    res = lgRoute(cv acc)
    ;; pins: on the first access point of each pin net (Metal1 rectangle + labels)
    foreach( p pins
      let( (a)
        a = car(setof(z acc car(z) == car(p) && nth(4 z) != 'm2)) || car(setof(z acc car(z) == car(p)))
        if( a then
          layPin(cv car(p) cadr(p) cadr(a) - 0.06 caddr(a) - 0.06 cadr(a) + 0.06 caddr(a) + 0.06)
        else
          when( member(car(p) list("VDD" "VSS"))
            layPin(cv car(p) cadr(p) xl if(car(p) == "VDD" 2.24 -0.80) xr if(car(p) == "VDD" 2.48 -0.56))))))
    printf("LAY %s bbox=%L tracks=%L\n" cell cv~>bBox res)
    dbSave(cv) dbClose(cv)
    t))
