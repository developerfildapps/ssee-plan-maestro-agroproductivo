cd /home/claude/lab/a7
while [ ! -f w2.fin ]; do sleep 30; done
export XMV='[["sw","MNI>FRU",0.25],["sw","MNI>PLA",0.25],["gul","sh",1],["gub","sh",1],["gur","sh",1],["cria","sh",1],["cria","sh",-1],["queso","sc",0.9]]'
LOGMV=/home/claude/lab/a7/out/A27c.mv MODO=x python3 corre.py /home/claude/lab/a7/out/A5x.json '{"p_canap":5,"fy":0.8,"desde":4}' 100000 /home/claude/lab/a7/out/A27c.json e20 0 guad 3 > A27c.log 2>&1
LOGMV=/home/claude/lab/a7/out/B27c.mv MODO=x python3 corre.py /home/claude/lab/a7/out/B5x.json '{"p_canap":5,"fy":0.8,"desde":4}' 200000 /home/claude/lab/a7/out/B27c.json e20 0 guad 3 > B27c.log 2>&1
touch w3.fin
