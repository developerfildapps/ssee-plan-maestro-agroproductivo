cd /home/claude/lab/a7
while [ ! -f cola2.fin ]; do sleep 30; done
export XMV='[["sw","MNI>FRU",0.25],["sw","MNI>PLA",0.25],["gul","sh",1],["gub","sh",1],["gur","sh",1],["cria","sh",1],["cria","sh",-1],["queso","sc",0.9]]'
LOGMV=/home/claude/lab/a7/out/Ay80b.mv MODO=x python3 corre.py /home/claude/lab/a6/i_Ay70.json '{"p_canap":7,"fy":0.8}' 100000 /home/claude/lab/a7/out/Ay80b.json e20 0 guad 8 > Ay80b.log 2>&1
touch cola6.fin
