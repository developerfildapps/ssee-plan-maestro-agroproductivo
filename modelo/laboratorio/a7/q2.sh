cd /home/claude/lab/a7
export XMV='[["pl","sh",-1],["L1","JIP",-1],["cria","sh",-1],["sw","MNI>FRU",0.25],["sw","MNI>PLA",0.25]]'
LOGMV=/home/claude/lab/a7/out/C7b.mv MODO=x python3 corre.py /home/claude/lab/a7/out/B7x.json '{"p_canap":7,"orden":[7]}' 300000 /home/claude/lab/a7/out/C7b.json e20 0 full 8 > C7b.log 2>&1
export XMV='[["sw","MNI>FRU",0.25],["sw","MNI>PLA",0.25],["gul","sh",1],["gub","sh",1],["gur","sh",1],["cria","sh",1],["cria","sh",-1],["queso","sc",0.9]]'
LOGMV=/home/claude/lab/a7/out/C28w.mv MODO=x python3 corre.py /home/claude/lab/a7/out/C28p1.json '{"p_canap":7,"agua_f":0.8,"desde":1}' 300000 /home/claude/lab/a7/out/C28w.json e20 0 full 4 > C28w.log 2>&1
LOGMV=/home/claude/lab/a7/out/C27sw.mv MODO=x python3 corre.py /home/claude/lab/a7/out/C27s1.json '{"p_canap":7,"agua_f":0.8,"desde":1,"cap":[0,3]}' 300000 /home/claude/lab/a7/out/C27sw.json e20 0 full 4 > C27sw.log 2>&1
touch q2.fin
