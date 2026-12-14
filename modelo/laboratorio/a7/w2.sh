cd /home/claude/lab/a7
export XMV='[["sw","MNI>FRU",0.25],["sw","MNI>PLA",0.25],["gul","sh",1],["gub","sh",1],["gur","sh",1],["cria","sh",1],["cria","sh",-1],["queso","sc",0.9],["cac","sc",0.5],["cac","sh",1],["hue","sc",0.5],["fru","sh",1]]'
LOGMV=/home/claude/lab/a7/out/C28w0.mv MODO=x python3 corre.py /home/claude/lab/a7/out/C28p1.json '{"p_canap":7,"agua_f":0.8,"desde":0}' 300000 /home/claude/lab/a7/out/C28w0.json e20 0 full 4 > C28w0.log 2>&1
LOGMV=/home/claude/lab/a7/out/C27sw0.mv MODO=x python3 corre.py /home/claude/lab/a7/out/C27s1.json '{"p_canap":7,"agua_f":0.8,"desde":0,"cap":[0,3]}' 300000 /home/claude/lab/a7/out/C27sw0.json e20 0 full 4 > C27sw0.log 2>&1
export XMV='[["sw","MNI>FRU",0.25],["sw","MNI>PLA",0.25],["gul","sh",1],["gub","sh",1],["cria","sh",1],["hue","sc",0.5]]'
HCAPX=1 LOGMV=/home/claude/lab/a7/out/C7h300.mv MODO=x python3 corre.py /home/claude/lab/a7/out/C7a.json '{"p_canap":7,"orden":[7],"hcap":300}' 300000 /home/claude/lab/a7/out/C7h300.json e20 0 full 6 > C7h300.log 2>&1
export XMV='[["sw","MNI>FRU",0.25],["sw","MNI>PLA",0.25],["gul","sh",1],["gub","sh",1],["gur","sh",1],["cria","sh",1],["cria","sh",-1],["queso","sc",0.9]]'
LOGMV=/home/claude/lab/a7/out/B27s1.mv MODO=x python3 corre.py /home/claude/lab/a7/out/B5x.json '{"p_canap":7,"cap":[0,3]}' 200000 /home/claude/lab/a7/out/B27s1.json e20 0 full 3 > B27s1.log 2>&1
touch w2.fin
