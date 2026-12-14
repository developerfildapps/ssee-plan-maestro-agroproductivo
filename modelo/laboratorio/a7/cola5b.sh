cd /home/claude/lab/a7
while pgrep -f "out/A7h300.json" > /dev/null; do sleep 20; done
export XMV='[["sw","MNI>FRU",0.25],["sw","MNI>PLA",0.25],["gul","sh",1],["gub","sh",1],["gur","sh",1],["cria","sh",1],["cria","sh",-1],["queso","sc",0.9],["hue","sc",0.5]]'
HCAPX=1 LOGMV=/home/claude/lab/a7/out/A7h200.mv MODO=x python3 corre.py /home/claude/lab/a7/out/A7h300.json '{"p_canap":7,"orden":[7],"hcap":200}' 100000 /home/claude/lab/a7/out/A7h200.json e20 0 full 8 > A7h200.log 2>&1
HCAPX=1 LOGMV=/home/claude/lab/a7/out/B7h300.mv MODO=x python3 corre.py /home/claude/lab/a7/out/B7x.json '{"p_canap":7,"orden":[7],"hcap":300}' 200000 /home/claude/lab/a7/out/B7h300.json e20 0 full 10 > B7h300.log 2>&1
export XMV='[["cria","sh",1],["L1","PAJ",1]]'
for s in 'p95:{"p_canap":7,"st":{"f_precio":0.95},"desde":1}' 'c110:{"p_canap":7,"st":{"f_costo":1.1},"desde":1}' 'i120:{"p_canap":7,"st":{"f_inv_p":1.2},"desde":0}' 'p5:{"p_canap":5,"desde":4}'; do
  n=${s%%:*}; e=${s#*:}
  LOGMV=/home/claude/lab/a7/out/C28_$n.mv MODO=x python3 corre.py /home/claude/lab/a7/out/C28a.json "$e" 300000 /home/claude/lab/a7/out/C28_$n.json e20 0 sh 4 > C28_$n.log 2>&1
done
touch cola5.fin
