cd /home/claude/lab/a7
export XMV='[["sw","MNI>FRU",0.25],["sw","MNI>PLA",0.25],["gul","sh",1],["gub","sh",1],["gur","sh",1],["cria","sh",1],["cria","sh",-1],["queso","sc",0.9],["L1","JIP",-1]]'
LOGMV=/home/claude/lab/a7/out/C28x.mv MODO=x python3 corre.py /home/claude/lab/a7/out/C28a.json '{"p_canap":7}' 300000 /home/claude/lab/a7/out/C28x.json e20 0 full 6 > C28x.log 2>&1
LOGMV=/home/claude/lab/a7/out/B28x.mv MODO=x python3 corre.py /home/claude/lab/a7/out/B28s4.json '{"p_canap":7}' 200000 /home/claude/lab/a7/out/B28x.json e20 0 full 16 > B28x.log 2>&1
touch cola3.fin
