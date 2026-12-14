import sys; sys.path.insert(0, '/home/claude/lab')
from motor import *
r = json.load(open(sys.argv[1])); spec = r['spec']; preparar(spec)
pl = copy.deepcopy(r['plan']); mi = pl['milp']; apm = np.array(mi['ap']); parts = mi['ap_partes']
raw = copy.deepcopy(pl); raw['b'] = mi['plan_crudo']['b']; raw['fix'] = mi['plan_crudo']['fix']; raw['wat'] = mi['plan_crudo']['wat']
dr = simular(raw, detalle=True)['R']; df_ = simular(pl, detalle=True)['R']
HO = len(apm)
print('año  opt  sim_crudo  sim_final | componentes del optimizador')
for y in range(HO):
    print(2027+y, round(apm[y]), round(dr['aporte'][y]), round(df_['aporte'][y]), '|', {k: v for k, v in parts[y].items() if abs(v) > 300})
for k in ('ventas', 'evitado', 'costos', 'mo_contratada', 'estructura', 'coord', 'inversion', 'reposicion', 'ctc', 'com_costo', 'com_personal'):
    print(k, [round(float(x)) for x in dr[k][:HO]])
print('b crudo vs final', {a: (round(sum(mi['plan_crudo']['b'][a]), 3), round(sum(pl['b'][a]), 3)) for a in pl['b'] if abs(sum(mi['plan_crudo']['b'][a]) - sum(pl['b'][a])) > 1e-3})
