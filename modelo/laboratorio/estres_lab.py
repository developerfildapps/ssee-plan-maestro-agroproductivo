# Escenarios de estrés de una configuración (cada uno en su propio proceso). Uso: python3 estres_lab.py <cand.json> <nombre>
import sys, json, subprocess, os
cand, nom = sys.argv[1], sys.argv[2]
ESC = [('central', {}), ('jornal25', dict(g=dict(jornal=25.0))), ('cana5', dict(spec=dict(p_canap=5.0))), ('sin_cana', dict(stress=dict(cana=False))),
       ('precio95', dict(stress=dict(f_precio=0.95))), ('precio90', dict(stress=dict(f_precio=0.90))), ('volumen75', dict(stress=dict(f_part=0.75))),
       ('orden70', dict(g=dict(sunk_frac=0.7, obra_frac=0.7))), ('inversion120', dict(stress=dict(f_inv=1.2))), ('costos110', dict(stress=dict(f_costo=1.10))),
       ('combinado', dict(stress=dict(f_precio=0.95, f_costo=1.10, f_inv=1.2)))]
REG = f'/home/claude/lab/reg/estres_{nom}.jsonl'
if os.path.exists(REG): os.remove(REG)
for n, v in ESC:
    f = f'/home/claude/lab/cand/_est_{nom}_{n}.json'; json.dump([dict(v, id=f'{nom}_{n}')], open(f, 'w'))
    subprocess.run(['python3', '/home/claude/lab/evalua.py', cand, f, REG], capture_output=True, timeout=900)
out = {}
for l in open(REG):
    x = json.loads(l); k = x['id'].split('_', 1)[1] if x['id'].startswith(nom + '_') else x['id']
    out[x['id'][len(nom) + 1:]] = {q: x.get(q) for q in ('ext', 'e20', 'e25', 'van_cj', 'aporte', 'cob', 'sost60', 'emp', 'fallas', 'error')}
json.dump(out, open(f'/home/claude/lab/reg/estres_{nom}.json', 'w'), indent=1)
for k, v in out.items(): print(k, v)
