cd /home/claude/lab/a7
while pgrep -f "out/Bi120.json" > /dev/null; do sleep 20; done
export XMV='[["sw","MNI>FRU",0.25],["sw","MNI>PLA",0.25],["cria","sh",1],["cria","sh",-1]]'
export PISO='{"e20": 0}'
LOGMV=/home/claude/lab/a7/out/A7ap.mv MODO=x python3 corre.py /home/claude/lab/a7/out/A7x.json '{"p_canap":7,"orden":[7]}' 100000 /home/claude/lab/a7/out/A7ap.json aporte 0 full 4 > A7ap.log 2>&1
touch cola7.fin
