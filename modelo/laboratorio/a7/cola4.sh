cd /home/claude/lab/a7
while [ ! -f cola1.fin ] && [ ! -f cola3.fin ]; do sleep 30; done
export XMV='[["sw","MNI>FRU",0.25],["sw","MNI>PLA",0.25],["gur","sh",1],["cria","sh",1],["cria","sh",-1],["queso","sc",0.9],["L1","JIP",-1]]'
LOGMV=/home/claude/lab/a7/out/C28nbx.mv MODO=x python3 corre.py /home/claude/lab/a7/out/C28nb.json '{"p_canap":7}' 300000 /home/claude/lab/a7/out/C28nbx.json e20 0 full 10 > C28nbx.log 2>&1
touch cola4.fin
