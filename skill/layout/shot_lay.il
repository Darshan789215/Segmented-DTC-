;; shot_lay.il -- PNG of each layout in LAY_SHOTS (cell:width:height list) into LAY_OUT
;; open -> (timer) zoom to the cell -> (timer) save, so every step runs after the window is drawn
loOut = getShellEnvVar("LAY_OUT")
loList = parseString(getShellEnvVar("LAY_SHOTS") " ")
loWin = nil
procedure( loNext()
  if( loList then
    let( (p) p = parseString(car(loList) ":")
      loWin = geOpen(?lib "DTC_lib" ?cell car(p) ?view "layout" ?mode "r")
      hiResizeWindow(loWin list(0:0 evalstring(cadr(p)):evalstring(caddr(p))))
      hiRegTimer("loZoom()" 20))
  else
    printf("SHOT_DONE\n")
    exit()))
procedure( loZoom()
  let( (bb m)
    loWin~>stopLevel = 32
    bb = geGetEditCellView(loWin)~>bBox  m = 0.3
    let( (p) p = parseString(car(loList) ":")
      when( length(p) >= 5  bb = list(evalstring(nth(3 p)):yCoord(car(bb)) evalstring(nth(4 p)):yCoord(cadr(bb)))))
    hiZoomIn(loWin list(xCoord(car(bb)) - m:yCoord(car(bb)) - m xCoord(cadr(bb)) + m:yCoord(cadr(bb)) + m))
    hiRedraw(loWin)
    hiRegTimer("loSave()" 30)))
procedure( loSave()
  let( (c) c = car(parseString(car(loList) ":"))
    printf("SHOT %s %L\n" c errset(hiWindowSaveImage(?target loWin ?path sprintf(nil "%s/%s.png" loOut nth(if(length(parseString(car(loList) ":")) >= 6 5 0) parseString(car(loList) ":"))) ?format "png" ?toplevel nil)))
    hiCloseWindow(loWin)
    loList = cdr(loList)
    hiRegTimer("loNext()" 5)))
hiRegTimer("loNext()" 20)
