cd /home/claude/lab/a7
while pgrep -f "out/A7x.json" > /dev/null; do sleep 20; done
export XMV='[["sw","MNI>FRU",0.25],["sw","MNI>PLA",0.25],["gul","sh",1],["gub","sh",1],["gur","sh",1],["cria","sh",1],["cria","sh",-1],["queso","sc",0.9]]'
LOGMV=/home/claude/lab/a7/out/B7x.mv MODO=x python3 corre.py /home/claude/lab/a6/i_BP7.json '{"p_canap":7,"orden":[7]}' 200000 /home/claude/lab/a7/out/B7x.json e20 0 full 8 > B7x.log 2>&1
LOGMV=/home/claude/lab/a7/out/C27s1.mv MODO=x python3 corre.py /home/claude/lab/a6/C27.json '{"p_canap":7,"cap":[0,3]}' 300000 /home/claude/lab/a7/out/C27s1.json e20 0 full 3 > C27s1.log 2>&1
LOGMV=/home/claude/lab/a7/out/A25s1.mv MODO=x python3 corre.py /home/claude/lab/a6/A25.json '{"p_canap":7,"cap":[0,3]}' 100000 /home/claude/lab/a7/out/A25s1.json e20 0 full 4 > A25s1.log 2>&1
LOGMV=/home/claude/lab/a7/out/Ai120.mv MODO=x python3 corre.py /home/claude/lab/a6/A25.json '{"p_canap":7,"st":{"f_inv_p":1.2}}' 100000 /home/claude/lab/a7/out/Ai120.json e20 0 full 6 > Ai120.log 2>&1
LOGMV=/home/claude/lab/a7/out/Bi120.mv MODO=x python3 corre.py /home/claude/lab/a6/B26.json '{"p_canap":7,"st":{"f_inv_p":1.2}}' 200000 /home/claude/lab/a7/out/Bi120.json e20 0 full 6 > Bi120.log 2>&1
touch cola1.fin
