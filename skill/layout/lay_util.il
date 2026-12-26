;; lay_util.il -- helpers for script-generated layouts in gpdk090
procedure( layRect(cv layer x1 y1 x2 y2) dbCreateRect(cv list(layer "drawing") list(x1:y1 x2:y2)))
;; MOS pcell: gate poly occupies x..x+L, active y..y+W (origin = lower-left of the channel)
procedure( layMos(cv type name x y w l)
  dbCreateParamInst(cv dbOpenCellViewByType("gpdk090" type "layout") name x:y "R0" 1
    list(list("fw" "float" w) list("l" "float" l) list("fingers" "float" 1.0))))
procedure( layVia(cv name x y)
  dbCreateVia(cv techFindViaDefByName(techGetTechFile(cv) name) x:y "R0"))
;; pin: Metal1 pin shape + label, used by Assura for net names
procedure( layPin(cv name dir x1 y1 x2 y2)
  let( (net fig)
    net = dbMakeNet(cv name)
    dbCreateTerm(net name dir)
    fig = dbCreateRect(cv list("Metal1" "pin") list(x1:y1 x2:y2))
    dbCreatePin(net fig name)
    dbCreateLabel(cv list("Metal1" "label") list((x1+x2)/2.0 (y1+y2)/2.0) name "centerCenter" "R0" "stick" 0.06)
    dbCreateLabel(cv list("Metal1" "pin") list((x1+x2)/2.0 (y1+y2)/2.0) name "centerCenter" "R0" "stick" 0.06)))
