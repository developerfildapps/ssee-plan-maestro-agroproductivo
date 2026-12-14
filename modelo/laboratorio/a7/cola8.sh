cd /home/claude/lab/a7
while [ ! -f cola5.fin ]; do sleep 30; done
export XMV='[["sw","MNI>FRU",0.25],["sw","MNI>PLA",0.25],["gul","sh",1],["gub","sh",1],["gur","sh",1],["cria","sh",1],["cria","sh",-1],["queso","sc",0.9],["hue","sc",0.5]]'
HCAPX=1 LOGMV=/home/claude/lab/a7/out/B7h300.mv MODO=x python3 corre.py /home/claude/lab/a7/out/B7x.json '{"p_canap":7,"orden":[7],"hcap":300}' 200000 /home/claude/lab/a7/out/B7h300.json e20 0 full 14 > B7h300.log 2>&1
touch cola8.fin
