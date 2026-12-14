cd /home/claude/lab/a7
while pgrep -f "out/B5x.json" > /dev/null; do sleep 20; done
export XMV='[["sw","MNI>FRU",0.25],["sw","MNI>PLA",0.25],["gul","sh",1],["gub","sh",1],["gur","sh",1],["cria","sh",1],["cria","sh",-1],["queso","sc",0.9]]'
LOGMV=/home/claude/lab/a7/out/A5x.mv MODO=x python3 corre.py /home/claude/lab/a6/i_Ap5.json '{"p_canap":5}' 100000 /home/claude/lab/a7/out/A5x.json e20 0 guad 8 > A5x.log 2>&1
LOGMV=/home/claude/lab/a7/out/Ay80.mv MODO=x python3 corre.py /home/claude/lab/a6/A25.json '{"p_canap":7,"fy":0.8}' 100000 /home/claude/lab/a7/out/Ay80.json e20 0 guad 8 > Ay80.log 2>&1
LOGMV=/home/claude/lab/a7/out/Ay600.mv MODO=x python3 corre.py /home/claude/lab/a6/i_Ay70.json '{"p_canap":7,"fy":0.706}' 100000 /home/claude/lab/a7/out/Ay600.json e20 0 guad 8 > Ay600.log 2>&1
touch cola2.fin
