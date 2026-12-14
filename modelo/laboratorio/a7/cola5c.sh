cd /home/claude/lab/a7
while pgrep -f "out/C28_p95.json" > /dev/null; do sleep 20; done
export XMV='[["cria","sh",1]]'
LOGMV=/home/claude/lab/a7/out/C28_i120.mv MODO=x python3 corre.py /home/claude/lab/a7/out/C28a.json '{"p_canap":7,"st":{"f_inv_p":1.2},"desde":0}' 300000 /home/claude/lab/a7/out/C28_i120.json e20 0 sh 4 > C28_i120.log 2>&1
touch cola5.fin
