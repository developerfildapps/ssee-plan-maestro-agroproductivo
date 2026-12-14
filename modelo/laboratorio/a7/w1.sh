cd /home/claude/lab/a7
export XMV='[["sw","MNI>FRU",0.25],["sw","MNI>PLA",0.25],["gul","sh",1],["gub","sh",1],["gur","sh",1],["cria","sh",1],["cria","sh",-1],["queso","sc",0.9],["cac","sc",0.5],["cac","sh",1],["hue","sc",0.5],["fru","sh",1]]'
LOGMV=/home/claude/lab/a7/out/A27w0.mv MODO=x python3 corre.py /home/claude/lab/a7/out/A5x.json '{"p_canap":7,"agua_f":0.8,"desde":0}' 100000 /home/claude/lab/a7/out/A27w0.json e20 0 full 5 > A27w0.log 2>&1
LOGMV=/home/claude/lab/a7/out/B27w0.mv MODO=x python3 corre.py /home/claude/lab/a7/out/B5x.json '{"p_canap":7,"agua_f":0.8,"desde":0}' 200000 /home/claude/lab/a7/out/B27w0.json e20 0 full 5 > B27w0.log 2>&1
export XMV='[["sw","MNI>FRU",0.25],["sw","MNI>PLA",0.25],["gul","sh",1],["gub","sh",1],["gur","sh",1],["cria","sh",1],["cria","sh",-1],["queso","sc",0.9]]'
LOGMV=/home/claude/lab/a7/out/B5m.mv MODO=x python3 corre.py /home/claude/lab/a7/out/B5x.json '{"p_canap":5}' 180000 /home/claude/lab/a7/out/B5m.json e20 0 full 10 > B5m.log 2>&1
LOGMV=/home/claude/lab/a7/out/Cnc2.mv MODO=x python3 corre.py /home/claude/lab/a7/out/C28nc.json '{"p_canap":7}' 300000 /home/claude/lab/a7/out/Cnc2.json e20 0 full 4 > Cnc2.log 2>&1
touch w1.fin
