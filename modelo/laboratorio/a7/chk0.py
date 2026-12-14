import sys; sys.path.insert(0,'/home/claude/lab/a7'); import lab7 as L, time
for f in sys.argv[1:]:
    t=time.time(); spec,pl=L.setup('/home/claude/lab/a6/'+f+'.json',{'p_canap':7}); p,o=L.ev(pl); print(f, round(time.time()-t,1), o, flush=True)
