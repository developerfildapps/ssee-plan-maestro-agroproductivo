cd /home/claude/lab/a7
while [ ! -f cola6.fin ]; do sleep 30; done
export XMV='[["sw","MNI>FRU",0.25],["sw","MNI>PLA",0.25],["gul","sh",1],["gur","sh",1],["cria","sh",1],["cria","sh",-1],["queso","sc",0.9]]'
LOGMV=/home/claude/lab/a7/out/B5sbx.mv MODO=x python3 corre.py /home/claude/lab/a7/out/B5xsb.json '{"p_canap":7}' 200000 /home/claude/lab/a7/out/B5sbx.json e20 0 full 4 > B5sbx.log 2>&1
LOGMV=/home/claude/lab/a7/out/A5sbx.mv MODO=x python3 corre.py /home/claude/lab/a7/out/A5xsb.json '{"p_canap":7}' 100000 /home/claude/lab/a7/out/A5sbx.json e20 0 full 4 > A5sbx.log 2>&1
touch cola9.fin
