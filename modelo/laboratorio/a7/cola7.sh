cd /home/claude/lab/a7
while [ ! -f cola1.fin ]; do sleep 30; done
export XMV='[["sw","MNI>FRU",0.25],["sw","MNI>PLA",0.25],["gul","sh",1],["gub","sh",1],["gur","sh",1],["cria","sh",1],["cria","sh",-1],["queso","sc",0.9]]'
export PISO='{"e20": 0}'
LOGMV=/home/claude/lab/a7/out/A7ap.mv MODO=x python3 corre.py /home/claude/lab/a7/out/A7x.json '{"p_canap":7,"orden":[7]}' 100000 /home/claude/lab/a7/out/A7ap.json aporte 0 full 8 > A7ap.log 2>&1
LOGMV=/home/claude/lab/a7/out/B7ap.mv MODO=x python3 corre.py /home/claude/lab/a7/out/B7x.json '{"p_canap":7,"orden":[7]}' 200000 /home/claude/lab/a7/out/B7ap.json aporte 0 full 8 > B7ap.log 2>&1
LOGMV=/home/claude/lab/a7/out/C7ap.mv MODO=x python3 corre.py /home/claude/lab/a7/out/B7x.json '{"p_canap":7,"orden":[7]}' 300000 /home/claude/lab/a7/out/C7ap.json aporte 0 full 10 > C7ap.log 2>&1
touch cola7.fin
