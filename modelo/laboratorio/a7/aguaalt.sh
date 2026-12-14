O=/home/claude/lab/a7/out; A6=/home/claude/lab/a6
run() { r=$(python3 /tmp/rob1.py $1 $2 "$3" | tail -n 1); echo "$(basename $1) $r" >> /home/claude/lab/a7/aguaalt.log; }
for f in 0.9 0.85 0.8; do run $A6/A25.json w$f "{\"p_canap\":7,\"agua_f\":$f}"; done
for f in 0.95 0.9; do run $A6/B26.json w$f "{\"p_canap\":7,\"agua_f\":$f}"; done
run $A6/A25.json p5i120 '{"p_canap":5,"st":{"f_inv_p":1.2}}'
run $O/A5x.json w085p5 '{"p_canap":5,"agua_f":0.85}'
run $O/C27s1.json p5 '{"p_canap":5,"cap":[0,3]}'; run $O/C27s1.json w08p5 '{"p_canap":5,"cap":[0,3],"agua_f":0.8}'
