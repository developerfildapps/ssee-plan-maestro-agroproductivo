B=/home/claude/v30b; M=/home/claude/v30/medir30.py
python3 $M $B/r/A30.json $B/r/E_A_may.json E_A_may '{"_spec": {"esc": {"canales": ["MAY"]}}}' &
python3 $M $B/r/A30.json $B/r/E_A_min.json E_A_min '{"_spec": {"esc": {"canales": ["MIN"]}}}'; wait
python3 $M $B/r/A30.json $B/r/E_A_ins.json E_A_ins '{"_spec": {"esc": {"canales": ["INS"]}}}' &
python3 $M $B/r/A30.json $B/r/E_A_loc.json E_A_loc '{"_spec": {"esc": {"canales": ["LOC"]}}}'; wait
python3 $M $B/r/A30.json $B/r/E_A_min_ins.json E_A_min_ins '{"_spec": {"esc": {"canales": ["MIN", "INS"]}}}' &
python3 $M $B/r/A30.json $B/r/E_A_sinloc.json E_A_sinloc '{"_spec": {"esc": {"canales": ["MIN", "INS", "MAY"]}}}'; wait
python3 $M $B/r/A30.json $B/r/E_A_sinmay.json E_A_sinmay '{"_spec": {"esc": {"canales": ["MIN", "INS", "LOC"]}}}' &
python3 $M $B/alt/L_A_0.json $B/r/L_A_0.json L_A_0; wait
python3 $M $B/alt/L_A_jip_paj.json $B/r/L_A_jip_paj.json L_A_jip_paj &
python3 $M $B/alt/L_A_jip_paj_ppg.json $B/r/L_A_jip_paj_ppg.json L_A_jip_paj_ppg; wait
python3 $M $B/alt/L_A_cuatro.json $B/r/L_A_cuatro.json L_A_cuatro
