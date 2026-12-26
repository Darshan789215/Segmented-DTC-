;; shot_sch.il -- save a PNG of each schematic listed in WR_CELLS into $WR_SHOTS.
;; Each capture runs from a timer, so Virtuoso has drawn the window before it is saved.
wrOut = getShellEnvVar("WR_SHOTS")
wrCells = parseString(getShellEnvVar("WR_CELLS") " ")
wrWin = nil
procedure( wrOpenNext()
  if( wrCells then
    wrWin = geOpen(?lib "DTC_lib" ?cell car(wrCells) ?view "schematic" ?mode "r")
    hiResizeWindow(wrWin list(0:0 740:860))
    hiZoomAbsoluteScale(wrWin 0.9)
    hiRegTimer("wrSave()" 25)
  else
    printf("SHOT_DONE\n")
    exit()))
procedure( wrSave()
  printf("SHOT %s %L\n" car(wrCells)
    errset(hiWindowSaveImage(?target wrWin ?path sprintf(nil "%s/%s.png" wrOut car(wrCells)) ?format "png" ?toplevel nil)))
  hiCloseWindow(wrWin)
  wrCells = cdr(wrCells)
  hiRegTimer("wrOpenNext()" 5))
hiRegTimer("wrOpenNext()" 20)
