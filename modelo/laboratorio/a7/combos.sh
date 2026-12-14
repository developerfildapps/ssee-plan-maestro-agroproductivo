O=/home/claude/lab/a7/out
run() { r=$(python3 /tmp/rob1.py $1 $2 "$3" | tail -n 1); echo "$(basename $1) $r" >> /home/claude/lab/a7/combos.log; }
K3='"ramp":[0,0,0,0,0.25,0.5,0.75,1]'
for p in $O/B5x.json $O/C28p1.json; do
  run $p p5k3 "{\"p_canap\":5,$K3}"; run $p p5i120 '{"p_canap":5,"st":{"f_inv_p":1.2}}'; run $p p5o15 '{"p_canap":5,"orden":[15]}'
  run $p p5o7 '{"p_canap":5,"orden":[7]}'; run $p y80w80 '{"p_canap":7,"fy":0.8,"agua_f":0.8}'
done
run $O/C28p1.json p5y80 '{"p_canap":5,"fy":0.8}'
run $O/A5x.json p5o7 '{"p_canap":5,"orden":[7]}'; run $O/A5x.json y80w80 '{"p_canap":7,"fy":0.8,"agua_f":0.8}'
run $O/C28p1.json s1 '{"p_canap":7,"cap":[0,3]}'
run $O/C28p1.json s1p5 '{"p_canap":5,"cap":[0,3]}'; run $O/A5x.json s1p5 '{"p_canap":5,"cap":[0,3]}'; run $O/B5x.json s1p5 '{"p_canap":5,"cap":[0,3]}'
