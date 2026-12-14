cd /home/claude/lab/a7
export XMV='[["sw","MNI>FRU",0.25],["sw","MNI>PLA",0.25],["gul","sh",1],["gub","sh",1],["gur","sh",1],["cria","sh",1],["cria","sh",-1],["queso","sc",0.9]]'
LOGMV=/home/claude/lab/a7/out/C7a.mv MODO=x python3 corre.py /home/claude/lab/a7/out/C28p6.json '{"p_canap":7,"orden":[7]}' 300000 /home/claude/lab/a7/out/C7a.json e20 0 full 8 > C7a.log 2>&1
LOGMV=/home/claude/lab/a7/out/A27w.mv MODO=x python3 corre.py /home/claude/lab/a7/out/A5x.json '{"p_canap":7,"agua_f":0.8,"desde":1}' 100000 /home/claude/lab/a7/out/A27w.json e20 0 full 4 > A27w.log 2>&1
LOGMV=/home/claude/lab/a7/out/B27w.mv MODO=x python3 corre.py /home/claude/lab/a7/out/B5x.json '{"p_canap":7,"agua_f":0.8,"desde":1}' 200000 /home/claude/lab/a7/out/B27w.json e20 0 full 4 > B27w.log 2>&1
LOGMV=/home/claude/lab/a7/out/B5m.mv MODO=x python3 corre.py /home/claude/lab/a7/out/B5x.json '{"p_canap":5}' 180000 /home/claude/lab/a7/out/B5m.json e20 0 full 10 > B5m.log 2>&1
touch q1.fin
