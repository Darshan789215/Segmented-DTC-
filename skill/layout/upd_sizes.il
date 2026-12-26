;; upd_sizes.il -- set the load-capacitor (MCAP) and varactor (FUNIT) sizes in the schematics
;; from env WCC LCC WF LF (strings like "245n"), keeping the drawn wiring
procedure( setMos(cell names w l)
  let( (cv)
    cv = dbOpenCellViewByType("DTC_lib" cell "schematic" "schematic" "a")
    foreach( i cv~>instances
      when( member(i~>name names)
        dbReplaceProp(i "w" "string" w)
        dbReplaceProp(i "fw" "string" w)
        dbReplaceProp(i "l" "string" l)))
    printf("UPD %s %L\n" cell schCheck(cv))
    dbSave(cv) dbClose(cv)))
setMos("MCAP" list("MP0" "MN0") getShellEnvVar("WCC") getShellEnvVar("LCC"))
setMos("FUNIT" list("MV") getShellEnvVar("WF") getShellEnvVar("LF"))
exit()
