cd /home/claude/lab/a7
export XMV='[["cria","sh",1],["L1","PAJ",1],["sw","MNI>FRU",0.25]]'
for s in 'k3:{"p_canap":7,"ramp":[0,0,0,0,0.25,0.5,0.75,1],"desde":4}' 'p95:{"p_canap":7,"st":{"f_precio":0.95},"desde":1}' 'c110:{"p_canap":7,"st":{"f_costo":1.1},"desde":1}' 'prog:{"p_canap":7,"orden":[7,7,7,10,13,16,19,22,25]}'; do
  n=${s%%:*}; e=${s#*:}
  LOGMV=/home/claude/lab/a7/out/B27_$n.mv MODO=x python3 corre.py /home/claude/lab/a7/out/B5x.json "$e" 200000 /home/claude/lab/a7/out/B27_$n.json e20 0 sh 3 > B27_$n.log 2>&1
done
touch cola11.fin
